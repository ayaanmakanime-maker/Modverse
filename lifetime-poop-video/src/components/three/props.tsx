// Procedural props for the whole film: cartoon poop (hero + instanced piles), burgers, cars,
// SUVs, tanker trucks, glass tanks with golden liquid, bathtubs, bottles, cement sacks,
// calculator, scales, toilets, conveyors, pipes, houses, palms, trophies, particles, signs.
// Every mesh is built from primitives at runtime; materials are physically based.
import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mat } from "./Toon";
import { mulberry32, fbm3 } from "../../lib/math";
import { DISPLAY } from "../../lib/fonts";

export type V3 = [number, number, number];
type GP = { position?: V3; rotation?: V3; scale?: number | V3 };
const sc = (s?: number | V3): V3 | undefined => (typeof s === "number" ? [s, s, s] : s);

// ---- colours & materials ------------------------------------------------------------------
export const POOP = "#7b4a28";
export const PEE = "#f6c52e";
export const poopMat = () => mat(POOP, 0.32, 0, { clearcoat: 0.7, clearcoatRoughness: 0.25 });
export const peeMat = () => mat(PEE, 0.08, 0, { transparent: true, opacity: 0.86, emissive: "#a86b00", emissiveIntensity: 0.18, clearcoat: 1 });
export const glassMat = () => mat("#e6f7ff", 0.04, 0, { transparent: true, opacity: 0.16, clearcoat: 1, depthWrite: false });
export const goldMat = () => mat("#ffc83a", 0.16, 1, {});
export const chromeMat = () => mat("#dfe6ee", 0.12, 1, {});

const colored = (g: THREE.BufferGeometry, color: string) => {
  const c = new THREE.Color(color);
  const n = g.attributes.position.count;
  const arr = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) arr.set([c.r, c.g, c.b], i * 3);
  g.setAttribute("color", new THREE.BufferAttribute(arr, 3));
  return g;
};
const tf = (g: THREE.BufferGeometry, p: V3, r: V3 = [0, 0, 0], s: V3 = [1, 1, 1]) =>
  g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new THREE.Vector3(...s)));

// ---- poop ---------------------------------------------------------------------------------
let _poopGeo: THREE.BufferGeometry | null = null;
/** Classic soft-serve swirl, ~1 unit tall, base on y=0. */
export function poopGeometry() {
  if (_poopGeo) return _poopGeo;
  const parts = [
    tf(new THREE.SphereGeometry(0.5, 20, 12), [0, 0.17, 0], [0, 0, 0], [1, 0.42, 1]),
    tf(new THREE.TorusGeometry(0.37, 0.19, 12, 26), [0, 0.22, 0], [Math.PI / 2, 0, 0]),
    tf(new THREE.TorusGeometry(0.26, 0.165, 12, 24), [0.02, 0.5, 0], [Math.PI / 2 + 0.06, 0, 0]),
    tf(new THREE.TorusGeometry(0.15, 0.13, 10, 20), [0, 0.74, 0.01], [Math.PI / 2 - 0.05, 0, 0]),
    tf(new THREE.ConeGeometry(0.13, 0.3, 14), [0.03, 0.94, 0], [0, 0, -0.35]),
  ];
  _poopGeo = mergeGeometries(parts)!;
  return _poopGeo;
}

/** Hero poop with optional googly face. */
export const Poop: React.FC<GP & { face?: boolean; smile?: boolean; squash?: number }> = ({ face, smile = true, squash = 1, ...g }) => (
  <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
    <group scale={[1 / Math.sqrt(squash), squash, 1 / Math.sqrt(squash)]}>
      <mesh geometry={poopGeometry()} material={poopMat()} castShadow receiveShadow />
      {face ? (
        <group position={[0, 0.5, 0.36]}>
          {[-1, 1].map((s) => (
            <group key={s} position={[s * 0.12, 0.07, 0]}>
              <mesh material={mat("#fff", 0.1, 0, { clearcoat: 1 })} scale={[0.09, 0.11, 0.06]}><sphereGeometry args={[1, 16, 12]} /></mesh>
              <mesh material={mat("#111", 0.1)} position={[0, -0.01, 0.05]} scale={[0.045, 0.055, 0.02]}><sphereGeometry args={[1, 12, 8]} /></mesh>
            </group>
          ))}
          <mesh material={mat("#2a0c06", 0.6)} position={[0, -0.1, 0.02]} rotation={[0, 0, smile ? Math.PI : 0]} scale={[0.1, 0.07, 0.1]}>
            <torusGeometry args={[1, 0.22, 8, 16, Math.PI]} />
          </mesh>
        </group>
      ) : null}
    </group>
  </group>
);

