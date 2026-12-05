// Procedural 3D cartoon characters: one rig, many looks. Big glossy eyes with lids and
// pupils, expressive brows, a mouth that lip-syncs to the voice envelope, two-segment arms,
// walk cycle, squash-and-stretch. Presets: Bob (baby -> old), Prof. Poopstein, the factory
// manager and workers, the neighbour, the car salesman, the lifeguard, customers.
import React, { useMemo } from "react";
import * as THREE from "three";

export type MouthShape = "smile" | "grin" | "flat" | "frown" | "o" | "smirk";
export type Face = {
  lids?: number; // resting upper-lid closure 0..1 (0.5 = unimpressed)
  blink?: number; // extra closure 0..1
  pupil?: number; // pupil scale (0.5 = horrified pinpricks)
  look?: [number, number]; // gaze -1..1
  brows?: number; // -1 low/angry .. 1 raised
  browTilt?: number; // + worried (inner ends up), - angry
  mouth?: MouthShape;
  open?: number; // jaw open 0..1
  tear?: number; // 0..1 a tear running down
  blush?: number;
};
export type Pose = {
  walk?: number; // walk phase (cycles)
  stride?: number; // walk amplitude 0..1
  armL?: [number, number, number?]; // shoulder swing (x), raise sideways (z), elbow bend
  armR?: [number, number, number?];
  legL?: number;
  legR?: number;
  lean?: number;
  twist?: number;
  head?: [number, number, number?]; // yaw, pitch, roll
  squash?: number; // 1 = rest, <1 squashed, >1 stretched
  hop?: number;
};
export type Look = {
  skin: string; shirt: string; pants: string; shoes: string;
  hair: "tuft" | "messy" | "bald" | "bun" | "slick" | "short" | "curl" | "none";
  hairColor: string;
  height?: number; // body scale
  head?: number; // head scale (babies have big heads)
  belly?: number;
  glasses?: "round" | "goggles" | "sun" | null;
  coat?: string | null; // lab coat colour
  hardhat?: string | null;
  tie?: string | null;
  mustache?: string | null;
  whistle?: boolean;
  zinc?: boolean; // sunscreen nose
  diaper?: boolean;
  clipboard?: boolean;
};

// ---- shared geometry ---------------------------------------------------------------------
const G = {
  sphere: new THREE.SphereGeometry(1, 28, 20),
  sphereLo: new THREE.SphereGeometry(1, 14, 10),
  capsule: new THREE.CapsuleGeometry(1, 1, 6, 14),
  box: new THREE.BoxGeometry(1, 1, 1),
  cyl: new THREE.CylinderGeometry(1, 1, 1, 24),
  coat: new THREE.CylinderGeometry(0.37, 0.5, 1, 24, 1, true),
  torusSmile: new THREE.TorusGeometry(1, 0.2, 8, 20, Math.PI),
  ring: new THREE.TorusGeometry(1, 0.13, 8, 28),
  lid: new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2),
  baldBand: new THREE.SphereGeometry(1, 24, 10, Math.PI - 0.5, Math.PI + 1.0, Math.PI * 0.3, Math.PI * 0.3),
  hairCap: new THREE.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.43),
  hatBrim: new THREE.CylinderGeometry(1, 1, 0.08, 28),
};
const lidGeoms = new Map<number, THREE.SphereGeometry>();
const lidGeom = (c: number) => {
  const k = Math.round(c * 24);
  if (!lidGeoms.has(k)) lidGeoms.set(k, new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.max(0.01, (k / 24) * Math.PI)));
  return lidGeoms.get(k)!;
};

const mats = new Map<string, THREE.Material>();
export function mat(color: string, rough = 0.6, metal = 0, extra: Partial<THREE.MeshPhysicalMaterialParameters> = {}) {
  const key = `${color}|${rough}|${metal}|${JSON.stringify(extra)}`;
  if (!mats.has(key)) mats.set(key, new THREE.MeshPhysicalMaterial({ color, roughness: rough, metalness: metal, ...extra }));
  return mats.get(key)!;
}
const EYE = () => mat("#eeeeee", 0.18, 0, { clearcoat: 1, clearcoatRoughness: 0.08 });
const PUPIL = () => mat("#14100e", 0.08, 0, { clearcoat: 1 });
const MOUTH = () => mat("#3a0d12", 0.7);

