/**
 * Space: after the push through the dark screen, a spiral galaxy in violet and lavender with a champagne core,
 * a deep star field, and an eclipse whose corona flares into a diamond ring before dissolving into the wordmark
 * (the wordmark itself is composited crisply in 2D by the overlay layer).
 */
import { useThree } from "@react-three/fiber";
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { C, SHOT } from "../src/config/cfg";
import { rng, smooth, V3 } from "../src/lib/anim";
import { SPACE } from "./camera";

const vert = /* glsl */ `
  attribute float aSize; attribute vec3 aColor; attribute float aPhase;
  uniform float uTime; uniform float uScale; uniform float uFade;
  varying vec3 vC; varying float vA;
  void main(){
    vC = aColor;
    vec3 p = position;
    // differential rotation: inner stars turn faster
    float r = length(p.xz);
    float ang = uTime * 0.03 / (0.4 + r * 0.12);
    float s = sin(ang), c = cos(ang);
    p.xz = mat2(c, -s, s, c) * p.xz;
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    float tw = 0.75 + 0.25 * sin(uTime * 2.0 + aPhase);
    vA = uFade * tw;
    gl_PointSize = aSize * uScale / max(0.1, -mv.z);
    gl_Position = projectionMatrix * mv;
  }`;
const frag = /* glsl */ `
  varying vec3 vC; varying float vA;
  void main(){
    vec2 d = gl_PointCoord - 0.5; float r = length(d) * 2.0;
    float a = exp(-r * r * 6.0) * vA;
    if (a < 0.004) discard;
    gl_FragColor = vec4(vC * a, a);
  }`;

function galaxy(n: number) {
  const r = rng(27);
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3), size = new Float32Array(n), ph = new Float32Array(n);
  const core = new THREE.Color(C.champagne), mid = new THREE.Color(C.lavender), arm = new THREE.Color(C.violet), deep = new THREE.Color(C.royal), white = new THREE.Color(C.white);
  for (let i = 0; i < n; i++) {
    const arms = 2;
    const rr = Math.pow(r(), 1.6) * 11 + 0.2;
    const armA = ((i % arms) / arms) * Math.PI * 2;
    const twist = rr * 0.55;
    const spread = (r() - 0.5) * (0.35 + rr * 0.06) * 2.2;
    const a = armA + twist + spread / Math.max(0.6, rr * 0.4);
    const y = (r() - 0.5) * (0.5 * Math.exp(-rr * 0.25) + 0.08);
    pos.set([Math.cos(a) * rr + (r() - 0.5) * 0.3, y, Math.sin(a) * rr + (r() - 0.5) * 0.3], i * 3);
    const t = Math.min(1, rr / 9);
    const c = rr < 1.6 ? core.clone().lerp(mid, rr / 1.6) : mid.clone().lerp(arm, Math.min(1, (rr - 1.6) / 4)).lerp(deep, Math.max(0, t - 0.6));
    if (r() < 0.06) c.copy(white);
    if (r() < 0.04) c.copy(core);
    const b = rr < 1.6 ? 0.45 : 0.55 + r() * 0.5;
    col.set([c.r * b, c.g * b, c.b * b], i * 3);
    size.set([rr < 1.2 ? 40 + r() * 30 : 30 + r() * 50 + (r() < 0.02 ? 90 : 0)], i);
    ph.set([r() * 6.28], i);
  }
  return { pos, col, size, ph };
}

function stars(n: number) {
  const r = rng(91);
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3), size = new Float32Array(n), ph = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1, th = r() * Math.PI * 2, rad = 40 + r() * 100;
    const s = Math.sqrt(1 - u * u);
    pos.set([Math.cos(th) * s * rad, u * rad, Math.sin(th) * s * rad], i * 3);
    const warm = r() < 0.15;
    const b = 0.5 + r() * 0.8;
    col.set(warm ? [0.96 * b, 0.83 * b, 0.6 * b] : [0.85 * b, 0.8 * b, 1.0 * b], i * 3);
    size.set([90 + r() * 160 + (r() < 0.03 ? 300 : 0)], i);
    ph.set([r() * 6.28], i);
  }
  return { pos, col, size, ph };
}

function usePoints(data: ReturnType<typeof galaxy>) {
  return useMemo(() => {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(data.pos, 3));
    geo.setAttribute("aColor", new THREE.BufferAttribute(data.col, 3));
    geo.setAttribute("aSize", new THREE.BufferAttribute(data.size, 1));
    geo.setAttribute("aPhase", new THREE.BufferAttribute(data.ph, 1));
    const mat = new THREE.ShaderMaterial({ vertexShader: vert, fragmentShader: frag, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTime: { value: 0 }, uScale: { value: 2.4 }, uFade: { value: 1 } } });
    return { geo, mat };
  }, [data]);
}

