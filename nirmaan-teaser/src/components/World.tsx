/**
 * The continuous 3D world behind all four scenes (one ThreeCanvas, one camera move, frames 0-599):
 *  - a distant golden energy source with an anamorphic streak (scene 1)
 *  - two procedural silk ribbons, electric violet and orange-to-champagne-gold, that spiral around each other,
 *    tighten towards the centre, part dramatically on the impact and then flow slowly as a frame (scenes 2-4)
 *  - metallic champagne-gold fragments (arcs and bars that hint at letter strokes, never readable letters)
 *  - drifting violet and orange particles
 * Everything is a pure function of the Remotion frame.
 */
import { useThree } from "@react-three/fiber";
import React, { useMemo } from "react";
import * as THREE from "three";
import { ease } from "../animations/easing";
import { env, inv, lerp, rng, tween } from "../animations/interp";
import { COLORS } from "../config/theme";
import { T, useStoryFrame } from "../config/timeline";
import { Glow, Particles } from "./fx3d";
import { useGlowTexture } from "./Stage3D";
import { camAt, CamKey, Stage3D } from "./Stage3D";

type V3 = [number, number, number];

/* ----------------------------------------------------------------------------------------- choreography */
const CAM: CamKey[] = [
  { f: 0, pos: [0, -0.35, 24], at: [0, -0.55, 0], fov: 30 },
  { f: 118, pos: [0, -0.2, 11.5], at: [0, -0.35, 0], fov: 30, e: ease.inOut },
  { f: 172, pos: [1.7, 0.35, 10.2], at: [0, 0, 0], fov: 30, roll: 0.05 },
  { f: 226, pos: [-0.9, -0.2, 8.3], at: [0, 0, 0], fov: 30, roll: -0.03 },
  { f: 239, pos: [0, 0, 7.7], at: [0, 0, 0], fov: 30, e: ease.in },
  { f: 250, pos: [0, 0.05, 10.6], at: [0, 0.05, 0], fov: 30, e: ease.outExpo },
  { f: 599, pos: [0, 0.05, 9.5], at: [0, 0.05, 0], fov: 30, e: ease.linear },
];

/** Ribbon state: spiral radius, lateral separation, how much is drawn, brightness, opacity. */
function ribbonState(f: number) {
  const reach = ease.out(inv(T.ribbonsIn, T.ribbonsIn + 46, f));
  let R = lerp(1.55, 0.95, tween(f, 120, T.converge, ease.inOut));
  R = lerp(R, 0.16, ease.in(inv(T.converge, T.impact - 2, f)));
  const part = ease.outExpo(inv(T.impact, T.impact + 40, f)); // the impact throws them apart
  R = lerp(R, 1.05, part);
  const side = lerp(0, 2.15, part) + 0.55 * ease.inOut(inv(T.settle, T.settle + 70, f)); // clear the end card
  let glow = lerp(0.62, 1.15, tween(f, 120, T.dark, ease.in));
  glow *= 1 - 0.85 * env(f, T.dark - 2, T.dark + 6, T.impact - 1, T.impact);
  glow = f >= T.impact ? lerp(1.6, 0.72, ease.out(inv(T.impact, T.impact + 50, f))) : glow;
  glow = lerp(glow, 0.5, tween(f, T.settle, T.settle + 60));
  const opacity = f >= T.impact ? lerp(0.9, 0.55, tween(f, T.settle, T.settle + 50)) : 1;
  return { reach, R, side, glow, opacity };
}

/** Accumulated spin angle (angular speed changes over time, so integrate it frame by frame). */
function spinAt(f: number) {
  // integrates angular speed over story frames; f is fractional on the story clock, so add the partial last step
  const w = (i: number) => (i < T.impact ? lerp(0.9, 3.4, ease.in(inv(T.ribbonsIn, T.dark, i))) : lerp(1.6, 0.32, ease.out(inv(T.impact, T.settle + 40, i))));
  const whole = Math.floor(Math.max(0, f));
  let a = 0;
  for (let i = 0; i < whole; i++) a += w(i) / 60;
  return a + (Math.max(0, f) - whole) * (w(whole) / 60);
}

/* -------------------------------------------------------------------------------------------- ribbons */
const AXIS_A = new THREE.Vector3(-2.3, -4.8, -1.2);
const AXIS_B = new THREE.Vector3(2.3, 4.8, -1.2);
const SEG = 260;

const vert = /* glsl */ `
  attribute float aU; attribute float aV;
  varying float vU; varying float vV; varying vec3 vN; varying vec3 vView;
  void main(){
    vU = aU; vV = aV;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vN = normalize(normalMatrix * normal);
    vView = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv;
  }`;