type MP = { g: THREE.BufferGeometry; m: THREE.Material; p?: [number, number, number]; s?: [number, number, number] | number; r?: [number, number, number]; shadow?: boolean };
const P: React.FC<MP> = ({ g, m, p, s, r, shadow = true }) => (
  <mesh geometry={g} material={m} position={p} scale={typeof s === "number" ? [s, s, s] : s} rotation={r} castShadow={shadow} receiveShadow={false} />
);
const Cap: React.FC<{ r: number; len: number; m: THREE.Material; p?: [number, number, number] }> = ({ r, len, m, p }) => (
  <P g={G.capsule} m={m} p={p} s={[r, len / 2, r]} />
);

const blinkAt = (t: number, seed: number) => {
  const ph = (t * 0.29 + seed * 0.37) % 1;
  return ph < 0.04 ? Math.sin((ph / 0.04) * Math.PI) : 0;
};

// ---- head -------------------------------------------------------------------------------
const Head: React.FC<{ look: Look; face: Face; t: number; seed: number }> = ({ look, face, t, seed }) => {
  const skin = mat(look.skin, 0.55);
  const lids = THREE.MathUtils.clamp((face.lids ?? 0.18) + (face.blink ?? blinkAt(t, seed)) * (1 - (face.lids ?? 0.18)), 0.05, 1);
  const pupil = face.pupil ?? 1;
  const [lx, ly] = face.look ?? [0, 0];
  const brows = face.brows ?? 0, tilt = face.browTilt ?? 0;
  const open = THREE.MathUtils.clamp(face.open ?? 0, 0, 1);
  const shape = face.mouth ?? "smile";
  const hairM = mat(look.hairColor, 0.7);
  const eyes = [-1, 1].map((side) => {
    const ex = side * 0.155;
    return (
      <group key={side} position={[ex, 0.07, 0.33]}>
        <P g={G.sphere} m={EYE()} s={[0.15, 0.17, 0.13]} />
        <P g={G.sphere} m={PUPIL()} p={[lx * 0.06, ly * 0.06 - 0.005, 0.11]} s={[0.065 * pupil, 0.075 * pupil, 0.04]} shadow={false} />
        <P g={G.sphere} m={mat("#ffffff", 0.2, 0, { emissive: "#ffffff", emissiveIntensity: 0.6 })} p={[lx * 0.06 + 0.025, ly * 0.06 + 0.035, 0.135]} s={0.018} shadow={false} />
        <P g={lidGeom(lids)} m={skin} s={[0.162, 0.182, 0.145]} r={[0.25, 0, 0]} shadow={false} />
        <P g={G.capsule} m={hairM} p={[0, 0.2 + brows * 0.06, 0.06]} s={[0.026, 0.065, 0.03]} r={[0, 0, Math.PI / 2 + side * (tilt * 0.45) + side * 0.06]} shadow={false} />
      </group>
    );
  });
  let mouth: React.ReactNode;
  if (open > 0.06 || shape === "o" || shape === "grin") {
    const w = shape === "o" ? 0.07 + open * 0.03 : shape === "grin" ? 0.15 : 0.1 + open * 0.02;
    const h = shape === "o" ? 0.08 + open * 0.06 : shape === "grin" ? 0.06 + open * 0.08 : 0.02 + open * 0.11;
    mouth = (
      <group position={[0, -0.17, 0.355]}>
        <P g={G.sphere} m={MOUTH()} s={[w, h, 0.06]} shadow={false} />
        {shape === "grin" ? <P g={G.box} m={mat("#ffffff", 0.3)} p={[0, h * 0.55, 0.03]} s={[w * 1.5, h * 0.35, 0.04]} shadow={false} /> : null}
        <P g={G.sphere} m={mat("#e0606e", 0.6)} p={[0, -h * 0.5, 0.02]} s={[w * 0.6, h * 0.35, 0.04]} shadow={false} />
      </group>
    );
  } else if (shape === "flat") {
    mouth = <P g={G.capsule} m={MOUTH()} p={[0, -0.17, 0.375]} s={[0.018, 0.06, 0.02]} r={[0, 0, Math.PI / 2]} shadow={false} />;
  } else {
    const flip = shape === "frown";
    mouth = (
      <P g={G.torusSmile} m={MOUTH()} p={[shape === "smirk" ? 0.03 : 0, flip ? -0.21 : -0.13, 0.37]} s={[shape === "smirk" ? 0.08 : 0.1, flip ? 0.06 : 0.07, 0.1]} r={[0, 0, flip ? 0 : Math.PI + (shape === "smirk" ? 0.25 : 0)]} shadow={false} />
    );
  }
  const hair: React.ReactNode[] = [];
  const hs = look.hair;
  if (hs === "tuft" || hs === "short" || hs === "bun" || hs === "slick" || hs === "curl") {
    hair.push(<P key="cap" g={G.hairCap} m={hs === "slick" ? mat(look.hairColor, 0.25, 0, { clearcoat: 1 }) : hairM} s={[0.445, 0.45, 0.445]} r={[-0.35, 0, 0]} />);
  }
  if (hs === "tuft") {
    [[0, 0.38, 0.3, 0.12], [0.1, 0.41, 0.24, 0.1], [-0.09, 0.4, 0.25, 0.1], [0.03, 0.45, 0.18, 0.1], [0.02, 0.36, 0.36, 0.08]].forEach(([x, y, z, r], i) => hair.push(<P key={i} g={G.sphereLo} m={hairM} p={[x, y, z]} s={r} />));
  }
  if (hs === "curl") hair.push(<P key="c" g={G.ring} m={hairM} p={[0, 0.47, 0.1]} s={0.06} r={[0, Math.PI / 2, 0]} />);
  if (hs === "bun") hair.push(<P key="b" g={G.sphereLo} m={hairM} p={[0, 0.42, -0.22]} s={0.17} />);
  if (hs === "messy" || hs === "bald") {
    hair.push(<P key="band" g={G.baldBand} m={hairM} s={hs === "messy" ? 0.47 : 0.44} />);
    if (hs === "messy") {
      const r = (i: number) => Math.abs(Math.sin(i * 12.9898 + 4.1) * 43758.5453) % 1;
      for (let i = 0; i < 16; i++) {
        const a = -2.4 + (i / 15) * 4.8, y = 0.05 + r(i) * 0.3;
        hair.push(<P key={`m${i}`} g={G.sphereLo} m={hairM} p={[Math.sin(a) * 0.46, y, Math.cos(a) * 0.4 - 0.1]} s={0.1 + r(i + 7) * 0.09} />);
      }
    }
  }
  return (
    <group>
      <P g={G.sphere} m={skin} s={[0.43, 0.44, 0.42]} />
      <P g={G.sphere} m={mat(look.skin, 0.5)} p={[0, -0.02, 0.42]} s={[0.065, 0.075, 0.07]} />
      {look.zinc ? <P g={G.sphere} m={mat("#f4f7ff", 0.4)} p={[0, -0.01, 0.455]} s={[0.05, 0.045, 0.04]} shadow={false} /> : null}
      {[-1, 1].map((sd) => <P key={sd} g={G.sphereLo} m={skin} p={[sd * 0.42, 0, 0]} s={[0.06, 0.1, 0.07]} />)}
      {face.blush ? [-1, 1].map((sd) => <P key={`b${sd}`} g={G.sphereLo} m={mat("#ff7a8a", 0.8, 0, { transparent: true, opacity: 0.5 * face.blush! })} p={[sd * 0.25, -0.08, 0.33]} s={[0.07, 0.04, 0.03]} shadow={false} />) : null}
      {eyes}
      {mouth}
      {look.mustache ? <P g={G.capsule} m={mat(look.mustache, 0.8)} p={[0, -0.1, 0.4]} s={[0.04, 0.12, 0.04]} r={[0, 0, Math.PI / 2]} /> : null}
      {hair}
      {look.glasses === "round" || look.glasses === "goggles" ? (
        <group position={[0, 0.07, 0.43]}>
          {[-1, 1].map((sd) => (
            <group key={sd} position={[sd * 0.155, 0, 0]}>
              <P g={G.ring} m={look.glasses === "goggles" ? mat("#ff8f00", 0.4) : mat("#1b1b1b", 0.3, 0.6)} s={look.glasses === "goggles" ? [0.15, 0.15, 0.45] : [0.14, 0.14, 0.14]} />
              <P g={G.cyl} m={mat("#c8f0ff", 0.05, 0, { transparent: true, opacity: look.glasses === "goggles" ? 0.35 : 0.12 })} s={[0.13, 0.01, 0.13]} r={[Math.PI / 2, 0, 0]} shadow={false} />
            </group>
          ))}
          <P g={G.box} m={mat("#1b1b1b", 0.3, 0.6)} s={[0.06, 0.02, 0.02]} />
          {look.glasses === "goggles" ? <P g={G.ring} m={mat("#333", 0.6)} p={[0, 0, -0.43]} s={[0.45, 0.42, 0.2]} r={[Math.PI / 2, 0, 0]} /> : null}
        </group>
      ) : null}
      {look.glasses === "sun" ? (
        <group position={[0, 0.08, 0.43]}>
          {[-1, 1].map((sd) => <P key={sd} g={G.sphere} m={mat("#101418", 0.05, 0.2, { clearcoat: 1 })} p={[sd * 0.15, 0, 0]} s={[0.15, 0.11, 0.03]} />)}
          <P g={G.box} m={mat("#101418", 0.2)} s={[0.36, 0.03, 0.02]} p={[0, 0.05, 0]} />
        </group>
      ) : null}
      {look.hardhat ? (
        <group position={[0, 0.2, 0]}>
          <P g={G.hairCap} m={mat(look.hardhat, 0.35, 0, { clearcoat: 0.8 })} s={[0.48, 0.55, 0.48]} />
          <P g={G.hatBrim} m={mat(look.hardhat, 0.35)} p={[0, 0.02, 0.05]} s={[0.56, 1, 0.6]} />
        </group>
      ) : null}
      {face.tear ? <P g={G.sphereLo} m={mat("#7fd7ff", 0.05, 0, { transparent: true, opacity: 0.85, emissive: "#3aa8ff", emissiveIntensity: 0.4 })} p={[0.17, -0.05 - face.tear * 0.25, 0.37]} s={[0.03, 0.045, 0.03]} shadow={false} /> : null}
    </group>
  );
};