/** Instanced mesh helper: transforms computed once (or every frame when `deps` change). */
export const Instanced: React.FC<{
  geometry: THREE.BufferGeometry; material: THREE.Material; count: number; visible?: number;
  at: (i: number, m: THREE.Matrix4) => void; deps?: unknown[]; shadow?: boolean; colors?: (i: number) => string;
}> = ({ geometry, material, count, visible, at, deps = [], shadow = true, colors }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  useLayoutEffect(() => {
    const m = ref.current!;
    const M = new THREE.Matrix4();
    for (let i = 0; i < count; i++) { at(i, M); m.setMatrixAt(i, M); }
    m.instanceMatrix.needsUpdate = true;
    if (colors) { const c = new THREE.Color(); for (let i = 0; i < count; i++) m.setColorAt(i, c.set(colors(i))); if (m.instanceColor) m.instanceColor.needsUpdate = true; }
    m.computeBoundingSphere();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  useLayoutEffect(() => { ref.current!.count = Math.max(0, Math.min(count, Math.floor(visible ?? count))); });
  return <instancedMesh ref={ref} args={[geometry, material, count]} castShadow={shadow} receiveShadow frustumCulled={false} />;
};
export const compose = (m: THREE.Matrix4, p: V3, r: V3 = [0, 0, 0], s: number | V3 = 1) =>
  m.compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new THREE.Vector3(...(sc(s) as V3)));

/** A heap of poops: instances fill a cone from the bottom up; `fill` 0..1 grows it. */
export const PoopPile: React.FC<GP & { count: number; radius: number; height: number; fill: number; seed?: number; size?: number }> = ({ count, radius, height, fill, seed = 3, size = 1, ...g }) => {
  const pts = useMemo(() => {
    // uniform in the cone's volume, revealed in order of r/R + y/H so the heap grows as a self-similar cone
    const r = mulberry32(seed), out: { p: V3; ry: number; s: number; k: number }[] = [];
    while (out.length < count) {
      const rr = radius * Math.sqrt(r()), y = height * r();
      const k = rr / radius + y / height;
      if (k > 1) continue;
      const a = r() * Math.PI * 2;
      out.push({ p: [Math.cos(a) * rr, y * 0.92, Math.sin(a) * rr], ry: r() * 6.28, s: size * (0.75 + r() * 0.5), k });
    }
    out.sort((a, b) => a.k - b.k);
    return out;
  }, [count, radius, height, seed, size]);
  return (
    <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
      <Instanced geometry={poopGeometry()} material={poopMat()} count={count} visible={fill * count} at={(i, m) => compose(m, pts[i].p, [(i % 7) * 0.08 - 0.24, pts[i].ry, 0], pts[i].s)} />
    </group>
  );
};

// ---- food ---------------------------------------------------------------------------------
let _burger: THREE.BufferGeometry | null = null;
export function burgerGeometry() {
  if (_burger) return _burger;
  const bunTop = tf(new THREE.SphereGeometry(0.5, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), [0, 0.42, 0], [0, 0, 0], [1, 0.62, 1]);
  const parts = [
    colored(tf(new THREE.CylinderGeometry(0.5, 0.46, 0.14, 18), [0, 0.07, 0]), "#e0a050"),
    colored(tf(new THREE.CylinderGeometry(0.53, 0.53, 0.13, 18), [0, 0.2, 0]), "#5a2e17"),
    colored(tf(new THREE.BoxGeometry(0.85, 0.03, 0.85), [0, 0.28, 0], [0, 0.4, 0]), "#ffcc33"),
    colored(tf(new THREE.CylinderGeometry(0.56, 0.56, 0.04, 14), [0, 0.32, 0]), "#5fbf3c"),
    colored(tf(new THREE.CylinderGeometry(0.42, 0.42, 0.05, 14), [0, 0.37, 0]), "#e8412c"),
    colored(bunTop, "#e9a24b"),
  ];
  _burger = mergeGeometries(parts)!;
  return _burger;
}
export const vcMat = () => mat("#ffffff", 0.55, 0, { vertexColors: true, clearcoat: 0.3 });
export const Burger: React.FC<GP> = (g) => (
  <mesh geometry={burgerGeometry()} material={vcMat()} position={g.position} rotation={g.rotation} scale={sc(g.scale)} castShadow />
);

// ---- text textures ------------------------------------------------------------------------
const texCache = new Map<string, THREE.CanvasTexture>();
export function textTexture(lines: string[], o: { w?: number; h?: number; bg?: string; fg?: string; font?: string; size?: number; border?: string; weight?: string; radius?: number; stroke?: string } = {}) {
  const key = JSON.stringify([lines, o]);
  if (texCache.has(key)) return texCache.get(key)!;
  const w = o.w ?? 512, h = o.h ?? 256;
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const g = c.getContext("2d")!;
  if (o.bg) {
    g.fillStyle = o.bg;
    const r = o.radius ?? 18;
    g.beginPath(); g.roundRect(0, 0, w, h, r); g.fill();
    if (o.border) { g.lineWidth = Math.max(6, h * 0.04); g.strokeStyle = o.border; g.beginPath(); g.roundRect(g.lineWidth / 2, g.lineWidth / 2, w - g.lineWidth, h - g.lineWidth, r); g.stroke(); }
  }
  const size = o.size ?? Math.floor(h / (lines.length + 0.6));
  g.font = `${o.weight ?? "400"} ${size}px ${o.font ?? DISPLAY}`;
  g.textAlign = "center"; g.textBaseline = "middle";
  lines.forEach((ln, i) => {
    const y = h / 2 + (i - (lines.length - 1) / 2) * size * 1.08 + size * 0.06;
    let s = size;
    while (g.measureText(ln).width > w * 0.9 && s > 8) { s -= 2; g.font = `${o.weight ?? "400"} ${s}px ${o.font ?? DISPLAY}`; }
    if (o.stroke) { g.lineWidth = s * 0.14; g.strokeStyle = o.stroke; g.lineJoin = "round"; g.strokeText(ln, w / 2, y); }
    g.fillStyle = o.fg ?? "#fff";
    g.fillText(ln, w / 2, y);
    g.font = `${o.weight ?? "400"} ${size}px ${o.font ?? DISPLAY}`;
  });
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  texCache.set(key, t);
  return t;
}
export const Sign: React.FC<GP & { lines: string[]; w: number; h: number; bg?: string; fg?: string; border?: string; emissive?: number; font?: string; px?: number; stroke?: string; double?: boolean }> = ({ lines, w, h, bg, fg, border, emissive = 0, font, px = 512, stroke, double, ...g }) => {
  const tex = textTexture(lines, { w: px, h: Math.round((px * h) / w), bg, fg, border, font, stroke });
  return (
    <mesh position={g.position} rotation={g.rotation} scale={sc(g.scale)} castShadow={!!bg}>
      <planeGeometry args={[w, h]} />
      <meshStandardMaterial map={tex} transparent={!bg} roughness={0.6} emissive="#ffffff" emissiveMap={emissive ? tex : null} emissiveIntensity={emissive} side={double ? THREE.DoubleSide : THREE.FrontSide} />
    </mesh>
  );
};

// ---- ground textures ----------------------------------------------------------------------
const groundCache = new Map<string, THREE.CanvasTexture>();
export function groundTexture(kind: "grass" | "asphalt" | "tiles" | "concrete" | "lab" | "poolTile" | "stone" | "sand", rep = 8) {
  const key = kind + rep;
  if (groundCache.has(key)) return groundCache.get(key)!;
  const N = 256, c = document.createElement("canvas");
  c.width = c.height = N;
  const g = c.getContext("2d")!;
  const img = g.createImageData(N, N);
  const base: Record<string, [number, number, number, number]> = {
    grass: [92, 170, 70, 26], asphalt: [70, 74, 82, 14], tiles: [196, 200, 206, 10], concrete: [168, 166, 160, 16],
    lab: [214, 222, 232, 6], poolTile: [120, 200, 230, 10], stone: [222, 206, 178, 14], sand: [236, 214, 170, 14],
  };
  const [r0, g0, b0, v] = base[kind];
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const n = fbm3(x / 22, y / 22, kind.length, 4) - 0.5, f = fbm3(x / 3, y / 3, 7, 2) - 0.5;
    let k = 1 + n * v * 0.025 + f * v * 0.012;
    if (kind === "tiles" || kind === "lab" || kind === "poolTile") { if (x % 64 < 2 || y % 64 < 2) k *= 0.8; }
    if (kind === "stone") { if (x % 128 < 3 || (y + (Math.floor(x / 128) % 2) * 32) % 64 < 3) k *= 0.82; }
    if (kind === "asphalt" && Math.abs(fbm3(x / 9, y / 9, 3, 2) - 0.5) < 0.01) k *= 1.2;
    const i = (y * N + x) * 4;
    img.data[i] = Math.min(255, r0 * k); img.data[i + 1] = Math.min(255, g0 * k); img.data[i + 2] = Math.min(255, b0 * k); img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rep, rep);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  groundCache.set(key, t);
  return t;
}
export const Ground: React.FC<{ kind: Parameters<typeof groundTexture>[0]; size?: number; rep?: number; position?: V3; color?: string; rough?: number }> = ({ kind, size = 200, rep = 30, position = [0, 0, 0], color = "#ffffff", rough = 0.9 }) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} position={position} receiveShadow>
    <planeGeometry args={[size, size]} />
    <meshStandardMaterial map={groundTexture(kind, rep)} color={color} roughness={rough} />
  </mesh>
);

