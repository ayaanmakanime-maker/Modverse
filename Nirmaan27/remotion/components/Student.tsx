/**
 * The student: an intentionally silhouetted rear-view figure (the brief's fallback when no photoreal human footage is
 * available). Built from smooth primitives in an oversized dark T-shirt, lit only by the screen, the violet rim and the
 * warm lamp, with breathing, typing and small head movements. Thin gold glasses; their lenses reflect the laptop
 * screen through a custom shader (reflection vector intersected with the screen plane).
 */
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { C, SHOT } from "../src/config/cfg";
import { hash, noise1, smooth, V3 } from "../src/lib/anim";
import { GLASSES, HEAD, LAPTOP, SCREEN, SCREEN_C, SCREEN_N } from "./layout";

import { RimUniforms, withRim } from "./rim";

const RIM: RimUniforms = { uRimK: { value: 1 }, uRimL: { value: new THREE.Color(C.violet).multiplyScalar(1.1) }, uRimR: { value: new THREE.Color("#F4B860").multiplyScalar(0.45) } };
const skin = () => withRim(new THREE.MeshStandardMaterial({ color: "#0C0709", roughness: 0.7, metalness: 0, envMapIntensity: 0.3 }), RIM, 5.0);
const cloth = () => withRim(new THREE.MeshStandardMaterial({ color: "#0B0A10", roughness: 0.92, metalness: 0, envMapIntensity: 0.2 }), RIM, 4.0);

/** Capsule between two points. */
const Limb: React.FC<{ a: V3; b: V3; r: number; mat: THREE.Material }> = ({ a, b, r, mat }) => {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
  const len = va.distanceTo(vb);
  const mid = va.clone().add(vb).multiplyScalar(0.5);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  return (
    <mesh position={mid} quaternion={q} material={mat}>
      <capsuleGeometry args={[r, Math.max(0.001, len), 6, 16]} />
    </mesh>
  );
};

function hairGeometry() {
  const g = new THREE.SphereGeometry(1, 64, 48);
  const p = g.attributes.position as THREE.BufferAttribute;
  const v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    // tousled locks: layered angular noise, stronger on the crown
    const a = Math.atan2(v.z, v.x), b = Math.acos(Math.max(-1, Math.min(1, v.y)));
    const n = Math.sin(a * 9 + b * 5) * 0.5 + Math.sin(a * 17 - b * 11 + 1.3) * 0.3 + (hash(Math.floor(a * 14) * 31 + Math.floor(b * 10)) - 0.5) * 0.5;
    const k = 1 + n * 0.035 * (0.4 + 0.6 * Math.max(0, v.y));
    p.setXYZ(i, v.x * k, v.y * k, v.z * k);
  }
  g.computeVertexNormals();
  return g;
}

function torsoGeometry() {
  // lathe profile (radius, height) for an oversized tee, then flattened front-to-back
  const prof: [number, number][] = [
    [0.001, 0.5], [0.15, 0.5], [0.158, 0.58], [0.152, 0.7], [0.158, 0.82], [0.172, 0.93], [0.178, 0.99], [0.16, 1.035], [0.11, 1.065], [0.055, 1.08], [0.001, 1.082],
  ];
  const g = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 64);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const fold = Math.sin(y * 60 + x * 20) * 0.0025 + Math.sin(y * 23 - x * 31) * 0.002; // fabric folds
    p.setXYZ(i, x * 1.22 + fold, y, z * 0.66 + fold * 0.5);
  }
  g.computeVertexNormals();
  return g;
}