const frag = /* glsl */ `
  uniform vec3 cA; uniform vec3 cB; uniform vec3 cC; uniform vec3 cHi; uniform float uTime; uniform float uReach;
  uniform float uGlow; uniform float uOpacity;
  varying float vU; varying float vV; varying vec3 vN; varying vec3 vView;
  void main(){
    float d = abs(vU - 0.5) * 2.0;                 // 0 at the centre, 1 at the ends
    if (d > uReach) discard;
    vec3 col = vU < 0.5 ? mix(cA, cB, vU * 2.0) : mix(cB, cC, vU * 2.0 - 1.0);
    float facing = abs(dot(normalize(vN), normalize(vView)));
    float sheen = pow(1.0 - facing, 2.0);           // silk rim
    float spec = pow(facing, 26.0);                 // metallic hot spot when the face turns to camera
    float silk = 0.55 + 0.45 * sin((vV * 0.5 + 0.5) * 3.14159);
    float flow = pow(0.5 + 0.5 * sin(vU * 30.0 - uTime * 3.0 + vV * 1.6), 16.0);
    float edge = smoothstep(1.0, 0.7, abs(vV));
    float grow = smoothstep(uReach, uReach - 0.08, d);
    float ends = smoothstep(1.0, 0.82, d);
    vec3 c = col * (0.38 + 0.62 * silk) + col * sheen * 1.2 + cHi * (spec * 0.9 + flow * 0.75) * uGlow;
    c *= 0.5 + 0.42 * uGlow;
    gl_FragColor = vec4(c, edge * grow * ends * uOpacity * (0.6 + 0.4 * silk));
    #include <colorspace_fragment>
  }`;

const Ribbon: React.FC<{ phase: number; colors: [string, string, string]; hi: string; sideSign: number }> = ({ phase, colors, hi, sideSign }) => {
  const f = useStoryFrame();
  const { geo, pos, nrm } = useMemo(() => {
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array((SEG + 1) * 2 * 3);
    const nrm = new Float32Array((SEG + 1) * 2 * 3);
    const au = new Float32Array((SEG + 1) * 2), av = new Float32Array((SEG + 1) * 2);
    const idx: number[] = [];
    for (let i = 0; i <= SEG; i++) {
      au[i * 2] = au[i * 2 + 1] = i / SEG;
      av[i * 2] = -1;
      av[i * 2 + 1] = 1;
      if (i < SEG) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    }
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("normal", new THREE.BufferAttribute(nrm, 3));
    g.setAttribute("aU", new THREE.BufferAttribute(au, 1));
    g.setAttribute("aV", new THREE.BufferAttribute(av, 1));
    g.setIndex(idx);
    return { geo: g, pos, nrm };
  }, []);
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: vert, fragmentShader: frag, transparent: true, depthWrite: false, side: THREE.DoubleSide,
        uniforms: {
          cA: { value: new THREE.Color(colors[0]) }, cB: { value: new THREE.Color(colors[1]) }, cC: { value: new THREE.Color(colors[2]) },
          cHi: { value: new THREE.Color(hi) }, uTime: { value: 0 }, uReach: { value: 0 }, uGlow: { value: 1 }, uOpacity: { value: 1 },
        },
      }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [],
  );
  const s = ribbonState(f);
  const spin = spinAt(f);
  // rebuild the strip for this frame
  const d = AXIS_B.clone().sub(AXIS_A);
  const dn = d.clone().normalize();
  const n1 = new THREE.Vector3().crossVectors(dn, new THREE.Vector3(0, 0, 1)).normalize();
  const n2 = new THREE.Vector3().crossVectors(n1, dn).normalize();
  const width = 0.62;
  const P = (u: number) => {
    const th = Math.PI * 2 * 1.35 * u + phase + spin;
    const r = s.R * (0.3 + 0.7 * Math.sin(Math.PI * u));
    const lat = s.side * sideSign * (0.25 + 0.75 * Math.sin(Math.PI * u));
    return AXIS_A.clone().addScaledVector(d, u).addScaledVector(n1, r * Math.cos(th) + lat).addScaledVector(n2, r * Math.sin(th));
  };
  for (let i = 0; i <= SEG; i++) {
    const u = i / SEG;
    const c = P(u);
    const tng = P(Math.min(1, u + 0.002)).sub(P(Math.max(0, u - 0.002))).normalize();
    const al = Math.PI * 2 * 1.35 * u + phase + spin + 0.9 * Math.sin(u * 5 + spin * 0.3);
    let wdir = n2.clone().multiplyScalar(Math.cos(al)).addScaledVector(n1, Math.sin(al));
    wdir = wdir.addScaledVector(tng, -wdir.dot(tng)).normalize();
    const nn = new THREE.Vector3().crossVectors(tng, wdir).normalize();
    const w = width * (0.25 + 0.75 * Math.sin(Math.PI * u));
    for (const k of [0, 1]) {
      const p = c.clone().addScaledVector(wdir, (k === 0 ? -0.5 : 0.5) * w);
      pos.set([p.x, p.y, p.z], (i * 2 + k) * 3);
      nrm.set([nn.x, nn.y, nn.z], (i * 2 + k) * 3);
    }
  }
  geo.attributes.position.needsUpdate = true;
  geo.attributes.normal.needsUpdate = true;
  mat.uniforms.uTime.value = f / 60;
  mat.uniforms.uReach.value = s.reach * 1.02;
  mat.uniforms.uGlow.value = s.glow;
  mat.uniforms.uOpacity.value = s.opacity;
  return <mesh geometry={geo} material={mat} frustumCulled={false} />;
};