// ---- vehicles -----------------------------------------------------------------------------
const rbox = (w: number, h: number, d: number, r = 0.12) => new RoundedBoxGeometry(w, h, d, 3, r);
const wheelGeo = new THREE.CylinderGeometry(0.38, 0.38, 0.28, 24).rotateZ(Math.PI / 2);
const rimGeo = new THREE.CylinderGeometry(0.22, 0.22, 0.3, 16).rotateZ(Math.PI / 2);
const Wheel: React.FC<{ p: V3; spin: number; r?: number }> = ({ p, spin, r = 1 }) => (
  <group position={p} rotation={[spin, 0, 0]} scale={r}>
    <mesh geometry={wheelGeo} material={mat("#1c1c1e", 0.8)} castShadow />
    <mesh geometry={rimGeo} material={chromeMat()} />
  </group>
);
const paint = (c: string) => mat(c, 0.28, 0.45, { clearcoat: 1, clearcoatRoughness: 0.06 });
const windowMat = () => mat("#16212c", 0.05, 0.3, { clearcoat: 1 });

/** Low wedge sports car, length ~4.2 along +z. */
export const SportsCar: React.FC<GP & { color?: string; spin?: number; lights?: number }> = ({ color = "#e5202e", spin = 0, lights = 0, ...g }) => (
  <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
    <mesh geometry={useMemo(() => rbox(1.9, 0.55, 4.3, 0.22), [])} material={paint(color)} position={[0, 0.55, 0]} castShadow receiveShadow />
    <mesh geometry={useMemo(() => rbox(1.45, 0.48, 1.9, 0.24), [])} material={windowMat()} position={[0, 0.95, -0.2]} rotation={[0.04, 0, 0]} castShadow />
    <mesh geometry={useMemo(() => rbox(1.95, 0.1, 0.5, 0.04), [])} material={paint(color)} position={[0, 1.08, -2.0]} castShadow />
    {[-0.7, 0.7].map((x) => <mesh key={x} material={mat("#222", 0.4)} position={[x, 0.85, -1.95]} scale={[0.06, 0.32, 0.12]}><boxGeometry /></mesh>)}
    {[-0.62, 0.62].map((x) => <mesh key={`h${x}`} material={mat("#fffbe8", 0.2, 0, { emissive: "#fff4c0", emissiveIntensity: 0.5 + lights * 3 })} position={[x, 0.62, 2.14]} scale={[0.32, 0.12, 0.06]}><sphereGeometry args={[1, 12, 8]} /></mesh>)}
    {[-0.62, 0.62].map((x) => <mesh key={`t${x}`} material={mat("#ff1a1a", 0.3, 0, { emissive: "#ff0000", emissiveIntensity: 1.2 })} position={[x, 0.66, -2.15]} scale={[0.3, 0.08, 0.05]}><boxGeometry /></mesh>)}
    {[[-0.92, 1.35], [0.92, 1.35], [-0.92, -1.35], [0.92, -1.35]].map(([x, z]) => <Wheel key={`${x}${z}`} p={[x, 0.38, z]} spin={spin} />)}
  </group>
);

/** Boxy SUV (~1,870 kg in the film's comparison), length ~4.6 along +z. */
export const SUV: React.FC<GP & { color?: string; spin?: number }> = ({ color = "#2e7d32", spin = 0, ...g }) => (
  <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
    <mesh geometry={useMemo(() => rbox(2.0, 1.0, 4.6, 0.25), [])} material={paint(color)} position={[0, 0.95, 0]} castShadow receiveShadow />
    <mesh geometry={useMemo(() => rbox(1.9, 0.8, 3.0, 0.25), [])} material={paint(color)} position={[0, 1.75, -0.4]} castShadow />
    <mesh geometry={useMemo(() => rbox(1.94, 0.55, 2.9, 0.18), [])} material={windowMat()} position={[0, 1.8, -0.4]} />
    <mesh material={chromeMat()} position={[0, 2.2, -0.4]} scale={[1.6, 0.06, 2.4]}><boxGeometry /></mesh>
    {[-0.65, 0.65].map((x) => <mesh key={x} material={mat("#fffbe8", 0.2, 0, { emissive: "#fff4c0", emissiveIntensity: 0.6 })} position={[x, 1.1, 2.29]} scale={[0.28, 0.14, 0.05]}><boxGeometry /></mesh>)}
    {[[-1.0, 1.5], [1.0, 1.5], [-1.0, -1.5], [1.0, -1.5]].map(([x, z]) => <Wheel key={`${x}${z}`} p={[x, 0.45, z]} spin={spin} r={1.2} />)}
  </group>
);

