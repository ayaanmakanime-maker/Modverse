/**
 * The six orbiting panels (smoked glass, gold edge, live canvas face), the 3D trophy on the prize panel,
 * the particle outline that forms at 4.3 s, and the light streams that carry the panels back into the screen.
 */
import { useThree } from "@react-three/fiber";
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { C, ORBIT, SHOT } from "../src/config/cfg";
import { clamp, ease, hash, inv, lerp, smooth, V3 } from "../src/lib/anim";
import { camAt } from "../components/camera";
import { PANEL_H, PANEL_W, SCREEN, SCREEN_C, SCREEN_N, LAPTOP } from "../components/layout";
import { collapseStart, N, OUTLINE, panelState, ringPos, streamPoint } from "../components/orbit";
import { drawPanel, PANEL_PX } from "./drawPanel";

const glassVert = /* glsl */ `
  varying vec2 vUv; varying vec3 vN; varying vec3 vV;
  void main(){
    vUv = uv;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv;
  }`;
const glassFrag = /* glsl */ `
  uniform sampler2D map; uniform float uOpacity; uniform vec3 cTop; uniform vec3 cBot; uniform float uSheen; uniform float uHero;
  varying vec2 vUv; varying vec3 vN; varying vec3 vV;
  void main(){
    vec4 c = texture2D(map, vUv);
    float facing = abs(dot(normalize(vN), normalize(vV)));
    vec3 glass = mix(cBot, cTop, smoothstep(0.0, 1.0, vUv.y));
    // inner hairline + soft diagonal sheen that slides with the viewing angle
    vec2 e = min(vUv, 1.0 - vUv) * vec2(${PANEL_W.toFixed(3)}, ${PANEL_H.toFixed(3)});
    float hair = smoothstep(0.016, 0.014, min(e.x, e.y)) * smoothstep(0.011, 0.013, min(e.x, e.y));
    float d = vUv.x * 0.7 + vUv.y - 1.05 - (1.0 - facing) * 1.2 + uSheen;
    float sheen = exp(-d * d * 60.0) * 0.07 + pow(1.0 - facing, 3.0) * 0.12;
    vec3 col = glass + vec3(0.79, 0.65, 1.0) * sheen + vec3(0.96, 0.83, 0.6) * hair * 0.35;
    float a = 0.84 + sheen;
    if (!gl_FrontFacing) { c.rgb *= 0.25; c.a *= 0.4; }
    col = mix(col, c.rgb, c.a);
    a = max(a, c.a);
    gl_FragColor = vec4(col, a * uOpacity);
    #include <colorspace_fragment>
  }`;

function roundedRectCurve(w: number, h: number, r: number) {
  const s = new THREE.Shape();
  s.moveTo(-w / 2 + r, -h / 2);
  s.lineTo(w / 2 - r, -h / 2);
  s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  s.lineTo(w / 2, h / 2 - r);
  s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2);
  s.lineTo(-w / 2 + r, h / 2);
  s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r);
  s.lineTo(-w / 2, -h / 2 + r);
  s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  return s;
}

/** Shape geometry with 0..1 UVs (ShapeGeometry's UVs are in shape units). */
function panelGeometry() {
  const g = new THREE.ShapeGeometry(roundedRectCurve(PANEL_W, PANEL_H, 0.045), 12);
  const p = g.attributes.position as THREE.BufferAttribute;
  const uv = g.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / PANEL_W + 0.5, p.getY(i) / PANEL_H + 0.5);
  return g;
}

export function trophyGeometry() {
  const prof: [number, number][] = [
    [0.0, 0.0], [0.062, 0.0], [0.062, 0.014], [0.054, 0.018], [0.05, 0.034], [0.036, 0.038], [0.014, 0.046], [0.01, 0.072], [0.016, 0.084], [0.011, 0.1],
    [0.022, 0.11], [0.046, 0.124], [0.061, 0.148], [0.069, 0.178], [0.071, 0.206], [0.074, 0.222], [0.068, 0.224], [0.063, 0.19], [0.05, 0.158], [0.025, 0.14], [0.0, 0.136],
  ];
  return new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 72);
}