// ---- body -------------------------------------------------------------------------------
export const Toon: React.FC<{
  look: Look; face?: Face; pose?: Pose; t: number; seed?: number;
  position?: [number, number, number]; rotation?: number; scale?: number;
  holdL?: React.ReactNode; holdR?: React.ReactNode;
}> = ({ look, face = {}, pose = {}, t, seed = 1, position = [0, 0, 0], rotation = 0, scale = 1, holdL, holdR }) => {
  const h = look.height ?? 1;
  const hs = look.head ?? 1;
  const ph = (pose.walk ?? 0) * Math.PI * 2, st = pose.stride ?? 0;
  const swing = Math.sin(ph) * 0.6 * st;
  const bob = Math.abs(Math.sin(ph)) * 0.06 * st;
  const sq = pose.squash ?? 1;
  const shirt = mat(look.shirt, 0.8), pants = mat(look.pants, 0.85), shoes = mat(look.shoes, 0.5, 0, { clearcoat: 0.4 });
  const skin = mat(look.skin, 0.55);
  const sleeve = look.coat ? mat(look.coat, 0.75) : shirt;
  const belly = look.belly ?? 0;
  const arm = (side: number, a: [number, number, number?] | undefined, held: React.ReactNode) => {
    const [sx, sz, el] = a ?? [0, 0, 0];
    return (
      <group position={[side * 0.37, 1.36, 0]} rotation={[sx + side * swing * 0.8, 0, side * (0.12 + sz)]}>
        <Cap r={0.085} len={0.3} m={sleeve} p={[0, -0.17, 0]} />
        <group position={[0, -0.34, 0]} rotation={[-(el ?? 0.15), 0, 0]}>
          <Cap r={0.075} len={0.26} m={sleeve} p={[0, -0.14, 0]} />
          <P g={G.sphere} m={skin} p={[0, -0.33, 0]} s={0.1} />
          <group position={[0, -0.36, 0.02]}>{held}</group>
        </group>
      </group>
    );
  };
  const leg = (side: number, rx: number) => (
    <group position={[side * 0.15, 0.78, 0]} rotation={[rx, 0, 0]}>
      <Cap r={0.115} len={0.5} m={pants} p={[0, -0.34, 0]} />
      <P g={G.sphere} m={shoes} p={[0, -0.7, 0.07]} s={[0.13, 0.09, 0.2]} />
    </group>
  );
  return (
    <group position={position} rotation={[0, rotation, 0]} scale={scale * h}>
      <group position={[0, (pose.hop ?? 0) + bob, 0]} scale={[1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq)]}>
        {leg(-1, (pose.legL ?? 0) + swing)}
        {leg(1, (pose.legR ?? 0) - swing)}
        <group position={[0, 0.78, 0]} rotation={[pose.lean ?? 0, (pose.twist ?? 0) + Math.sin(ph) * 0.08 * st, 0]}>
          <group position={[0, -0.78, 0]}>
            {look.diaper ? <P g={G.sphere} m={mat("#ffffff", 0.9)} p={[0, 0.8, 0]} s={[0.3, 0.2, 0.26]} /> : <P g={G.sphere} m={pants} p={[0, 0.82, 0]} s={[0.29, 0.14, 0.24]} />}
            <Cap r={0.31} len={0.42} m={shirt} p={[0, 1.13, 0]} />
            {belly ? <P g={G.sphere} m={shirt} p={[0, 1.02, 0.1]} s={[0.3 + belly * 0.05, 0.28, 0.27 + belly * 0.08]} /> : null}
            {look.coat ? (
              <>
                <mesh geometry={G.coat} position={[0, 1.0, 0]} scale={[1, 0.95, 0.9]} castShadow>
                  <meshPhysicalMaterial attach="material" color={look.coat} roughness={0.75} side={THREE.DoubleSide} />
                </mesh>
                <P g={G.box} m={mat("#d9dee6", 0.8)} p={[0, 1.15, 0.32]} s={[0.03, 0.5, 0.02]} shadow={false} />
              </>
            ) : null}
            {look.tie ? <P g={G.box} m={mat(look.tie, 0.5)} p={[0, 1.18, 0.31]} s={[0.07, 0.34, 0.03]} shadow={false} /> : null}
            {look.whistle ? <P g={G.sphereLo} m={mat("#c0c4c8", 0.2, 1)} p={[0.05, 1.12, 0.33]} s={0.05} /> : null}
            {arm(-1, pose.armL, holdL)}
            {arm(1, pose.armR, holdR)}
            <group position={[0, 1.55, 0]}>
              <Cap r={0.09} len={0.1} m={skin} p={[0, 0.03, 0]} />
              <group position={[0, 0.42 * hs, 0]} rotation={[pose.head?.[1] ?? 0, pose.head?.[0] ?? 0, pose.head?.[2] ?? 0]} scale={hs}>
                <Head look={look} face={face} t={t} seed={seed} />
              </group>
            </group>
          </group>
        </group>
      </group>
      {/* soft contact shadow (cheap ambient occlusion under the feet) */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 0]} renderOrder={1}>
        <circleGeometry args={[0.55, 24]} />
        <meshBasicMaterial color="#000" transparent opacity={0.22} depthWrite={false} map={blobTex()} />
      </mesh>
    </group>
  );
};