/** Tanker truck with a big chrome tank and a painted sign; length ~8 along +z. */
export const TankerTruck: React.FC<GP & { color?: string; spin?: number; label?: string[]; small?: boolean }> = ({ color = "#1e88e5", spin = 0, label = ["LIQUID", "ASSETS"], small, ...g }) => {
  const tankLen = small ? 2.2 : 5.2;
  return (
    <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
      <mesh geometry={useMemo(() => rbox(2.3, 2.0, 2.2, 0.25), [])} material={paint(color)} position={[0, 1.6, 3.0]} castShadow />
      <mesh geometry={useMemo(() => rbox(2.32, 0.8, 1.2, 0.15), [])} material={windowMat()} position={[0, 2.05, 3.55]} />
      <mesh material={mat("#37474f", 0.7)} position={[0, 0.75, 0]} scale={[1.6, 0.3, 7.6]} castShadow><boxGeometry /></mesh>
      <group position={[0, 2.0, small ? 0.9 : -0.6]}>
        <mesh material={chromeMat()} rotation={[Math.PI / 2, 0, 0]} scale={[1.15, tankLen, 1.15]} castShadow><cylinderGeometry args={[1, 1, 1, 28]} /></mesh>
        {[-1, 1].map((s) => <mesh key={s} material={chromeMat()} position={[0, 0, (s * tankLen) / 2]} scale={[1.15, 1.15, 0.3]}><sphereGeometry args={[1, 24, 12]} /></mesh>)}
        {!small ? <Sign lines={label} w={3.6} h={1.3} bg="#f6c52e" fg="#5a3200" border="#5a3200" position={[1.18, 0, 0]} rotation={[0, Math.PI / 2, 0]} /> : <Sign lines={["880 L"]} w={1.6} h={0.8} bg="#f6c52e" fg="#5a3200" border="#5a3200" position={[1.18, 0, 0]} rotation={[0, Math.PI / 2, 0]} />}
      </group>
      {[3.2, -1.2, -2.6].filter((z) => !small || z > 0 || z === -1.2).map((z) => [-1.05, 1.05].map((x) => <Wheel key={`${x}${z}`} p={[x, 0.5, z]} spin={spin} r={1.3} />))}
    </group>
  );
};