/* ------------------------------------------------------------------------------------------ fragments */
type Shard = { kind: 0 | 1; r: number; a0: number; y: number; z: number; size: number; arc: number; spin: V3; tilt: V3 };
function useShards(n = 26): Shard[] {
  return useMemo(() => {
    const r = rng(27);
    return Array.from({ length: n }, () => ({
      kind: (r() < 0.6 ? 0 : 1) as 0 | 1,
      r: lerp(0.9, 2.4, r()),
      a0: r() * Math.PI * 2,
      y: lerp(-1.9, 1.9, r()),
      z: lerp(-0.8, 0.8, r()),
      size: lerp(0.55, 1.1, r()),
      arc: lerp(1.1, 2.7, r()),
      spin: [lerp(-2, 2, r()), lerp(-2, 2, r()), lerp(-2, 2, r())] as V3,
      tilt: [r() * 6.28, r() * 6.28, r() * 6.28] as V3,
    }));
  }, [n]);
}

const Fragments: React.FC = () => {
  const f = useStoryFrame();
  const shards = useShards();
  const arcs = useMemo(() => [1.2, 1.7, 2.2, 2.7].map((a) => new THREE.TorusGeometry(0.3, 0.032, 8, 40, a)), []);
  const bar = useMemo(() => new THREE.BoxGeometry(0.7, 0.055, 0.05), []);
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ color: COLORS.gold, metalness: 1, roughness: 0.22, emissive: new THREE.Color("#8a5a2a"), emissiveIntensity: 0.15 }), []);
  const vis = ease.out(inv(T.shardsIn, T.shardsIn + 30, f)) * (f < T.impact ? 1 : 0);
  if (vis <= 0) return null;
  const pull = ease.in(inv(T.converge + 4, T.impact - 1, f)); // rush into the centre before the impact
  const t = f / 60;
  mat.emissiveIntensity = 0.15 + 0.6 * pull;
  return (
    <group>
      {shards.map((s, i) => {
        const ang = s.a0 + t * (0.5 + 0.25 * (i % 3)) + pull * 2.4;
        const rr = s.r * (1 - 0.94 * pull);
        const p: V3 = [Math.cos(ang) * rr, s.y * (1 - 0.92 * pull), s.z + Math.sin(ang) * rr * 0.6];
        const sc = s.size * vis * (1 - 0.6 * pull);
        const rot: V3 = [s.tilt[0] + s.spin[0] * t, s.tilt[1] + s.spin[1] * t, s.tilt[2] + s.spin[2] * t];
        return <mesh key={i} geometry={s.kind === 0 ? arcs[i % arcs.length] : bar} material={mat} position={p} rotation={rot} scale={sc} />;
      })}
    </group>
  );
};