const pointsVert = /* glsl */ `
  attribute float aSize; attribute vec3 aColor; attribute float aAlpha;
  varying vec3 vC; varying float vA;
  uniform float uScale;
  void main(){
    vC = aColor; vA = aAlpha;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_PointSize = aSize * uScale / max(0.05, -mv.z);
    gl_Position = projectionMatrix * mv;
  }`;
const pointsFrag = /* glsl */ `
  varying vec3 vC; varying float vA;
  void main(){
    vec2 d = gl_PointCoord - 0.5; float r = length(d) * 2.0;
    float a = exp(-r * r * 5.0) * vA;
    if (a < 0.003) discard;
    gl_FragColor = vec4(vC * a, a);
  }`;

/** Additive soft points with per-point size, colour and alpha. */
export function useGlowPoints(n: number) {
  return useMemo(() => {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    geo.setAttribute("aColor", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    geo.setAttribute("aSize", new THREE.BufferAttribute(new Float32Array(n), 1));
    geo.setAttribute("aAlpha", new THREE.BufferAttribute(new Float32Array(n), 1));
    const mat = new THREE.ShaderMaterial({ vertexShader: pointsVert, fragmentShader: pointsFrag, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uScale: { value: 2.4 } } });
    return { geo, mat, n };
  }, [n]);
}

const GOLD = new THREE.Color(C.champagne), LAV = new THREE.Color(C.lavender), IVORY = new THREE.Color(C.ivory);

const Panel: React.FC<{ i: number; frame: number; camPos: V3; trophy: THREE.BufferGeometry; geo: THREE.BufferGeometry; edge: THREE.BufferGeometry; gold: THREE.Material }> = ({ i, frame, camPos, trophy, geo, edge, gold }) => {
  const st = panelState(i, frame);
  const { canvas, tex, mat } = useMemo(() => {
    const canvas = document.createElement("canvas");
    canvas.width = PANEL_PX.w;
    canvas.height = PANEL_PX.h;
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    tex.generateMipmaps = true;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    const mat = new THREE.ShaderMaterial({
      vertexShader: glassVert,
      fragmentShader: glassFrag,
      transparent: true,
      depthWrite: true,
      side: THREE.DoubleSide,
      uniforms: { map: { value: tex }, uOpacity: { value: 1 }, cTop: { value: new THREE.Color("#1B0D33") }, cBot: { value: new THREE.Color("#07040F") }, uSheen: { value: 0 }, uHero: { value: 0 } },
    });
    return { canvas, tex, mat };
  }, []);
  if (st.visible) {
    drawPanel(canvas.getContext("2d")!, i, Math.max(0, st.local));
    tex.needsUpdate = true;
  }
  mat.uniforms.uOpacity.value = st.opacity;
  mat.uniforms.uSheen.value = Math.sin(frame / 40 + i) * 0.15;
  // orientation: mostly toward the camera, partly along the ring's outward normal (brief: frontFacing)
  const pos = new THREE.Vector3(...st.pos);
  const toCam = new THREE.Vector3(...camPos).sub(pos).normalize();
  const outward = new THREE.Vector3(st.pos[0] - ORBIT.center[0], 0, st.pos[2] - ORBIT.center[2]).normalize();
  const fwd = outward.clone().lerp(toCam, ORBIT.frontFacing).normalize();
  if (st.stream > 0) fwd.lerp(new THREE.Vector3(...SCREEN_N), st.stream).normalize();
  const m = new THREE.Matrix4().lookAt(new THREE.Vector3(0, 0, 0), fwd.clone().negate(), new THREE.Vector3(0, 1, 0));
  const q = new THREE.Quaternion().setFromRotationMatrix(m);
  // unfold: hinge from flat (screen plane) to upright, plus a slight bank
  const fold = new THREE.Quaternion().setFromEuler(new THREE.Euler(-st.fold * Math.PI * 0.5, st.fold * 0.6, 0));
  q.multiply(fold);
  const s = st.scale * (st.stream > 0 ? 1 : 1);
  const sx = st.stream > 0 ? s * lerp(1, 0.25, st.stream) : s;
  const trophyRot = frame * 0.02;
  return (
    <group position={pos} quaternion={q} scale={[sx, s, s]} visible={st.visible && st.opacity > 0.002}>
      <mesh geometry={geo} material={mat} renderOrder={2} />
      <mesh geometry={edge} material={gold} />
      {i === 0 && (
        <group position={[0, -0.072, 0.09]} rotation={[0.12, trophyRot, 0]} scale={1.05}>
          <mesh geometry={trophy} material={gold} />
          {[-1, 1].map((sd) => (
            <mesh key={sd} position={[sd * 0.074, 0.178, 0]} rotation={[0, 0, sd * -0.2]} material={gold}>
              <torusGeometry args={[0.03, 0.006, 12, 32, Math.PI * 1.2]} />
            </mesh>
          ))}
          <mesh position={[0, 0.225, 0]} rotation={[Math.PI / 2, 0, 0]} material={gold}>
            <torusGeometry args={[0.072, 0.0035, 10, 64]} />
          </mesh>
        </group>
      )}
    </group>
  );
};