let _blob: THREE.Texture | null = null;
export function blobTex() {
  if (_blob) return _blob;
  const c = document.createElement("canvas");
  c.width = c.height = 64;
  const g = c.getContext("2d")!;
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, "rgba(255,255,255,1)");
  gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr;
  g.fillRect(0, 0, 64, 64);
  _blob = new THREE.CanvasTexture(c);
  return _blob;
}

// ---- cast -------------------------------------------------------------------------------
export type BobAge = "baby" | "kid" | "teen" | "adult" | "old";
export const BOB = (age: BobAge = "adult"): Look => {
  const base: Look = { skin: "#f2c29b", shirt: "#26c6da", pants: "#3949ab", shoes: "#f5f5f5", hair: "tuft", hairColor: "#6d4026", belly: 1 };
  switch (age) {
    case "baby": return { ...base, height: 0.45, head: 1.45, shirt: "#ffe082", pants: "#ffffff", diaper: true, hair: "curl", belly: 1 };
    case "kid": return { ...base, height: 0.62, head: 1.25, shirt: "#ff8a65", pants: "#5c6bc0" };
    case "teen": return { ...base, height: 0.86, head: 1.08, shirt: "#7e57c2", pants: "#37474f" };
    case "old": return { ...base, height: 0.95, hair: "bald", hairColor: "#e0e0e0", shirt: "#8d6e63", pants: "#5d4037", glasses: "round", mustache: "#eeeeee", belly: 1.5 };
    default: return base;
  }
};
export const PROF: Look = { skin: "#f5d0b5", shirt: "#455a64", pants: "#37474f", shoes: "#4e342e", hair: "messy", hairColor: "#f5f5f5", coat: "#fafafa", glasses: "round", mustache: "#f0f0f0", tie: "#d32f2f" };
export const MANAGER: Look = { skin: "#e0ac7e", shirt: "#ff9800", pants: "#455a64", shoes: "#3e2723", hair: "short", hairColor: "#3e2723", hardhat: "#ffffff", tie: "#1565c0", belly: 1 };
export const WORKER = (i: number): Look => ({ skin: ["#f2c29b", "#c68642", "#8d5524", "#e0ac69"][i % 4], shirt: ["#ff7043", "#29b6f6", "#9ccc65", "#ffca28"][i % 4], pants: "#37474f", shoes: "#3e2723", hair: "short", hairColor: "#2d1b10", hardhat: "#ffd600" });
export const NEIGHBOUR: Look = { skin: "#f0c8a8", shirt: "#ec407a", pants: "#6a1b9a", shoes: "#4a148c", hair: "bun", hairColor: "#d84315", glasses: "round" };
export const SALESMAN: Look = { skin: "#d9a066", shirt: "#263238", pants: "#263238", shoes: "#111111", hair: "slick", hairColor: "#1a1a1a", tie: "#c62828", belly: 0.5 };
export const LIFEGUARD: Look = { skin: "#c68642", shirt: "#e53935", pants: "#ffca28", shoes: "#fafafa", hair: "short", hairColor: "#212121", glasses: "sun", whistle: true, zinc: true };
export const CUSTOMER = (i: number): Look => ({ skin: ["#f2c29b", "#8d5524", "#e0ac69", "#c68642", "#ffdbac"][i % 5], shirt: ["#66bb6a", "#ab47bc", "#ffa726", "#42a5f5", "#ef5350"][i % 5], pants: ["#455a64", "#5d4037", "#1a237e"][i % 3], shoes: "#212121", hair: (["short", "bun", "tuft", "slick", "curl"] as const)[i % 5], hairColor: ["#3e2723", "#212121", "#ffb300", "#6d4c41"][i % 4] });

/** Expression presets. */
export const FACES: Record<string, Face> = {
  neutral: {},
  happy: { mouth: "smile", brows: 0.3 },
  proud: { mouth: "smirk", lids: 0.35, brows: 0.5 },
  grin: { mouth: "grin", brows: 0.6 },
  shock: { mouth: "o", open: 0.9, pupil: 0.5, brows: 1, browTilt: 0.5, lids: 0 },
  horror: { mouth: "o", open: 1, pupil: 0.38, brows: 1, browTilt: 0.8, lids: 0 },
  meh: { mouth: "flat", lids: 0.52, brows: -0.2, look: [0.5, 0.1] },
  worried: { mouth: "frown", browTilt: 0.8, brows: 0.3 },
  stern: { mouth: "flat", brows: -0.6, browTilt: -0.5 },
  panic: { mouth: "o", open: 0.7, pupil: 0.6, brows: 1, browTilt: 0.9 },
  sad: { mouth: "frown", browTilt: 1, brows: 0, lids: 0.3 },
  strain: { mouth: "grin", lids: 0.75, brows: -0.8, browTilt: -0.6, blush: 1 },
};