/* -------------------------------------------------------------------------------------- energy source */
const EnergySource: React.FC = () => {
  const f = useStoryFrame();
  const t = f / 60;
  const pulse = 0.85 + 0.15 * Math.sin(t * 5.2) + 0.06 * Math.sin(t * 13.7);
  const grow = lerp(0.75, 1.15, tween(f, 0, T.sourceFlare, ease.inOut));
  const flare = env(f, T.sourceFlare - 6, T.sourceFlare + 4, T.sourceFlare + 8, T.sourceFlare + 30, ease.in, ease.out);
  const tex = useGlowTexture(128);
  const s1 = f < T.sourceFlare + 34 ? 1 : 0;
  // during the build-up the source shrinks to a hot core at the centre of the spiral, which swells with tension
  const core = f >= T.sourceFlare && f < T.impact ? lerp(0.15, 0.45, tween(f, 140, T.dark, ease.in)) * (1 - 0.8 * env(f, T.dark - 2, T.dark + 6, T.impact - 1, T.impact)) : 0;
  const burst = env(f, T.impact - 1, T.impact, T.impact + 2, T.impact + 18, ease.out, ease.out);
  return (
    <group>
      {s1 > 0 && (
        <>
          <Glow pos={[0, 0, 0]} size={(0.9 + 1.8 * flare) * grow * pulse} color="#FFF3D6" />
          <Glow pos={[0, 0, 0]} size={(2.6 + 3 * flare) * grow * pulse} color={COLORS.orange} opacity={0.55} />
          <Glow pos={[0, 0, -0.2]} size={(6 + 4 * flare) * grow} color={COLORS.violet} opacity={0.35} />
          <sprite position={[0, 0, 0.05]} scale={[(4.5 + 10 * flare) * grow, 0.16 + 0.3 * flare, 1]}>
            <spriteMaterial map={tex} color="#FFD9A6" transparent opacity={0.7 * pulse} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </sprite>
        </>
      )}
      {core > 0.01 && (
        <>
          <Glow pos={[0, 0, 0]} size={0.25 + 0.5 * core} color="#FFF4DE" opacity={0.95} />
          <Glow pos={[0, 0, 0]} size={0.9 + 1.4 * core} color={COLORS.orange} opacity={0.5 * core} />
        </>
      )}
      {burst > 0.01 && (
        <>
          <Glow pos={[0, 0, 0.5]} size={2 + 7 * burst} color="#FFF4DC" opacity={burst} onTop />
          <Glow pos={[0, 0, 0.5]} size={4 + 10 * burst} color={COLORS.gold} opacity={0.4 * burst} onTop />
        </>
      )}
    </group>
  );
};

/* ------------------------------------------------------------------------------------------ camera */
const Rig: React.FC = () => {
  const f = useStoryFrame();
  const { camera } = useThree();
  const k = camAt(f, CAM);
  const shake = env(f, T.impact, T.impact + 1, T.impact + 3, T.impact + 22, ease.out, ease.out) * 0.09;
  const sx = Math.sin(f * 2.9) * shake, sy = Math.cos(f * 3.7) * shake * 0.8;
  const drift: V3 = [Math.sin(f / 97) * 0.06, Math.cos(f / 83) * 0.05, 0]; // handheld-free slow float
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.set(k.pos[0] + sx + drift[0], k.pos[1] + sy + drift[1], k.pos[2]);
  cam.up.set(Math.sin(k.roll ?? 0), Math.cos(k.roll ?? 0), 0);
  cam.lookAt(k.at[0] + sx * 0.5, k.at[1] + sy * 0.5, k.at[2]);
  if (cam.fov !== (k.fov ?? 30)) {
    cam.fov = k.fov ?? 30;
    cam.updateProjectionMatrix();
  }
  cam.updateMatrixWorld();
  return null;
};

export const World: React.FC = () => {
  const f = useStoryFrame();
  const dust = lerp(0.55, 0.95, tween(f, 0, 200)) * (1 - 0.6 * env(f, T.dark - 2, T.dark + 6, T.impact - 1, T.impact));
  return (
    <Stage3D cam={CAM} bg={COLORS.ink} fog={[COLORS.ink, 22, 60]} exposure={1.0} fx={{ bloom: 0.85, threshold: 0.6, radius: 0.7, vignette: 0.5 }}>
      <Rig />
      <ambientLight intensity={0.25} />
      <pointLight position={[0, 0, 2]} intensity={4 + 26 * env(f, T.impact - 1, T.impact, T.impact + 4, T.impact + 30)} color={COLORS.gold} distance={14} />
      <EnergySource />
      <Ribbon phase={0} colors={[COLORS.royal, COLORS.violet, "#C9A9FF"]} hi="#E9DBFF" sideSign={-1} />
      <Ribbon phase={Math.PI} colors={[COLORS.orange, "#FFB06A", COLORS.gold]} hi="#FFF1D0" sideSign={1} />
      <Fragments />
      <Particles count={380} box={[18, 28, 10]} center={[0, 0, -5]} color="#D9C2FF" color2={COLORS.violet} size={3.4} drift={0.35} opacity={0.75 * dust} seed={5} />
      <Particles count={180} box={[14, 24, 10]} center={[0, 0, -5]} color="#FFD2A8" color2={COLORS.orange} size={3.6} drift={0.3} opacity={0.6 * dust} seed={9} />
    </Stage3D>
  );
};