/** Particles that leave the screen at 4.3 s and draw the outline of the first panel. */
const OutlineParticles: React.FC<{ frame: number; camPos: V3 }> = ({ frame, camPos }) => {
  const P = useGlowPoints(320);
  const perim = useMemo(() => roundedRectCurve(PANEL_W, PANEL_H, 0.045).getSpacedPoints(P.n), [P.n]);
  const active = frame >= OUTLINE.form - 4 && frame < SHOT.reveal.from + 10;
  const { geo } = P;
  if (active) {
    const pos = geo.attributes.position as THREE.BufferAttribute, col = geo.attributes.aColor as THREE.BufferAttribute;
    const size = geo.attributes.aSize as THREE.BufferAttribute, al = geo.attributes.aAlpha as THREE.BufferAttribute;
    const c = new THREE.Vector3(...OUTLINE.pos);
    const fwd = new THREE.Vector3(...camPos).sub(c).normalize();
    const right = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), fwd).normalize();
    const up = new THREE.Vector3().crossVectors(fwd, right).normalize();
    const sR = new THREE.Vector3(1, 0, 0), sU = new THREE.Vector3(0, Math.cos(LAPTOP.tilt), -Math.sin(LAPTOP.tilt));
    for (let k = 0; k < P.n; k++) {
      const st = OUTLINE.form + hash(k * 1.3) * 10;
      const u = ease.out(inv(st, st + 16, frame));
      const p0 = new THREE.Vector3(...SCREEN_C).addScaledVector(sR, (hash(k * 2.1) - 0.5) * SCREEN.w).addScaledVector(sU, (hash(k * 3.7) - 0.5) * SCREEN.h).addScaledVector(new THREE.Vector3(...SCREEN_N), 0.01);
      const pt = perim[k];
      const p1 = c.clone().addScaledVector(right, pt.x * OUTLINE.scale).addScaledVector(up, pt.y * OUTLINE.scale);
      const ctrl = p0.clone().lerp(p1, 0.5).addScaledVector(fwd, 0.25).add(new THREE.Vector3(0, 0.1 * (hash(k) - 0.3), 0));
      const a = (1 - u) * (1 - u), b = 2 * (1 - u) * u, d = u * u;
      pos.setXYZ(k, p0.x * a + ctrl.x * b + p1.x * d, p0.y * a + ctrl.y * b + p1.y * d, p0.z * a + ctrl.z * b + p1.z * d);
      const cc = k % 4 === 0 ? LAV : u > 0.98 ? GOLD : IVORY;
      col.setXYZ(k, cc.r, cc.g, cc.b);
      const shimmer = 0.75 + 0.25 * Math.sin(frame * 0.7 + k);
      size.setX(k, (u > 0.98 ? 10 : 7) * shimmer);
      al.setX(k, (frame >= st ? 1 : 0) * (1 - smooth(SHOT.reveal.from - 2, SHOT.reveal.from + 8, frame)) * (0.55 + 0.45 * u));
    }
    pos.needsUpdate = col.needsUpdate = size.needsUpdate = al.needsUpdate = true;
  }
  return <points geometry={geo} material={P.mat} visible={active} userData={{ noDepth: true }} frustumCulled={false} />;
};