// ---- liquid containers --------------------------------------------------------------------
/** Glass cylinder tank with golden liquid filled to `level` (0..1), surface and bubbles. */
export const Tank: React.FC<GP & { level: number; height?: number; radius?: number; t?: number; bubbles?: number; glass?: boolean }> = ({ level, height = 4, radius = 1.2, t = 0, bubbles = 30, glass = true, ...g }) => {
  const lv = Math.max(0.001, Math.min(1, level)) * height * 0.96;
  const bub = useMemo(() => { const r = mulberry32(9); return Array.from({ length: bubbles }, () => [r(), r(), r(), r()]); }, [bubbles]);
  return (
    <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
      <mesh material={peeMat()} position={[0, lv / 2 + 0.02, 0]} scale={[radius * 0.96, lv, radius * 0.96]}><cylinderGeometry args={[1, 1, 1, 36]} /></mesh>
      <mesh material={mat("#ffe27a", 0.05, 0, { transparent: true, opacity: 0.9, emissive: "#ffcc33", emissiveIntensity: 0.25 })} position={[0, lv + 0.025, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[radius * 0.96, 36]} /></mesh>
      {bub.map(([a, b, c, d], i) => {
        const y = ((t * (0.25 + d * 0.35) + c) % 1) * lv;
        const rr = Math.sqrt(a) * radius * 0.8, an = b * 6.283;
        return level > 0.02 ? <mesh key={i} material={mat("#fff6c8", 0.1, 0, { transparent: true, opacity: 0.6 })} position={[Math.cos(an) * rr, y + 0.05, Math.sin(an) * rr]} scale={0.03 + d * 0.05}><sphereGeometry args={[1, 8, 6]} /></mesh> : null;
      })}
      {glass ? (
        <>
          <mesh material={glassMat()} position={[0, height / 2, 0]} scale={[radius, height, radius]} renderOrder={2}><cylinderGeometry args={[1, 1, 1, 40, 1, true]} /></mesh>
          {[0, height].map((y) => <mesh key={y} material={chromeMat()} position={[0, y, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[radius, radius, radius]} castShadow><torusGeometry args={[1, 0.05, 10, 40]} /></mesh>)}
          {[0.25, 0.5, 0.75].map((f) => <mesh key={f} material={mat("#ffffff", 0.4, 0, { transparent: true, opacity: 0.35 })} position={[0, height * f, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[radius * 1.005, radius * 1.005, 1]}><torusGeometry args={[1, 0.012, 6, 40]} /></mesh>)}
        </>
      ) : null}
    </group>
  );
};

let _tub: THREE.BufferGeometry | null = null;
export function bathtubGeometry() {
  if (_tub) return _tub;
  const parts = [
    colored(tf(new RoundedBoxGeometry(1.0, 0.55, 1.9, 3, 0.22), [0, 0.42, 0]), "#f7f7f5"),
    colored(tf(new THREE.CylinderGeometry(0.06, 0.04, 0.2, 8), [-0.38, 0.1, 0.75]), "#d4af37"),
    colored(tf(new THREE.CylinderGeometry(0.06, 0.04, 0.2, 8), [0.38, 0.1, 0.75]), "#d4af37"),
    colored(tf(new THREE.CylinderGeometry(0.06, 0.04, 0.2, 8), [-0.38, 0.1, -0.75]), "#d4af37"),
    colored(tf(new THREE.CylinderGeometry(0.06, 0.04, 0.2, 8), [0.38, 0.1, -0.75]), "#d4af37"),
    colored(tf(new THREE.BoxGeometry(0.84, 0.02, 1.7), [0, 0.68, 0]), PEE),
  ].map((g) => (g.index ? g.toNonIndexed() : g)); // RoundedBox is non-indexed: merge needs all alike
  _tub = mergeGeometries(parts)!;
  return _tub;
}

let _bottle: THREE.BufferGeometry | null = null;
export function bottleGeometry() {
  if (_bottle) return _bottle;
  const prof = [[0, 0], [0.16, 0], [0.18, 0.04], [0.18, 0.5], [0.12, 0.66], [0.06, 0.74], [0.06, 0.82], [0, 0.82]].map(([x, y]) => new THREE.Vector2(x, y));
  const body = colored(new THREE.LatheGeometry(prof, 10), PEE);
  const cap = colored(tf(new THREE.CylinderGeometry(0.07, 0.07, 0.07, 10), [0, 0.85, 0]), "#e53935");
  const label = colored(tf(new THREE.CylinderGeometry(0.185, 0.185, 0.16, 10, 1, true), [0, 0.3, 0]), "#ffffff");
  _bottle = mergeGeometries([body, cap, label])!;
  return _bottle;
}

let _sack: THREE.BufferGeometry | null = null;
export function sackGeometry() {
  if (_sack) return _sack;
  _sack = new RoundedBoxGeometry(1.0, 0.32, 0.62, 3, 0.13);
  return _sack;
}
export const sackMat = () => {
  const t = textTexture(["50 KG"], { w: 256, h: 128, bg: "#d9cbb0", fg: "#6d5a3a", radius: 4 });
  return mat("#ffffff", 0.95, 0, { map: t });
};

// ---- toilet & trophy ----------------------------------------------------------------------
export const Toilet: React.FC<GP & { gold?: boolean; lid?: number; swirl?: number }> = ({ gold, lid = 0, swirl = 0, ...g }) => {
  const m = gold ? goldMat() : mat("#fbfbfb", 0.12, 0, { clearcoat: 1 });
  const bowl = useMemo(() => new THREE.LatheGeometry([[0, 0], [0.3, 0], [0.32, 0.1], [0.38, 0.5], [0.46, 0.75], [0.48, 0.8], [0.4, 0.8], [0.28, 0.55], [0.0, 0.5]].map(([x, y]) => new THREE.Vector2(x, y)), 32), []);
  return (
    <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
      <mesh geometry={bowl} material={m} scale={[1, 1, 1.25]} castShadow receiveShadow />
      <mesh material={m} position={[0, 0.81, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1, 1.25, 1]} castShadow><torusGeometry args={[0.42, 0.06, 12, 32]} /></mesh>
      {!gold ? <mesh material={mat("#7fd3ff", 0.05, 0, { transparent: true, opacity: 0.8 })} position={[0, 0.62, 0]} rotation={[-Math.PI / 2, 0, swirl]} scale={[1, 1.2, 1]}><circleGeometry args={[0.3, 24]} /></mesh> : null}
      <group position={[0, 0.84, -0.52]} rotation={[-lid * 1.6, 0, 0]}>
        <mesh material={m} position={[0, 0, 0.52]} scale={[0.46, 0.05, 0.58]} castShadow><sphereGeometry args={[1, 24, 8]} /></mesh>
      </group>
      <mesh geometry={useMemo(() => rbox(0.86, 0.85, 0.36, 0.08), [])} material={m} position={[0, 1.15, -0.62]} castShadow />
      <mesh material={chromeMat()} position={[0.32, 1.45, -0.42]} scale={[0.16, 0.05, 0.05]}><boxGeometry /></mesh>
    </group>
  );
};
export const Trophy: React.FC<GP> = (g) => {
  const cup = useMemo(() => new THREE.LatheGeometry([[0, 0], [0.4, 0], [0.4, 0.15], [0.12, 0.2], [0.08, 0.5], [0.15, 0.6], [0.45, 0.9], [0.5, 1.3], [0.46, 1.3], [0.4, 0.95], [0, 0.8]].map(([x, y]) => new THREE.Vector2(x, y)), 32), []);
  return (
    <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
      <mesh geometry={cup} material={goldMat()} castShadow />
      {[-1, 1].map((s) => <mesh key={s} material={goldMat()} position={[s * 0.5, 1.05, 0]} rotation={[0, 0, s * 0.3]} scale={[0.18, 0.22, 0.18]}><torusGeometry args={[1, 0.2, 8, 20]} /></mesh>)}
      <Poop position={[0, 1.22, 0]} scale={0.32} />
    </group>
  );
};

// ---- factory parts --------------------------------------------------------------------------
/** Conveyor belt along +x with moving slats. */
export const Conveyor: React.FC<GP & { length: number; t: number; speed?: number; width?: number }> = ({ length, t, speed = 1, width = 1.2, ...g }) => {
  const slats = Math.floor(length / 0.4);
  return (
    <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
      <mesh material={mat("#546e7a", 0.5, 0.6)} position={[0, 0.55, 0]} scale={[length, 0.2, width + 0.2]} castShadow receiveShadow><boxGeometry /></mesh>
      {Array.from({ length: slats }, (_, i) => {
        const x = (((i * 0.4 + t * speed) % length) + length) % length - length / 2;
        return <mesh key={i} material={mat(i % 2 ? "#263238" : "#37474f", 0.8)} position={[x, 0.66, 0]} scale={[0.36, 0.03, width]} receiveShadow><boxGeometry /></mesh>;
      })}
      {[-1, 1].map((s) => <mesh key={s} material={mat("#ffca28", 0.4, 0.3)} position={[0, 0.72, (s * (width + 0.2)) / 2]} scale={[length, 0.1, 0.06]}><boxGeometry /></mesh>)}
      {Array.from({ length: Math.floor(length / 1.6) + 1 }, (_, i) => -length / 2 + i * 1.6).map((x) => [-1, 1].map((s) => <mesh key={`${x}${s}`} material={mat("#455a64", 0.6, 0.5)} position={[x, 0.22, (s * width) / 2]} scale={[0.12, 0.45, 0.12]} castShadow><boxGeometry /></mesh>))}
    </group>
  );
};

/** A gear: toothed disc rotating by `angle`. */
export const Gear: React.FC<GP & { angle: number; r?: number; teeth?: number; color?: string }> = ({ angle, r = 1, teeth = 12, color = "#ffb300", ...g }) => (
  <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
    <group rotation={[0, 0, angle]}>
      <mesh material={mat(color, 0.35, 0.7)} rotation={[Math.PI / 2, 0, 0]} scale={[r, 0.25, r]} castShadow><cylinderGeometry args={[1, 1, 1, 32]} /></mesh>
      {Array.from({ length: teeth }, (_, i) => { const a = (i / teeth) * Math.PI * 2; return <mesh key={i} material={mat(color, 0.35, 0.7)} position={[Math.cos(a) * r * 1.08, Math.sin(a) * r * 1.08, 0]} rotation={[0, 0, a]} scale={[r * 0.24, r * 0.2, 0.25]} castShadow><boxGeometry /></mesh>; })}
      <mesh material={mat("#424242", 0.4, 0.8)} scale={[r * 0.3, r * 0.3, 0.3]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[1, 1, 1, 16]} /></mesh>
    </group>
  </group>
);

/** Tube along a smooth path; optional golden flow inside a glass pipe. */
export const Pipe: React.FC<{ points: V3[]; radius?: number; color?: string; glass?: boolean; flow?: number; t?: number }> = ({ points, radius = 0.25, color = "#90a4ae", glass, flow = 1, t = 0 }) => {
  const curve = useMemo(() => new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p))), [JSON.stringify(points)]);
  const geo = useMemo(() => new THREE.TubeGeometry(curve, Math.max(24, points.length * 16), radius, 16, false), [curve, radius]);
  const inner = useMemo(() => new THREE.TubeGeometry(curve, Math.max(24, points.length * 16), radius * 0.7, 12, false), [curve, radius]);
  const stripe = useMemo(() => {
    const c = document.createElement("canvas"); c.width = 64; c.height = 8;
    const g = c.getContext("2d")!; g.fillStyle = PEE; g.fillRect(0, 0, 64, 8); g.fillStyle = "#fff3b0"; g.fillRect(0, 0, 18, 8);
    const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(curve.getLength() / 1.2, 1); tx.colorSpace = THREE.SRGBColorSpace; return tx;
  }, [curve]);
  stripe.offset.x = -t * 1.6;
  return glass ? (
    <group>
      {flow > 0 ? <mesh geometry={inner}><meshStandardMaterial map={stripe} emissive="#ffb300" emissiveIntensity={0.25} roughness={0.2} transparent opacity={0.95 * flow} /></mesh> : null}
      <mesh geometry={geo} material={glassMat()} renderOrder={2} />
    </group>
  ) : (
    <mesh geometry={geo} material={mat(color, 0.35, 0.75)} castShadow receiveShadow />
  );
};