function roundedRect(w: number, h: number, r: number) {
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

const lensVert = /* glsl */ `
  varying vec3 vW; varying vec3 vN;
  void main(){
    vec4 w = modelMatrix * vec4(position, 1.0);
    vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal);
    gl_Position = projectionMatrix * viewMatrix * w;
  }`;
const lensFrag = /* glsl */ `
  uniform sampler2D uScreen; uniform vec3 uSC; uniform vec3 uSN; uniform vec3 uSR; uniform vec3 uSU; uniform vec2 uSize;
  uniform vec3 uLamp; uniform vec3 uRim; uniform float uBright; uniform float uPanels; uniform float uTime;
  varying vec3 vW; varying vec3 vN;
  void main(){
    vec3 N = normalize(vN);
    vec3 I = normalize(vW - cameraPosition);
    if (dot(N, I) > 0.0) N = -N;
    vec3 R = reflect(I, N);
    float cosT = clamp(dot(-I, N), 0.0, 1.0);
    float F = 0.05 + 0.95 * pow(1.0 - cosT, 5.0);
    vec3 col = vec3(0.0);
    // reflected screen (a virtual plane slightly larger than the panel, so the UI reads in the curved lens)
    float dn = dot(R, uSN);
    if (dn < -0.05) {
      float t = dot(uSC - vW, uSN) / dn;
      vec3 hp = vW + R * t;
      vec2 uv = vec2(dot(hp - uSC, uSR) / uSize.x, dot(hp - uSC, uSU) / uSize.y) + 0.5;
      float inside = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
      vec3 s = texture2D(uScreen, uv).rgb;
      float edge = smoothstep(0.0, 0.03, uv.x) * smoothstep(1.0, 0.97, uv.x) * smoothstep(0.0, 0.03, uv.y) * smoothstep(1.0, 0.97, uv.y);
      col += s * inside * edge * uBright;
      // soft halo of the screen around it
      vec2 d = max(abs(uv - 0.5) - 0.5, 0.0);
      col += vec3(0.36, 0.22, 0.62) * exp(-length(d) * 9.0) * 0.25 * uBright;
    }
    // practical lamp (warm) and rim light (violet) as specular highlights
    vec3 L = normalize(uLamp - vW);
    col += vec3(1.0, 0.78, 0.45) * pow(max(dot(R, L), 0.0), 900.0) * 3.0;
    col += vec3(1.0, 0.78, 0.45) * pow(max(dot(R, L), 0.0), 40.0) * 0.12;
    vec3 Lr = normalize(uRim - vW);
    col += vec3(0.44, 0.15, 0.67) * pow(max(dot(R, Lr), 0.0), 60.0) * 0.6;
    // gold lines sweeping across the lens (the orbit's light catching it)
    float sweep = pow(max(0.0, sin(dot(R.xy, vec2(9.0, 3.0)) + uTime * 1.3)), 60.0);
    col += vec3(0.96, 0.83, 0.6) * sweep * 0.18;
    float strength = 0.4 + 0.5 * F;
    col *= strength;
    gl_FragColor = vec4(col, clamp(0.2 + max(col.r, max(col.g, col.b)) * 0.8, 0.0, 0.9));
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

export const Glasses: React.FC<{ screenTex: THREE.Texture; frame: number }> = ({ screenTex, frame }) => {
  const parts = useMemo(() => {
    const { lensW, lensH } = GLASSES;
    const shape = roundedRect(lensW, lensH, 0.013);
    const lensGeo = new THREE.ShapeGeometry(shape, 24);
    // bulge: convex toward the viewer (-Z of the face = local -Z)
    const p = lensGeo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i) / (lensW / 2), y = p.getY(i) / (lensH / 2);
      p.setZ(i, -0.006 * (1 - 0.5 * (x * x + y * y)));
    }
    lensGeo.computeVertexNormals();
    const rimPts = shape.getSpacedPoints(80).map((v) => new THREE.Vector3(v.x, v.y, 0));
    const rimGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rimPts, true), 120, 0.0012, 8, true);
    const gold = new THREE.MeshStandardMaterial({ color: C.gold, metalness: 1, roughness: 0.3, envMapIntensity: 1.6 });
    const lensMat = new THREE.ShaderMaterial({
      vertexShader: lensVert,
      fragmentShader: lensFrag,
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      uniforms: {
        uScreen: { value: screenTex },
        uSC: { value: new THREE.Vector3(...SCREEN_C) },
        uSN: { value: new THREE.Vector3(...SCREEN_N) },
        uSR: { value: new THREE.Vector3(1, 0, 0) },
        uSU: { value: new THREE.Vector3(0, Math.cos(LAPTOP.tilt), -Math.sin(LAPTOP.tilt)) },
        uSize: { value: new THREE.Vector2(SCREEN.w * 1.05, SCREEN.h * 1.05) },
        uLamp: { value: new THREE.Vector3(0.43, 1.07, -0.5) },
        uRim: { value: new THREE.Vector3(-0.95, 1.85, -1.25) },
        uBright: { value: 1 },
        uPanels: { value: 0 },
        uTime: { value: 0 },
      },
    });
    return { lensGeo, rimGeo, gold, lensMat };
  }, [screenTex]);
  parts.lensMat.uniforms.uTime.value = frame / 30;
  parts.lensMat.uniforms.uBright.value = 1.15;
  const { ipd, lensW, y, z } = GLASSES;
  const rel = (v: V3): V3 => [v[0] - HEAD[0], v[1] - HEAD[1], v[2] - HEAD[2]];
  const templeFront = (s: number): V3 => rel([s * (ipd / 2 + lensW / 2 + 0.002), y + 0.008, z + 0.004]);
  const templeBack = (s: number): V3 => rel([s * 0.083, HEAD[1] + 0.004, HEAD[2] + 0.025]);
  const templeHook = (s: number): V3 => rel([s * 0.08, HEAD[1] - 0.03, HEAD[2] + 0.05]);
  return (
    <group>
      {[-1, 1].map((s) => (
        <group key={s} position={rel([s * (ipd / 2), y, z])} rotation={[-0.17, s * 0.06, 0]}>
          <mesh geometry={parts.lensGeo} material={parts.lensMat} renderOrder={5} />
          <mesh geometry={parts.rimGeo} material={parts.gold} />
        </group>
      ))}
      <mesh position={rel([0, y + 0.01, z - 0.001])} rotation={[0, 0, 0]} material={parts.gold}>
        <torusGeometry args={[ipd / 2 - lensW / 2 + 0.002, 0.001, 8, 24, Math.PI]} />
      </mesh>
      {[-1, 1].map((s) => (
        <group key={`t${s}`}>
          <Limb a={templeFront(s)} b={templeBack(s)} r={0.0011} mat={parts.gold} />
          <Limb a={templeBack(s)} b={templeHook(s)} r={0.0011} mat={parts.gold} />
        </group>
      ))}
    </group>
  );
};

export const Student: React.FC<{ screenTex: THREE.Texture; visible: boolean }> = ({ screenTex, visible }) => {
  const frame = useCurrentFrame();
  const g = useMemo(() => ({ hair: hairGeometry(), torso: torsoGeometry(), skin: skin(), cloth: cloth(), handMat: new THREE.MeshStandardMaterial({ color: "#040203", roughness: 0.95, metalness: 0, envMapIntensity: 0.05 }), hairMat: withRim(new THREE.MeshStandardMaterial({ color: "#060507", roughness: 0.5, metalness: 0, envMapIntensity: 0.7 }), RIM, 3.5) }), []);
  RIM.uRimK.value = frame < SHOT.question.from ? 0.04 : frame >= SHOT.collapse.from + 20 ? 0.2 : 0.55;
  const t = frame / 30;
  const breath = Math.sin((t / 4.2) * Math.PI * 2);
  // the student reacts: looks up as the panels emerge, follows the hero panel a little during the orbit
  const lookUp = smooth(SHOT.reveal.from - 10, SHOT.reveal.from + 15, frame) * (1 - smooth(SHOT.collapse.from, SHOT.collapse.from + 30, frame));
  const macro = frame < SHOT.question.from ? 0.25 : 1; // nearly still during the macro
  const yaw = (noise1(t * 0.35, 4) * 0.06 + Math.sin(t * 0.7) * 0.02 * lookUp) * macro;
  const pitch = (-0.1 + noise1(t * 0.3, 5) * 0.025) * macro + lookUp * 0.14 + (1 - macro) * -0.1 * 0;
  const typing = frame < SHOT.reveal.from ? 1 : 1 - lookUp * 0.85;
  const hand = (s: number) => typing * (Math.abs(Math.sin(t * 9.5 + s * 1.7 + noise1(t * 2, s + 6) * 2)) * 0.006 + noise1(t * 3, s + 8) * 0.003);
  const shoulderY = 1.0 + breath * 0.003;
  const sh = (s: number): V3 => [s * 0.19, shoulderY, 0.035];
  const elbow = (s: number): V3 => [s * 0.235, 0.81 + hand(s) * 0.3, -0.1];
  const wrist = (s: number): V3 => [s * 0.125, 0.79 + hand(s), -0.33];
  const handP = (s: number): V3 => [s * 0.1, 0.778 + hand(s), -0.385];
  return (
    <group visible={visible}>
      <group position={[0, 0, 0.04]} scale={[1, 1 + breath * 0.004, 1 + breath * 0.008]}>
        <mesh geometry={g.torso} material={g.cloth} />
      </group>
      {[-1, 1].map((s) => (
        <group key={s}>
          <Limb a={sh(s)} b={elbow(s)} r={0.047} mat={g.cloth} />
          <Limb a={elbow(s)} b={wrist(s)} r={0.034} mat={frame >= SHOT.collapse.from ? g.handMat : g.skin} />
          <mesh position={handP(s)} scale={[0.04, 0.018, 0.055]} material={frame >= SHOT.collapse.from ? g.handMat : g.skin}>
            <sphereGeometry args={[1, 20, 14]} />
          </mesh>
        </group>
      ))}
      <Limb a={[0, 1.04, 0.045]} b={[0, 1.15, 0.035]} r={0.047} mat={g.skin} />
      <group position={HEAD} rotation={[pitch, yaw, noise1(t * 0.25, 7) * 0.02 * macro]}>
        <mesh scale={[0.077, 0.104, 0.097]} material={g.skin}>
          <sphereGeometry args={[1, 48, 36]} />
        </mesh>
        <mesh position={[0, 0.014, 0.014]} scale={[0.087, 0.1, 0.106]} geometry={g.hair} material={g.hairMat} />
        {[-1, 1].map((s) => (
          <mesh key={s} position={[s * 0.077, -0.008, 0.006]} scale={[0.011, 0.026, 0.018]} material={g.skin}>
            <sphereGeometry args={[1, 16, 12]} />
          </mesh>
        ))}
        {/* nose and brow: only ever seen in silhouette */}
        <mesh position={[0, -0.018, -0.1]} rotation={[-0.35, 0, 0]} scale={[0.013, 0.03, 0.02]} material={g.skin}>
          <sphereGeometry args={[1, 16, 12]} />
        </mesh>
        <Glasses screenTex={screenTex} frame={frame} />
      </group>
    </group>
  );
};