/** Collapse: every panel leaves a stream of light along its spiral into the screen. */
const Streams: React.FC<{ frame: number }> = ({ frame }) => {
  const per = 110;
  const P = useGlowPoints(per * N);
  const active = frame >= SHOT.collapse.from && frame < SHOT.collapse.from + 60;
  if (active) {
    const pos = P.geo.attributes.position as THREE.BufferAttribute, col = P.geo.attributes.aColor as THREE.BufferAttribute;
    const size = P.geo.attributes.aSize as THREE.BufferAttribute, al = P.geo.attributes.aAlpha as THREE.BufferAttribute;
    for (let i = 0; i < N; i++) {
      const c = collapseStart(i);
      const q = ease.inCubic(inv(c, c + 24, frame));
      const ring0 = ringPos(i, c);
      for (let k = 0; k < per; k++) {
        const u = k / (per - 1); // 0 = tail, 1 = head
        const qq = clamp(q - (1 - u) * 0.42);
        const pt = streamPoint(i, ring0, qq);
        const j = i * per + k;
        pos.setXYZ(j, pt[0] + (hash(j) - 0.5) * 0.012, pt[1] + (hash(j * 2) - 0.5) * 0.012, pt[2] + (hash(j * 3) - 0.5) * 0.012);
        const cc = i % 2 ? LAV : GOLD;
        col.setXYZ(j, lerp(cc.r, 1, u * 0.5), lerp(cc.g, 1, u * 0.5), lerp(cc.b, 1, u * 0.5));
        size.setX(j, 4 + 9 * u);
        al.setX(j, q > 0 && q < 1 ? u * u * (qq > 0 ? 1 : 0) * 0.9 : 0);
      }
    }
    pos.needsUpdate = col.needsUpdate = size.needsUpdate = al.needsUpdate = true;
  }
  return <points geometry={P.geo} material={P.mat} visible={active} userData={{ noDepth: true }} frustumCulled={false} />;
};

export const Panels: React.FC<{ visible: boolean }> = ({ visible }) => {
  const frame = useCurrentFrame();
  const { size } = useThree();
  const cam = camAt(frame, size.width / size.height);
  const shared = useMemo(() => {
    const geo = panelGeometry();
    const pts = roundedRectCurve(PANEL_W, PANEL_H, 0.045).getSpacedPoints(200).map((v) => new THREE.Vector3(v.x, v.y, 0.002));
    const edge = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 400, 0.0032, 8, true);
    const gold = new THREE.MeshStandardMaterial({ color: C.gold, metalness: 1, roughness: 0.22, envMapIntensity: 5, emissive: new THREE.Color(C.gold), emissiveIntensity: 0.12 });
    return { geo, edge, gold, trophy: trophyGeometry() };
  }, []);
  return (
    <group visible={visible}>
      {Array.from({ length: N }, (_, i) => (
        <Panel key={i} i={i} frame={frame} camPos={cam.pos} {...shared} />
      ))}
      <OutlineParticles frame={frame} camPos={cam.pos} />
      <Streams frame={frame} />
    </group>
  );
};