// ---- buildings & nature -------------------------------------------------------------------
export const House: React.FC<GP & { wall?: string; roof?: string; sign?: string; lit?: number }> = ({ wall = "#ffe0b2", roof = "#c62828", sign, lit = 0.2, ...g }) => (
  <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
    <mesh material={mat(wall, 0.85)} position={[0, 2, 0]} scale={[6, 4, 5]} castShadow receiveShadow><boxGeometry /></mesh>
    <mesh material={mat(roof, 0.6)} position={[0, 4.9, 0]} rotation={[0, Math.PI / 4, 0]} scale={[4.9, 1.8, 4.3]} castShadow><coneGeometry args={[1, 1, 4]} /></mesh>
    <mesh material={mat("#6d4c41", 0.6)} position={[0, 1.1, 2.51]} scale={[1.1, 2.2, 0.05]}><boxGeometry /></mesh>
    {[-1.9, 1.9].map((x) => (
      <group key={x} position={[x, 2.3, 2.51]}>
        <mesh material={mat("#ffffff", 0.6)} scale={[1.4, 1.3, 0.06]}><boxGeometry /></mesh>
        <mesh material={mat("#bfe6ff", 0.1, 0, { emissive: "#ffe9b0", emissiveIntensity: lit })} position={[0, 0, 0.04]} scale={[1.2, 1.1, 0.02]}><boxGeometry /></mesh>
      </group>
    ))}
    <mesh material={mat("#8d6e63", 0.8)} position={[1.8, 5.3, -0.8]} scale={[0.6, 1.6, 0.6]} castShadow><boxGeometry /></mesh>
    {sign ? <Sign lines={[sign]} w={2.2} h={0.6} bg="#3e2723" fg="#ffe082" position={[0, 3.45, 2.55]} /> : null}
  </group>
);

export const PalmTree: React.FC<GP & { t?: number; seed?: number }> = ({ t = 0, seed = 1, ...g }) => {
  const segs = 9;
  const sway = Math.sin(t * 0.9 + seed) * 0.03;
  return (
    <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
      {Array.from({ length: segs }, (_, i) => (
        <mesh key={i} material={mat(i % 2 ? "#8d6e63" : "#a1887f", 0.9)} position={[Math.pow(i / segs, 2) * 0.9, i * 0.55 + 0.27, 0]} rotation={[0, 0, -0.08 - i * 0.025]} scale={[0.22 - i * 0.008, 0.3, 0.22 - i * 0.008]} castShadow><cylinderGeometry args={[1, 1.15, 1.9, 10]} /></mesh>
      ))}
      <group position={[0.9, segs * 0.55, 0]} rotation={[sway, 0, sway]}>
        {Array.from({ length: 8 }, (_, i) => {
          const a = (i / 8) * Math.PI * 2 + seed;
          return (
            <group key={i} rotation={[0, a, 0]}>
              <mesh material={mat(i % 2 ? "#43a047" : "#2e7d32", 0.7)} position={[1.2, -0.35, 0]} rotation={[0, 0, -0.45]} scale={[1.5, 0.06, 0.38]} castShadow><sphereGeometry args={[1, 14, 6]} /></mesh>
            </group>
          );
        })}
        {[0, 1, 2].map((i) => <mesh key={`c${i}`} material={mat("#6d4c41", 0.7)} position={[Math.cos(i * 2.1) * 0.18, -0.22, Math.sin(i * 2.1) * 0.18]} scale={0.16}><sphereGeometry args={[1, 10, 8]} /></mesh>)}
      </group>
    </group>
  );
};