const coronaFrag = /* glsl */ `
  uniform float uTime; uniform float uR; uniform float uFlare; uniform float uFade; uniform float uDiamond;
  varying vec2 vUv;
  float h(float x){ return fract(sin(x * 91.7) * 43758.5453); }
  void main(){
    vec2 p = (vUv - 0.5) * 6.0; // plane spans [-3,3] m = 12 moon radii
    float r = length(p) / uR; float a = atan(p.y, p.x);
    float streak = 0.0;
    for (int k = 0; k < 7; k++) { float fk = float(k); streak += pow(max(0.0, cos(a * (3.0 + fk) + fk * 1.7 + uTime * 0.05 * (fk + 1.0))), 12.0 + fk * 4.0) * (0.5 + h(fk)); }
    float ring = exp(-max(0.0, r - 1.0) * 9.0) * step(1.0, r);
    float halo = exp(-max(0.0, r - 1.0) * (3.2 - 1.0 * uFlare)) * step(0.98, r);
    vec3 gold = vec3(0.96, 0.83, 0.60), lav = vec3(0.79, 0.65, 1.0), ivory = vec3(1.0, 0.96, 0.9);
    vec3 col = ivory * ring * (0.9 + uFlare * 0.8) + mix(gold, lav, smoothstep(1.0, 2.6, r)) * halo * (0.25 + streak * 0.35) * (0.6 + 0.6 * uFlare);
    // diamond ring: a bead of light on the limb
    vec2 dp = p - uR * vec2(cos(0.75), sin(0.75));
    col += ivory * exp(-dot(dp, dp) * 260.0) * uDiamond * 4.0 + gold * exp(-dot(dp, dp) * 30.0) * uDiamond * 0.5;
    col *= smoothstep(3.0, 1.6, length(p));
    float al = clamp(max(col.r, max(col.g, col.b)), 0.0, 1.0);
    gl_FragColor = vec4(col * uFade, al * uFade);
  }`;

export const Celestial: React.FC<{ visible: boolean }> = ({ visible }) => {
  const frame = useCurrentFrame();
  const { size } = useThree();
  const g = usePoints(useMemo(() => galaxy(42000), []));
  const s = usePoints(useMemo(() => stars(5000), []));
  const corona = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
        fragmentShader: coronaFrag,
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        uniforms: { uTime: { value: 0 }, uR: { value: 0.5 }, uFlare: { value: 0 }, uFade: { value: 1 }, uDiamond: { value: 0 } },
      }),
    [],
  );
  const moonMat = useMemo(() => new THREE.MeshBasicMaterial({ color: "#020104", transparent: true }), []);
  const t = frame / 30;
  const scale = size.height / 800;
  const appear = 0.25 + 0.75 * smooth(SHOT.celestial.from, SHOT.celestial.from + 14, frame);
  // eclipse timeline: corona swells, diamond ring flashes, then everything gives way to the wordmark
  const E0 = SHOT.celestial.from + 12;
  const flare = smooth(E0, E0 + 30, frame);
  const diamond = Math.exp(-Math.pow((frame - (E0 + 32)) / 5, 2));
  const dissolve = smooth(E0 + 34, E0 + 52, frame);
  for (const m of [g.mat, s.mat]) {
    m.uniforms.uTime.value = t;
    m.uniforms.uScale.value = scale;
  }
  g.mat.uniforms.uFade.value = appear * (1 - 0.55 * smooth(SHOT.cta.from, SHOT.cta.from + 30, frame));
  s.mat.uniforms.uFade.value = appear;
  corona.uniforms.uTime.value = t;
  corona.uniforms.uFlare.value = flare;
  corona.uniforms.uDiamond.value = diamond;
  corona.uniforms.uFade.value = smooth(E0 - 6, E0 + 10, frame) * (1 - dissolve);
  moonMat.opacity = 1 - dissolve;
  const ecl: V3 = [SPACE[0], SPACE[1] + 0.35, SPACE[2]];
  return (
    <group visible={visible}>
      <points geometry={s.geo} material={s.mat} position={SPACE} userData={{ noDepth: true }} frustumCulled={false} />
      <group position={[SPACE[0] + 2.2, SPACE[1] - 2.6, SPACE[2] - 8]} rotation={[0.95, 0.15, 0.5]}>
        <points geometry={g.geo} material={g.mat} userData={{ noDepth: true }} frustumCulled={false} />
      </group>
      <group position={ecl}>
        <mesh material={moonMat} renderOrder={3}>
          <circleGeometry args={[0.5, 96]} />
        </mesh>
        <mesh material={corona} position={[0, 0, -0.01]} renderOrder={2} userData={{ noDepth: true }}>
          <planeGeometry args={[6, 6]} />
        </mesh>
      </group>
    </group>
  );
};