export const Tree: React.FC<GP & { color?: string }> = ({ color = "#43a047", ...g }) => (
  <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
    <mesh material={mat("#6d4c41", 0.9)} position={[0, 0.8, 0]} scale={[0.18, 1.6, 0.18]} castShadow><cylinderGeometry args={[1, 1.2, 1, 8]} /></mesh>
    <mesh material={mat(color, 0.85)} position={[0, 2.2, 0]} scale={[1.1, 1.25, 1.1]} castShadow><icosahedronGeometry args={[1, 2]} /></mesh>
    <mesh material={mat(color, 0.85)} position={[0.5, 1.9, 0.3]} scale={0.7} castShadow><icosahedronGeometry args={[1, 1]} /></mesh>
  </group>
);

/** Background city blocks with lit windows, for depth and parallax. */
export const CityBlocks: React.FC<{ seed?: number; count?: number; radius?: number; z?: number; spread?: number; palette?: string[] }> = ({ seed = 5, count = 16, z = -40, spread = 60, palette = ["#90a4ae", "#b0bec5", "#a1887f", "#9fa8da", "#ffcc80"] }) => {
  const b = useMemo(() => { const r = mulberry32(seed); return Array.from({ length: count }, (_, i) => ({ x: -spread / 2 + (i + r() * 0.6) * (spread / count), z: z - r() * 15, w: 3 + r() * 4, h: 5 + r() * 18, d: 3 + r() * 4, c: palette[i % palette.length] })); }, [seed, count, z, spread]);
  const win = useMemo(() => textTexture([""], { w: 64, h: 64 }), []);
  void win;
  return (
    <group>
      {b.map((q, i) => (
        <mesh key={i} material={mat(q.c, 0.85)} position={[q.x, q.h / 2, q.z]} scale={[q.w, q.h, q.d]} castShadow receiveShadow><boxGeometry /></mesh>
      ))}
    </group>
  );
};

// ---- particles ------------------------------------------------------------------------------
const CONFETTI = ["#ff5252", "#ffd740", "#69f0ae", "#40c4ff", "#e040fb", "#ffab40"];
/** Confetti burst from `origin` at time t0 (deterministic ballistic flight with flutter). */
export const Confetti: React.FC<{ t: number; t0: number; origin: V3; count?: number; power?: number; seed?: number }> = ({ t, t0, origin, count = 220, power = 9, seed = 2 }) => {
  const parts = useMemo(() => { const r = mulberry32(seed); return Array.from({ length: count }, () => ({ v: [(r() - 0.5) * power, power * (0.6 + r() * 0.7), (r() - 0.5) * power * 0.8], s: r() * 10, c: CONFETTI[Math.floor(r() * 6)] })); }, [count, power, seed]);
  const geo = useMemo(() => new THREE.PlaneGeometry(0.16, 0.1), []);
  const dt = t - t0;
  if (dt < 0 || dt > 6) return null;
  return (
    <Instanced geometry={geo} material={mat("#ffffff", 0.5, 0, { side: THREE.DoubleSide })} count={count} shadow={false} deps={[Math.round(dt * 60)]}
      colors={(i) => parts[i].c}
      at={(i, m) => {
        const p = parts[i], drag = 1 - Math.exp(-dt * 1.4);
        const x = origin[0] + (p.v[0] / 1.4) * drag + Math.sin(dt * 5 + p.s) * 0.2 * dt;
        const y = origin[1] + (p.v[1] / 1.4) * drag - 2.2 * dt * dt * 0.5 - dt * 0.6;
        const z = origin[2] + (p.v[2] / 1.4) * drag;
        compose(m, [x, Math.max(0.02, y), z], [dt * 7 + p.s, dt * 5 + p.s, p.s], 1);
      }} />
  );
};

/** Soft puffs (steam / dust / smoke) rising from a point. */
export const Puffs: React.FC<{ t: number; origin: V3; count?: number; rate?: number; color?: string; spread?: number; rise?: number; size?: number; t0?: number; life?: number; opacity?: number }> = ({ t, origin, count = 8, rate = 1, color = "#ffffff", spread = 0.6, rise = 2.2, size = 0.7, t0 = -999, life = 2.4, opacity = 0.55 }) => {
  const r = useMemo(() => { const q = mulberry32(Math.round(origin[0] * 100 + origin[2] * 7)); return Array.from({ length: count }, () => [q(), q(), q()]); }, [count, origin]);
  const tex = useMemo(() => blob(), []);
  return (
    <group>
      {r.map(([a, b, c], i) => {
        const age = t0 > -999 ? t - t0 - a * 0.25 : ((t * rate + i / count) % 1) * life;
        if (age < 0 || age > life) return null;
        const k = age / life;
        return (
          <sprite key={i} position={[origin[0] + (b - 0.5) * spread * (1 + k * 2), origin[1] + k * rise, origin[2] + (c - 0.5) * spread * (1 + k * 2)]} scale={size * (0.6 + k * 1.8)}>
            <spriteMaterial map={tex} color={color} transparent opacity={opacity * Math.sin(Math.PI * Math.min(1, k * 1.3))} depthWrite={false} />
          </sprite>
        );
      })}
    </group>
  );
};
let _blobT: THREE.Texture | null = null;
export function blob() {
  if (_blobT) return _blobT;
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const g = c.getContext("2d")!, gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.5, "rgba(255,255,255,0.55)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  _blobT = new THREE.CanvasTexture(c);
  return _blobT;
}

/** Firework bursts: glowing sparks with gravity and fade. */
export const Fireworks: React.FC<{ t: number; bursts: { t0: number; p: V3; color: string }[] }> = ({ t, bursts }) => {
  const dirs = useMemo(() => { const r = mulberry32(77); return Array.from({ length: 70 }, () => { const u = r() * 2 - 1, a = r() * Math.PI * 2, s = Math.sqrt(1 - u * u); return [s * Math.cos(a), u, s * Math.sin(a), 0.8 + r() * 0.4]; }); }, []);
  const tex = useMemo(() => blob(), []);
  return (
    <group>
      {bursts.map((b, bi) => {
        const dt = t - b.t0;
        if (dt < -0.6 || dt > 2.6) return null;
        if (dt < 0) { // rising rocket
          const k = 1 + dt / 0.6;
          return <sprite key={bi} position={[b.p[0], b.p[1] - 8 * (1 - k), b.p[2]]} scale={0.5}><spriteMaterial map={tex} color="#fff3c4" transparent opacity={0.9} depthWrite={false} blending={THREE.AdditiveBlending} /></sprite>;
        }
        const fade = Math.max(0, 1 - dt / 2.6);
        return dirs.map(([x, y, z, s], i) => {
          const d = (1 - Math.exp(-dt * 3)) * 4.2 * s;
          return <sprite key={`${bi}-${i}`} position={[b.p[0] + x * d, b.p[1] + y * d - dt * dt * 0.9, b.p[2] + z * d]} scale={0.38 * (0.5 + fade)}><spriteMaterial map={tex} color={b.color} transparent opacity={fade} depthWrite={false} blending={THREE.AdditiveBlending} /></sprite>;
        });
      })}
    </group>
  );
};

/** Inflatable rubber duck ring. */
export const Duck: React.FC<GP> = (g) => (
  <group position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
    <mesh material={mat("#ffd600", 0.25, 0, { clearcoat: 1 })} rotation={[Math.PI / 2, 0, 0]} castShadow><torusGeometry args={[0.5, 0.22, 14, 28]} /></mesh>
    <mesh material={mat("#ffd600", 0.25, 0, { clearcoat: 1 })} position={[0, 0.42, 0.55]} scale={0.26} castShadow><sphereGeometry args={[1, 18, 14]} /></mesh>
    <mesh material={mat("#ff6d00", 0.3)} position={[0, 0.4, 0.82]} scale={[0.12, 0.05, 0.12]}><sphereGeometry args={[1, 12, 8]} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} material={mat("#111", 0.1)} position={[s * 0.1, 0.5, 0.77]} scale={0.035}><sphereGeometry args={[1, 8, 6]} /></mesh>)}
  </group>
);

/** Procedural mountain range (fbm-displaced plane) for the finale. */
export const Mountains: React.FC<{ size?: number; height?: number; seed?: number; position?: V3; color?: string }> = ({ size = 400, height = 60, seed = 1, position = [0, 0, 0], color = "#7d8fa8" }) => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(size, size, 140, 140);
    g.rotateX(-Math.PI / 2);
    const p = g.attributes.position;
    const cols = new Float32Array(p.count * 3);
    const lo = new THREE.Color("#5f8a4f"), mid = new THREE.Color(color), hi = new THREE.Color("#f4f7fb");
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i);
      const dist = Math.min(1, Math.max(0, (Math.hypot(x, z) - 30) / 80));
      const n = fbm3(x / 60 + seed, z / 60, seed, 6);
      const ridge = 1 - Math.abs(fbm3(x / 90, z / 90 + seed, 3, 4) * 2 - 1);
      const y = (Math.pow(n, 1.6) * 1.6 + ridge * 0.6) * height * dist;
      p.setY(i, y);
      const k = y / height, c = k < 0.25 ? lo.clone().lerp(mid, k / 0.25) : k < 0.75 ? mid.clone() : mid.clone().lerp(hi, Math.min(1, (k - 0.75) / 0.25));
      cols.set([c.r, c.g, c.b], i * 3);
    }
    g.setAttribute("color", new THREE.BufferAttribute(cols, 3));
    g.computeVertexNormals();
    return g;
  }, [size, height, seed, color]);
  return <mesh geometry={geo} position={position} receiveShadow castShadow material={mat("#ffffff", 0.95, 0, { vertexColors: true })} />;
};

/** A sign whose text changes every frame (counters, displays): one canvas, redrawn in place. */
export const LiveSign: React.FC<GP & { text: string[]; w: number; h: number; bg?: string; fg?: string; font?: string; px?: number; emissive?: number; border?: string }> = ({ text, w, h, bg = "#101820", fg = "#7CFC9A", font, px = 512, emissive = 0.9, border, ...g }) => {
  const { canvas, tex } = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = px; c.height = Math.round((px * h) / w);
    const tx = new THREE.CanvasTexture(c);
    tx.colorSpace = THREE.SRGBColorSpace;
    return { canvas: c, tex: tx };
  }, [px, w, h]);
  const key = text.join("\n");
  useLayoutEffect(() => {
    const ctx = canvas.getContext("2d")!, W = canvas.width, H = canvas.height;
    ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(0, 0, W, H, 16); ctx.fill();
    if (border) { ctx.lineWidth = 10; ctx.strokeStyle = border; ctx.beginPath(); ctx.roundRect(5, 5, W - 10, H - 10, 14); ctx.stroke(); }
    const size = Math.floor(H / (text.length + 0.5));
    ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = fg;
    text.forEach((ln, i) => {
      let s = size;
      ctx.font = `700 ${s}px ${font ?? DISPLAY}`;
      while (ctx.measureText(ln).width > W * 0.9 && s > 8) { s -= 2; ctx.font = `700 ${s}px ${font ?? DISPLAY}`; }
      ctx.fillText(ln, W / 2, H / 2 + (i - (text.length - 1) / 2) * size * 1.05 + size * 0.05);
    });
    tex.needsUpdate = true;
  }, [key, canvas, tex, bg, fg, font, border]);
  return (
    <mesh position={g.position} rotation={g.rotation} scale={sc(g.scale)}>
      <planeGeometry args={[w, h]} />
      <meshStandardMaterial map={tex} emissive="#ffffff" emissiveMap={tex} emissiveIntensity={emissive} roughness={0.4} />
    </mesh>
  );
};

/** Rotating warning beacon with a pulsing red point light. */
export const Beacon: React.FC<GP & { t: number; on: number }> = ({ t, on, ...g }) => (
  <group position={g.position} scale={sc(g.scale)}>
    <mesh material={mat("#333", 0.5, 0.5)} position={[0, -0.15, 0]} scale={[0.3, 0.1, 0.3]}><cylinderGeometry args={[1, 1, 1, 16]} /></mesh>
    <mesh position={[0, 0.12, 0]} scale={0.26}>
      <sphereGeometry args={[1, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />
      <meshStandardMaterial color="#ff1744" emissive="#ff1744" emissiveIntensity={on * (1.5 + Math.sin(t * 14) * 1.2)} transparent opacity={0.9} />
    </mesh>
    {on > 0 ? <pointLight color="#ff2a2a" intensity={on * (14 + Math.sin(t * 14) * 12)} distance={14} decay={1.6} position={[Math.cos(t * 9) * 0.5, 0.2, Math.sin(t * 9) * 0.5]} /> : null}
  </group>
);
