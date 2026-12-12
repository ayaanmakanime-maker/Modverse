/**
 * SPARC 3D kit (original procedural models, frame-driven, deterministic):
 * Mannequin (students with faces, blinks, gaze, breathing and a natural walk), RobotArm (6-axis + gripper), Car (with lidar), CircuitBoard (traces + pulses),
 * TextTag (canvas label), Tube pulse helpers, Cam (camera rig from keyframes).
 */
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import React, { useEffect, useMemo } from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { ease, Ease } from "../engine/motion/easing";
import { clamp, lerp, tween } from "../engine/motion/interp";
import { C } from "./brand";

export type V3 = [number, number, number];

/* ---------------------------------- stage ---------------------------------- */

const Setup: React.FC<{ exposure: number; env: number; fog?: [string, number, number] }> = ({ exposure, env, fog }) => {
  const { gl, scene } = useThree();
  const rt = useMemo(() => {
    const pmrem = new THREE.PMREMGenerator(gl);
    const t = pmrem.fromScene(new RoomEnvironment(), 0.04);
    pmrem.dispose();
    return t;
  }, [gl]);
  useEffect(() => {
    gl.toneMapping = THREE.NeutralToneMapping;
    gl.toneMappingExposure = exposure;
    gl.outputColorSpace = THREE.SRGBColorSpace;
    scene.environment = rt.texture;
    scene.environmentIntensity = env;
    scene.fog = fog ? new THREE.Fog(fog[0], fog[1], fog[2]) : null;
  }, [gl, scene, rt, exposure, env, fog]);
  return null;
};

export type CamKey = { f: number; pos: V3; at: V3; fov?: number; e?: Ease };

/** Camera from keyframes; positions and targets glide with the cinematic curve. */
export function camAt(frame: number, rawKeys: CamKey[]) {
  // keep keys strictly increasing in time, so tightly timed cuts never reverse the camera
  const keys: CamKey[] = [];
  for (const k of rawKeys) keys.push(keys.length && k.f <= keys[keys.length - 1].f ? { ...k, f: keys[keys.length - 1].f + 1 } : k);
  if (frame <= keys[0].f) return keys[0];
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1], b = keys[i];
    if (frame <= b.f) {
      const t = (b.e ?? ease.cinematic)((frame - a.f) / (b.f - a.f));
      const L = (x: V3, y: V3) => x.map((v, j) => lerp(v, y[j], t)) as V3;
      return { f: frame, pos: L(a.pos, b.pos), at: L(a.at, b.at), fov: lerp(a.fov ?? 40, b.fov ?? 40, t) };
    }
  }
  return keys[keys.length - 1];
}

const CamRig: React.FC<{ pos: V3; at: V3; fov: number; roll?: number }> = ({ pos, at, fov, roll = 0 }) => {
  const { camera } = useThree();
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.set(...pos);
  cam.fov = fov;
  cam.up.set(Math.sin(roll), Math.cos(roll), 0);
  cam.lookAt(...at);
  cam.updateProjectionMatrix();
  return null;
};

export const Stage: React.FC<{
  children: React.ReactNode;
  cam: { pos: V3; at: V3; fov?: number; roll?: number };
  exposure?: number;
  env?: number;
  fog?: [string, number, number];
  bg?: string | null;
  style?: React.CSSProperties;
}> = ({ children, cam, exposure = 1, env = 0.25, fog, bg = C.void, style }) => {
  const { width, height } = useVideoConfig();
  return (
    <ThreeCanvas
      width={width}
      height={height}
      style={{ position: "absolute", inset: 0, ...style }}
      gl={{ antialias: true, alpha: bg === null, preserveDrawingBuffer: true }}
      dpr={1}
      camera={{ position: cam.pos, fov: cam.fov ?? 40, near: 0.05, far: 200 }}
    >
      {bg && <color attach="background" args={[bg]} />}
      <Setup exposure={exposure} env={env} fog={fog} />
      <CamRig pos={cam.pos} at={cam.at} fov={cam.fov ?? 40} roll={cam.roll} />
      {children}
    </ThreeCanvas>
  );
};

/* -------------------------------- materials -------------------------------- */

export const mat = {
  figure: () => new THREE.MeshPhysicalMaterial({ color: "#2B1E5C", roughness: 0.42, metalness: 0.05, clearcoat: 0.6, clearcoatRoughness: 0.35 }),
  white: () => new THREE.MeshPhysicalMaterial({ color: "#E9E6F4", roughness: 0.32, metalness: 0.0, clearcoat: 0.5, clearcoatRoughness: 0.2 }),
  dark: () => new THREE.MeshStandardMaterial({ color: "#1B1530", roughness: 0.5, metalness: 0.4 }),
  metal: () => new THREE.MeshStandardMaterial({ color: "#B9B3D2", roughness: 0.25, metalness: 0.9 }),
  glow: (c: string, k = 2) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), toneMapped: false }),
};

/* ---------------------------------- people ---------------------------------- */

const Limb: React.FC<{ len: number; r: number; m: THREE.Material; rot?: number; rotZ?: number; r2?: number; children?: React.ReactNode }> = ({ len, r, m, rot = 0, rotZ = 0, r2, children }) => (
  <group rotation={[rot, 0, rotZ]}>
    <mesh position={[0, -len / 2, 0]} material={m} castShadow>
      {r2 === undefined ? (
        <capsuleGeometry args={[r, Math.max(0.01, len - 2 * r), 6, 14]} />
      ) : (
        <cylinderGeometry args={[r, r2, len, 14]} />
      )}
    </mesh>
    {r2 !== undefined && <mesh position={[0, -len, 0]} material={m}><sphereGeometry args={[r2, 12, 10]} /></mesh>}
    <group position={[0, -len, 0]}>{children}</group>
  </group>
);

export type Pose = "walk" | "stand" | "point" | "type" | "cheer";

// one continuous torso (a lathe of a shirt's profile), flattened front-to-back in the mesh scale
const TORSO = (() => {
  const prof: [number, number][] = [[0.0, -0.088], [0.144, -0.088], [0.147, -0.03], [0.148, 0.02], [0.142, 0.1], [0.133, 0.18], [0.14, 0.26], [0.155, 0.34],
    [0.164, 0.42], [0.166, 0.48], [0.155, 0.53], [0.12, 0.575], [0.075, 0.6], [0.0, 0.605]];
  const g = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 36);
  g.computeVertexNormals();
  return g;
})();

/** Deterministic 0..1 hash. */
const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// A cast of students: skin tones, hair, clothes chosen per `id` (deterministic, so a person never changes).
const SKIN = ["#8A5A3C", "#A8704C", "#C48A62", "#6F4632", "#B98060", "#DDAA84", "#925F42"];
const HAIR = ["#17100D", "#24170F", "#0F0B0A", "#3A2416", "#1D1412"];
const TOPS = [
  { c: "#3B2C7E", long: true }, // violet hoodie
  { c: "#E6E1F2", long: false }, // off-white tee
  { c: "#26223D", long: true }, // charcoal sweatshirt
  { c: "#6B40C4", long: false }, // purple tee
  { c: "#1E3557", long: true }, // navy jacket
  { c: "#8E7BC8", long: false }, // lilac tee
];
const PANTS = ["#1A1930", "#2A2E46", "#35304E", "#22263A"];

function look(id: number) {
  const h = (k: number) => hash(id * 7.31 + k * 1.93);
  return {
    skin: SKIN[Math.floor(h(1) * SKIN.length)],
    hair: HAIR[Math.floor(h(2) * HAIR.length)],
    longHair: h(3) > 0.55,
    top: TOPS[Math.floor(h(4) * TOPS.length)],
    pants: PANTS[Math.floor(h(5) * PANTS.length)],
    shoes: h(6) > 0.5 ? "#ECEAF3" : "#2A2638",
    smile: 0.35 + h(7) * 0.4,
  };
}

/** Eye with a real upper lid (blinks), iris + pupil that follow the gaze, and a tiny catchlight. */
const Eye: React.FC<{ x: number; gx: number; gy: number; lid: number; skin: THREE.Material; m: Record<string, THREE.Material> }> = ({ x, gx, gy, lid, skin, m }) => (
  <group position={[x, 0.008, 0.087]}>
    <mesh material={m.sclera}><sphereGeometry args={[0.0165, 18, 14]} /></mesh>
    <group position={[gx * 0.0058, gy * 0.0045, 0]}>
      <mesh material={m.iris} position={[0, 0, 0.0108]}><sphereGeometry args={[0.0098, 16, 12]} /></mesh>
      <mesh material={m.pupil} position={[0, 0, 0.0158]}><sphereGeometry args={[0.0052, 12, 10]} /></mesh>
      <mesh material={m.glint} position={[0.0035, 0.0038, 0.0195]}><sphereGeometry args={[0.0019, 8, 6]} /></mesh>
    </group>
    {/* upper lid: a skin hemisphere that rotates down over the eye (0 open -> 1 closed) */}
    <mesh material={skin} rotation={[0.42 + lid * 1.32, 0, 0]}>
      <sphereGeometry args={[0.0182, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2]} />
    </mesh>
  </group>
);

/**
 * Stylised student (gender-neutral cast, appearance fixed by `id`). Faces have eyes that blink and look around,
 * brows, a nose and a soft smile; the body breathes and shifts its weight when idle, and walks with hip sway,
 * counter-rotating torso, bending elbows and a settled head. `phase` drives the gait, `walk` 0..1 blends
 * standing -> walking. Heading in radians (0 = facing +z, toward camera). `glow` adds a violet emissive lift
 * to the clothes (used to "light up" a person in S6).
 */
export const Mannequin: React.FC<{
  pos: V3; heading?: number; phase?: number; walk?: number; pose?: Pose; poseAmt?: number; scale?: number;
  material?: THREE.Material; headTilt?: number; turn?: number; id?: number; glow?: number; smile?: number;
}> = ({ pos, heading = 0, phase = 0, walk = 0, pose = "stand", poseAmt = 1, scale = 1, headTilt = 0, turn = 0, id = 0, glow = 0, smile }) => {
  const t = useCurrentFrame();
  const L = useMemo(() => look(id), [id]);
  const M = useMemo(() => {
    const fab = (c: string) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.82, sheen: 0.6, sheenRoughness: 0.6, sheenColor: new THREE.Color("#B9A6FF"), emissive: new THREE.Color(C.violet), emissiveIntensity: 0 });
    return {
      skin: new THREE.MeshPhysicalMaterial({ color: L.skin, roughness: 0.52, clearcoat: 0.12, clearcoatRoughness: 0.6, sheen: 0.35, sheenColor: new THREE.Color("#FFD9C2") }),
      hair: new THREE.MeshStandardMaterial({ color: L.hair, roughness: 0.62 }),
      top: fab(L.top.c),
      pants: fab(L.pants),
      shoes: new THREE.MeshStandardMaterial({ color: L.shoes, roughness: 0.55 }),
      sclera: new THREE.MeshStandardMaterial({ color: "#EEE9E4", roughness: 0.25 }),
      iris: new THREE.MeshStandardMaterial({ color: "#3A2316", roughness: 0.3 }),
      pupil: new THREE.MeshStandardMaterial({ color: "#070404", roughness: 0.2 }),
      glint: new THREE.MeshBasicMaterial({ color: new THREE.Color("#FFFFFF").multiplyScalar(1.4), toneMapped: false }),
      lip: new THREE.MeshStandardMaterial({ color: new THREE.Color(L.skin).multiplyScalar(0.62), roughness: 0.5 }),
      brow: new THREE.MeshStandardMaterial({ color: L.hair, roughness: 0.8 }),
    };
  }, [L]);
  (M.top as THREE.MeshPhysicalMaterial).emissiveIntensity = glow * 0.32;
  (M.pants as THREE.MeshPhysicalMaterial).emissiveIntensity = glow * 0.12;

  // ---------------------------------------------------------------- idle life (deterministic per person)
  const sd = id * 3.7 + 1.3;
  const still = 1 - walk;
  const breath = Math.sin((t / 30) * Math.PI * 2 / 3.9 + sd);
  const shift = Math.sin((t / 30) * Math.PI * 2 / 7.3 + sd * 1.7);
  const headYawIdle = (0.07 * Math.sin(t / 41 + sd) + 0.035 * Math.sin(t / 67 + 2.1 * sd)) * (0.4 + 0.6 * still);
  const headPitchIdle = 0.03 * Math.sin(t / 53 + 0.7 * sd);
  // blinks every ~3-5 s: close over 2 frames, open over 3
  const period = 96 + Math.floor(hash(id + 0.5) * 60);
  const bl = (t + Math.floor(hash(id + 0.9) * period)) % period;
  const lid = bl < 2 ? bl / 2 : bl < 5 ? 1 - (bl - 2) / 3 : 0;
  // gaze: small saccades to a new point every ~1.5 s (2-frame move), eyes lead the head
  const seg = Math.floor((t + id * 17) / 46);
  const segT = (t + id * 17) % 46;
  const gaze = (k: number) => (hash(seg * 13.1 + id + k) - 0.5) * 1.2;
  const prev = (k: number) => (hash((seg - 1) * 13.1 + id + k) - 0.5) * 1.2;
  const mv = clamp(segT / 2, 0, 1);
  const gx = lerp(prev(1), gaze(1), mv) + headYawIdle * 2.2 + turn * 0.6;
  const gy = lerp(prev(2), gaze(2), mv) * 0.6;

  // ---------------------------------------------------------------- gait
  const s = Math.sin(phase);
  const hipL = s * 0.42 * walk, hipR = -hipL;
  const kneeL = walk * 0.78 * Math.max(0, -Math.sin(phase - 0.9)) + 0.05 + still * 0.03 * (1 + shift);
  const kneeR = walk * 0.78 * Math.max(0, Math.sin(phase - 0.9)) + 0.05 + still * 0.03 * (1 - shift);
  const pelvisYaw = 0.09 * s * walk;
  const torsoYaw = -0.07 * s * walk;
  const sway = 0.02 * s * walk + 0.014 * shift * still;
  const roll = -0.03 * s * walk + 0.02 * shift * still;
  const bob = 0.022 * (0.5 + 0.5 * Math.cos(2 * phase)) * walk - 0.008 * still * Math.abs(shift);

  // arms: relaxed (slightly forward, soft elbows), swing opposite the legs, elbow bends on the forward swing
  const relax = 0.02 * breath * still;
  let shL = -hipL * 0.72 - 0.06 + relax, shR = -hipR * 0.72 - 0.06 + relax;
  let elL = -0.22 - 0.4 * Math.max(0, -shL) * walk - 0.03 * still, elR = -0.22 - 0.4 * Math.max(0, -shR) * walk - 0.03 * still;
  let armOutL = 0.1, armOutR = -0.1;
  if (pose === "point") { shR = lerp(shR, -1.4, poseAmt); elR = lerp(elR, -0.12, poseAmt); armOutR = lerp(armOutR, -0.25, poseAmt); }
  if (pose === "type") {
    const tap = 0.05 * Math.sin(t * 0.9 + sd), tap2 = 0.05 * Math.sin(t * 1.1 + sd + 2);
    shL = lerp(shL, -0.55, poseAmt); shR = lerp(shR, -0.55, poseAmt);
    elL = lerp(elL, -1.05 + tap, poseAmt); elR = lerp(elR, -1.05 + tap2, poseAmt);
    armOutL = lerp(armOutL, 0.2, poseAmt); armOutR = lerp(armOutR, -0.2, poseAmt);
  }
  if (pose === "cheer") { shR = lerp(shR, -2.8, poseAmt); elR = lerp(elR, -0.2, poseAmt); }
  const sleeve = L.top.long;
  const sm = smile ?? L.smile;
  const chestS = 1 + 0.014 * breath * still;

  return (
    <group position={[pos[0], pos[1] + bob, pos[2]]} rotation={[0, heading, 0]} scale={scale}>
      <group position={[sway, 0.94, 0]} rotation={[0, turn * 0.25 + pelvisYaw, roll]}>
        {/* hips */}
        <mesh material={M.pants} position={[0, -0.005, 0]} scale={[0.98, 0.5, 0.6]}>
          <sphereGeometry args={[0.15, 22, 14]} />
        </mesh>
        {/* legs: tapered, trousers; shoes */}
        {([[0.092, hipL, kneeL], [-0.092, hipR, kneeR]] as const).map(([x, hip, knee], i) => (
          <group key={i} position={[x, 0, 0]}>
            <Limb len={0.45} r={0.074} r2={0.058} m={M.pants} rot={hip}>
              <Limb len={0.43} r={0.058} r2={0.045} m={M.pants} rot={knee}>
                <group rotation={[-knee * 0.35 - hip * 0.2, 0, 0]}>
                  <mesh material={M.shoes} position={[0, -0.03, 0.055]} scale={[0.9, 0.5, 1.9]}><sphereGeometry args={[0.055, 14, 10]} /></mesh>
                </group>
              </Limb>
            </Limb>
          </group>
        ))}
        {/* torso */}
        <group rotation={[0.04 + 0.05 * walk, turn * 0.35 + torsoYaw - pelvisYaw, -roll * 0.6]}>
          <group scale={[1, chestS, 1]}>
            <mesh material={M.top} geometry={TORSO} scale={[1.12, 1, 0.66]} />
          </group>
          {/* neck + collar */}
          <mesh material={M.skin} position={[0, 0.6, 0.005]}><cylinderGeometry args={[0.043, 0.05, 0.11, 14]} /></mesh>
          <mesh material={M.top} position={[0, 0.555, 0.005]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.058, 0.014, 8, 20]} /></mesh>
          {/* head: settles against the torso's twist, plus idle looks */}
          <group position={[0, 0.735, 0.012]} rotation={[headTilt + headPitchIdle, turn * 0.45 - torsoYaw * 0.8 + headYawIdle, -roll * 0.3]}>
            <mesh material={M.skin} scale={[0.9, 1.1, 0.98]}><sphereGeometry args={[0.105, 28, 22]} /></mesh>
            {/* jaw/chin softening */}
            <mesh material={M.skin} position={[0, -0.05, 0.022]} scale={[0.78, 0.55, 0.8]}><sphereGeometry args={[0.08, 20, 14]} /></mesh>
            {/* ears */}
            <mesh material={M.skin} position={[0.094, 0.0, -0.005]} scale={[0.45, 1, 0.75]}><sphereGeometry args={[0.021, 10, 8]} /></mesh>
            <mesh material={M.skin} position={[-0.094, 0.0, -0.005]} scale={[0.45, 1, 0.75]}><sphereGeometry args={[0.021, 10, 8]} /></mesh>
            {/* hair: cap over the crown and back, forehead clear */}
            <mesh material={M.hair} position={[0, 0.012, -0.004]} rotation={[-0.3, 0, 0]} scale={[0.94, 1.08, 1.0]}>
              <sphereGeometry args={[0.113, 28, 18, 0, Math.PI * 2, 0, 1.25]} />
            </mesh>
            {L.longHair && <mesh material={M.hair} position={[0, -0.06, -0.06]} scale={[1.02, 1.45, 0.62]}><sphereGeometry args={[0.1, 20, 14]} /></mesh>}
            {/* eyes, brows, nose, mouth */}
            <Eye x={0.034} gx={gx} gy={gy} lid={lid} skin={M.skin} m={M} />
            <Eye x={-0.034} gx={gx} gy={gy} lid={lid} skin={M.skin} m={M} />
            <mesh material={M.brow} position={[0.035, 0.041, 0.094]} rotation={[-0.38, 0, -0.1 + 0.05 * sm]}><boxGeometry args={[0.03, 0.0055, 0.008]} /></mesh>
            <mesh material={M.brow} position={[-0.035, 0.041, 0.094]} rotation={[-0.38, 0, 0.1 - 0.05 * sm]}><boxGeometry args={[0.03, 0.0055, 0.008]} /></mesh>
            <mesh material={M.skin} position={[0, -0.016, 0.1]} scale={[0.75, 1, 1]}><sphereGeometry args={[0.014, 12, 10]} /></mesh>
            <mesh material={M.lip} position={[0, -0.036 - 0.004 * sm, 0.092]} rotation={[-0.25, 0, -Math.PI / 2 - (Math.PI * (0.32 + 0.22 * sm)) / 2]}>
              <torusGeometry args={[0.018, 0.0028, 8, 20, Math.PI * (0.32 + 0.22 * sm)]} />
            </mesh>
          </group>
          {/* arms: sleeve on the upper arm; forearm sleeve or skin; hands */}
          {([[0.215, armOutL, shL, elL], [-0.215, armOutR, shR, elR]] as const).map(([x, out, sh, el], i) => (
            <group key={i} position={[x * 0.9, 0.445, 0]} rotation={[0, 0, out]}>
              <mesh material={M.top} scale={[1, 0.95, 0.95]}><sphereGeometry args={[0.051, 16, 12]} /></mesh>
              <Limb len={0.29} r={0.05} r2={0.042} m={M.top} rot={sh}>
                <Limb len={0.26} r={0.044} r2={0.036} m={sleeve ? M.top : M.skin} rot={el}>
                  <mesh material={M.skin} position={[0, -0.045, 0.004]} scale={[0.78, 1.25, 0.55]}><sphereGeometry args={[0.04, 12, 10]} /></mesh>
                </Limb>
              </Limb>
            </group>
          ))}
        </group>
      </group>
    </group>
  );
};

/**
 * Walk along a polyline: eases in from standstill and out to a stop (no instant start/stop), rounds the
 * corners, and turns the body smoothly toward where it is going. Returns position, heading, gait phase
 * (tied to distance so feet never slide) and `gait` 0..1 (blend standing -> walking with speed).
 */
export function walkPath(frame: number, f0: number, pts: V3[], speed = 0.045) {
  const segs = pts.slice(1).map((p, i) => {
    const a = pts[i];
    return { a, b: p, len: Math.hypot(p[0] - a[0], p[2] - a[2]) };
  });
  const total = segs.reduce((s, x) => s + x.len, 0);
  const at = (d: number): V3 => {
    d = clamp(d, 0, total);
    for (const sgm of segs) {
      if (d <= sgm.len || sgm === segs[segs.length - 1]) {
        const u = sgm.len ? Math.min(1, d / sgm.len) : 1;
        return [lerp(sgm.a[0], sgm.b[0], u), sgm.a[1], lerp(sgm.a[2], sgm.b[2], u)];
      }
      d -= sgm.len;
    }
    return pts[pts.length - 1];
  };
  // trapezoid speed profile: accelerate over ra frames, cruise, decelerate over rd frames
  const ra = 16, rd = 20, v = speed;
  const cruise = Math.max(0, total / v - ra / 2 - rd / 2);
  const T = ra + cruise + rd;
  const e = clamp(frame - f0, 0, T);
  let dist: number;
  if (e < ra) dist = (v * e * e) / (2 * ra);
  else if (e < ra + cruise) dist = (v * ra) / 2 + v * (e - ra);
  else {
    const k = e - ra - cruise;
    dist = (v * ra) / 2 + v * cruise + v * k - (v * k * k) / (2 * rd);
  }
  dist = Math.min(dist, total);
  const vel = e < ra ? e / ra : e < ra + cruise ? 1 : 1 - (e - ra - cruise) / rd;
  // rounded corners: average of nearby path points
  const W = 0.22;
  const p0 = at(dist - W), p1 = at(dist), p2 = at(dist + W);
  const pos: V3 = [(p0[0] + 2 * p1[0] + p2[0]) / 4, p1[1], (p0[2] + 2 * p1[2] + p2[2]) / 4];
  const ahead = at(Math.min(total, dist + 0.45)), behind = at(Math.max(0, dist - 0.05));
  const dx = ahead[0] - behind[0], dz = ahead[2] - behind[2];
  const last = segs[segs.length - 1];
  const heading = Math.hypot(dx, dz) > 1e-4 ? Math.atan2(dx, dz) : Math.atan2(last.b[0] - last.a[0], last.b[2] - last.a[2]);
  const moving = frame > f0 && e < T;
  return { pos, heading, phase: dist * 4.4, moving, done: e >= T, gait: moving ? clamp(vel * 1.15, 0, 1) : 0 };
}

/* --------------------------------- robot arm -------------------------------- */

/** Industrial 6-axis arm. Angles in radians. `grip` 0 open .. 1 closed. Units: metres (reach ~1.6). */
export const RobotArm: React.FC<{
  pos?: V3; yaw: number; shoulder: number; elbow: number; wrist: number; roll?: number; grip?: number; accent?: string; ledOn?: number; scale?: number;
  children?: React.ReactNode; // held object, attached at the gripper
}> = ({ pos = [0, 0, 0], yaw, shoulder, elbow, wrist, roll = 0, grip = 0, accent = C.neon, ledOn = 1, scale = 1, children }) => {
  const W = useMemo(mat.white, []);
  const D = useMemo(mat.dark, []);
  const G = useMemo(() => mat.glow(accent, 1.6 * ledOn + 0.2), [accent, ledOn]);
  const g = 0.055 * (1 - grip) + 0.012;
  return (
    <group position={pos} scale={scale}>
      <mesh material={D} position={[0, 0.06, 0]}><cylinderGeometry args={[0.34, 0.38, 0.12, 40]} /></mesh>
      <group rotation={[0, yaw, 0]}>
        <mesh material={W} position={[0, 0.28, 0]}><cylinderGeometry args={[0.24, 0.29, 0.34, 40]} /></mesh>
        <mesh material={G} position={[0, 0.13, 0]}><torusGeometry args={[0.3, 0.012, 8, 64]} /></mesh>
        <group position={[0, 0.5, 0]} rotation={[0, 0, Math.PI / 2]}>
          <mesh material={D}><cylinderGeometry args={[0.16, 0.16, 0.42, 32]} /></mesh>
        </group>
        {/* shoulder */}
        <group position={[0, 0.5, 0]} rotation={[shoulder, 0, 0]}>
          <mesh material={W} position={[0, 0.42, 0]}><boxGeometry args={[0.22, 0.84, 0.26]} /></mesh>
          <group position={[0, 0.86, 0]}>
            <group rotation={[0, 0, Math.PI / 2]}><mesh material={D}><cylinderGeometry args={[0.13, 0.13, 0.34, 28]} /></mesh></group>
            {/* elbow */}
            <group rotation={[elbow, 0, 0]}>
              <mesh material={W} position={[0, 0.34, 0]}><cylinderGeometry args={[0.085, 0.11, 0.7, 28]} /></mesh>
              <mesh material={G} position={[0, 0.12, 0]}><torusGeometry args={[0.105, 0.008, 6, 40]} /></mesh>
              <group position={[0, 0.7, 0]} rotation={[wrist, roll, 0]}>
                <mesh material={D}><sphereGeometry args={[0.085, 20, 16]} /></mesh>
                <mesh material={W} position={[0, 0.1, 0]}><cylinderGeometry args={[0.06, 0.07, 0.12, 24]} /></mesh>
                <mesh material={D} position={[0, 0.17, 0]}><boxGeometry args={[0.16, 0.03, 0.07]} /></mesh>
                <mesh material={D} position={[g, 0.24, 0]}><boxGeometry args={[0.02, 0.12, 0.06]} /></mesh>
                <mesh material={D} position={[-g, 0.24, 0]}><boxGeometry args={[0.02, 0.12, 0.06]} /></mesh>
                <group position={[0, 0.27, 0]}>{children}</group>
              </group>
            </group>
          </group>
        </group>
      </group>
    </group>
  );
};

/* ------------------------------------ car ----------------------------------- */

export const Car: React.FC<{ pos: V3; heading?: number; wheelSpin?: number; lidar?: number; body?: string }> = ({ pos, heading = 0, wheelSpin = 0, lidar = 0, body = "#D9D5EA" }) => {
  const shape = useMemo(() => {
    const s = new THREE.Shape();
    // side profile (x along length, y up), length 4.4, height 1.35
    s.moveTo(-2.2, 0.28);
    s.lineTo(-2.2, 0.72);
    s.quadraticCurveTo(-2.15, 0.86, -1.6, 0.9);
    s.lineTo(-0.9, 0.95);
    s.quadraticCurveTo(-0.5, 1.36, 0.25, 1.36);
    s.quadraticCurveTo(0.95, 1.34, 1.35, 0.98);
    s.lineTo(2.05, 0.86);
    s.quadraticCurveTo(2.25, 0.8, 2.22, 0.55);
    s.lineTo(2.2, 0.28);
    s.lineTo(-2.2, 0.28);
    return s;
  }, []);
  const bodyGeo = useMemo(() => {
    const g = new THREE.ExtrudeGeometry(shape, { depth: 1.7, bevelEnabled: true, bevelSize: 0.12, bevelThickness: 0.14, bevelSegments: 6, curveSegments: 24 });
    g.translate(0, 0, -0.85);
    return g;
  }, [shape]);
  const paint = useMemo(() => new THREE.MeshPhysicalMaterial({ color: body, roughness: 0.22, metalness: 0.55, clearcoat: 1, clearcoatRoughness: 0.08 }), [body]);
  const glass = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#0B0818", roughness: 0.05, metalness: 0.2, clearcoat: 1 }), []);
  const tyre = useMemo(() => new THREE.MeshStandardMaterial({ color: "#0E0C16", roughness: 0.8 }), []);
  const rim = useMemo(mat.metal, []);
  const head = useMemo(() => mat.glow("#F5F3FF", 3), []);
  const tail = useMemo(() => mat.glow(C.magenta, 2.2), []);
  const lid = useMemo(() => mat.glow(C.neon, 2.5), []);
  return (
    <group position={pos} rotation={[0, heading, 0]}>
      <mesh geometry={bodyGeo} material={paint} rotation={[0, Math.PI / 2, 0]} />
      {/* glasshouse */}
      <mesh material={glass} position={[0, 1.08, -0.1]} rotation={[0, Math.PI / 2, 0]} scale={[1.8, 0.4, 1.92]}>
        <boxGeometry args={[1, 1, 1]} />
      </mesh>
      {/* lights */}
      <mesh material={head} position={[0.62, 0.68, 2.33]}><boxGeometry args={[0.42, 0.06, 0.04]} /></mesh>
      <mesh material={head} position={[-0.62, 0.68, 2.33]}><boxGeometry args={[0.42, 0.06, 0.04]} /></mesh>
      <mesh material={tail} position={[0, 0.78, -2.35]}><boxGeometry args={[1.7, 0.05, 0.04]} /></mesh>
      {/* lidar */}
      <group position={[0, 1.52, -0.1]}>
        <mesh material={rim}><cylinderGeometry args={[0.13, 0.15, 0.14, 24]} /></mesh>
        <mesh material={lid} rotation={[0, lidar * 12, 0]} position={[0, 0.02, 0]}><torusGeometry args={[0.15, 0.012, 6, 24, Math.PI / 2]} /></mesh>
      </group>
      {[[-0.92, 1.38], [0.92, 1.38], [-0.92, -1.42], [0.92, -1.42]].map(([x, z], i) => (
        <group key={i} position={[x, 0.36, z]} rotation={[wheelSpin, 0, Math.PI / 2]}>
          <mesh material={tyre}><cylinderGeometry args={[0.36, 0.36, 0.26, 28]} /></mesh>
          <mesh material={rim} position={[0, x > 0 ? 0.135 : -0.135, 0]}><cylinderGeometry args={[0.22, 0.22, 0.02, 10]} /></mesh>
        </group>
      ))}
    </group>
  );
};

/* ---------------------------------- labels ---------------------------------- */

/** Text drawn into a canvas texture (deterministic). */
export function useTextTexture(text: string, opts: { size?: number; color?: string; bg?: string; font?: string; w?: number; h?: number; weight?: number; align?: CanvasTextAlign } = {}) {
  const { size = 64, color = C.white, bg = "rgba(0,0,0,0)", font = "'JetBrains Mono'", w = 512, h = 128, weight = 600, align = "left" } = opts;
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    const g = c.getContext("2d")!;
    g.fillStyle = bg;
    g.fillRect(0, 0, w, h);
    g.font = `${weight} ${size}px ${font}`;
    g.fillStyle = color;
    g.textAlign = align;
    g.textBaseline = "middle";
    g.fillText(text, align === "center" ? w / 2 : 16, h / 2);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    return t;
  }, [text, size, color, bg, font, w, h, weight, align]);
}

/** Wireframe detection box with a label (3D computer-vision overlay). */
export const DetectBox: React.FC<{ pos: V3; size: V3; label: string; p: number; color?: string; flip?: boolean }> = ({ pos, size, label, p, color = C.neon, flip = false }) => {
  const tex = useTextTexture(label, { size: 52, w: 640, h: 96, bg: "rgba(112,40,217,0.85)", color: "#F5F3FF" });
  const edges = useMemo(() => new THREE.EdgesGeometry(new THREE.BoxGeometry(...size)), [size]);
  const lm = useMemo(() => new THREE.LineBasicMaterial({ color: new THREE.Color(color).multiplyScalar(1.6), transparent: true, toneMapped: false }), [color]);
  lm.opacity = p;
  const s = 0.6 + 0.4 * p;
  return (
    <group position={pos}>
      <lineSegments geometry={edges} material={lm} scale={s} />
      <mesh position={[0, size[1] / 2 + (flip ? 0.06 : 0.3), 0]} rotation={[0, flip ? 0 : Math.PI, 0]} scale={[(size[0] * 0.9 + 0.4) * (flip ? 0.5 : 1.7), (size[0] * 0.9 + 0.4) * (flip ? 0.5 : 1.7) * (96 / 640), 1]}>
        <planeGeometry args={[1, 1]} />
        <meshBasicMaterial map={tex} transparent opacity={p} toneMapped={false} depthTest={false} />
      </mesh>
    </group>
  );
};

/* ------------------------------- circuit board ------------------------------ */

type Trace = { pts: [number, number][]; w: number };

function rng(seed: number) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

/** Procedural PCB: routed traces (45° bends), vias, SMD parts and a central processor. */
export function makeBoard(seed = 7, n = 64, size = 8) {
  const r = rng(seed);
  const traces: Trace[] = [];
  for (let i = 0; i < n; i++) {
    const side = Math.floor(r() * 4);
    const t = (r() - 0.5) * 1.6;
    // start near the processor pads, run outward with one 45° jog
    const pad: [number, number] = side === 0 ? [0.78, t] : side === 1 ? [-0.78, t] : side === 2 ? [t, 0.78] : [t, -0.78];
    const dir: [number, number] = side === 0 ? [1, 0] : side === 1 ? [-1, 0] : side === 2 ? [0, 1] : [0, -1];
    const l1 = 0.3 + r() * 1.2;
    const jog = (r() < 0.5 ? -1 : 1) * (0.2 + r() * 0.8);
    const p1: [number, number] = [pad[0] + dir[0] * l1, pad[1] + dir[1] * l1];
    const p2: [number, number] = [p1[0] + dir[0] * Math.abs(jog) + (dir[1] !== 0 ? jog : 0), p1[1] + dir[1] * Math.abs(jog) + (dir[0] !== 0 ? jog : 0)];
    const l3 = size * 0.5;
    const p3: [number, number] = [p2[0] + dir[0] * l3, p2[1] + dir[1] * l3];
    traces.push({ pts: [pad, p1, p2, p3], w: r() < 0.25 ? 0.045 : 0.026 });
  }
  return traces;
}

export function traceLen(t: Trace) {
  let L = 0;
  for (let i = 1; i < t.pts.length; i++) L += Math.hypot(t.pts[i][0] - t.pts[i - 1][0], t.pts[i][1] - t.pts[i - 1][1]);
  return L;
}

export function tracePoint(t: Trace, u: number): [number, number] {
  let d = clamp(u) * traceLen(t);
  for (let i = 1; i < t.pts.length; i++) {
    const a = t.pts[i - 1], b = t.pts[i];
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (d <= l) return [lerp(a[0], b[0], d / l), lerp(a[1], b[1], d / l)];
    d -= l;
  }
  return t.pts[t.pts.length - 1];
}

/**
 * Board lying in the XZ plane (y up). `pulses`: [traceIndex, progress 0..1 (inward), intensity].
 * The processor die glows with `dieGlow`.
 */
export const CircuitBoard: React.FC<{ traces: Trace[]; pulses: [number, number, number][]; dieGlow?: number; size?: number; label?: string }> = ({ traces, pulses, dieGlow = 0, size = 9, label = "MCU · 01" }) => {
  const mask = useMemo(() => new THREE.MeshStandardMaterial({ color: "#150C33", roughness: 0.38, metalness: 0.15 }), []);
  const copper = useMemo(() => new THREE.MeshStandardMaterial({ color: "#A99BD6", roughness: 0.28, metalness: 0.85 }), []);
  const chipM = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#0E0A1C", roughness: 0.3, metalness: 0.3, clearcoat: 0.8 }), []);
  const pinM = useMemo(mat.metal, []);
  const dieM = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon), toneMapped: false }), []);
  dieM.color.set(C.neon).multiplyScalar(0.3 + dieGlow * 2.4);
  const ihsM = useMemo(() => new THREE.MeshStandardMaterial({ color: "#C9C3DE", roughness: 0.32, metalness: 0.95 }), []);
  const pulseM = useMemo(() => mat.glow(C.neon, 3), []);
  const label3 = useTextTexture(label, { size: 46, w: 512, h: 96, color: "#5E557F", align: "center", weight: 600 });
  const segs = useMemo(() => {
    const out: { x: number; z: number; len: number; ang: number; w: number }[] = [];
    traces.forEach((t) => {
      for (let i = 1; i < t.pts.length; i++) {
        const a = t.pts[i - 1], b = t.pts[i];
        const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        out.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, len: len + t.w, ang: Math.atan2(b[1] - a[1], b[0] - a[0]), w: t.w });
      }
    });
    return out;
  }, [traces]);
  const parts = useMemo(() => {
    const r = rng(99);
    return Array.from({ length: 46 }, () => {
      let x = (r() - 0.5) * size, z = (r() - 0.5) * size;
      if (Math.abs(x) < 1.3 && Math.abs(z) < 1.3) x += 2.2;
      return { x, z, rot: r() < 0.5 ? 0 : Math.PI / 2, kind: r() < 0.7 ? 0 : 1 };
    });
  }, [size]);
  return (
    <group>
      <mesh material={mask} position={[0, -0.04, 0]}><boxGeometry args={[size, 0.08, size]} /></mesh>
      {segs.map((s, i) => (
        <mesh key={i} material={copper} position={[s.x, 0.004, s.z]} rotation={[0, -s.ang, 0]}>
          <boxGeometry args={[s.len, 0.012, s.w]} />
        </mesh>
      ))}
      {traces.map((t, i) => (
        <mesh key={`v${i}`} material={copper} position={[t.pts[3][0], 0.006, t.pts[3][1]]} rotation={[-Math.PI / 2, 0, 0]}>
          <ringGeometry args={[0.03, 0.065, 20]} />
        </mesh>
      ))}
      {parts.map((p, i) => (
        <group key={`p${i}`} position={[p.x, 0.03, p.z]} rotation={[0, p.rot, 0]}>
          <mesh material={p.kind ? chipM : mask}><boxGeometry args={p.kind ? [0.36, 0.08, 0.36] : [0.2, 0.06, 0.1]} /></mesh>
          {!p.kind && <mesh material={pinM} position={[0.085, 0, 0]}><boxGeometry args={[0.04, 0.065, 0.105]} /></mesh>}
          {!p.kind && <mesh material={pinM} position={[-0.085, 0, 0]}><boxGeometry args={[0.04, 0.065, 0.105]} /></mesh>}
        </group>
      ))}
      {/* processor: substrate, metal heat-spreader, glowing seam */}
      <mesh material={chipM} position={[0, 0.05, 0]}><boxGeometry args={[1.5, 0.1, 1.5]} /></mesh>
      <mesh material={dieM} position={[0, 0.105, 0]}><boxGeometry args={[1.18, 0.012, 1.18]} /></mesh>
      <mesh material={ihsM} position={[0, 0.15, 0]}><boxGeometry args={[1.12, 0.08, 1.12]} /></mesh>
      <mesh position={[0, 0.191, 0.3]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[0.8, 0.15]} />
        <meshBasicMaterial map={label3} transparent />
      </mesh>
      {Array.from({ length: 4 * 12 }, (_, i) => {
        const side = Math.floor(i / 12), k = (i % 12) - 5.5;
        const x = side < 2 ? (side ? -0.79 : 0.79) : k * 0.11, z = side < 2 ? k * 0.11 : side === 2 ? 0.79 : -0.79;
        return <mesh key={`pin${i}`} material={pinM} position={[x, 0.02, z]}><boxGeometry args={side < 2 ? [0.1, 0.03, 0.045] : [0.045, 0.03, 0.1]} /></mesh>;
      })}
      {pulses.map(([ti, u, k], i) => {
        if (k <= 0.01) return null;
        const t = traces[ti % traces.length];
        const [x, z] = tracePoint(t, 1 - u);
        return (
          <group key={`pl${i}`} position={[x, 0.03, z]}>
            <mesh material={pulseM} scale={k}><sphereGeometry args={[0.045, 12, 10]} /></mesh>
            <pointLight color={C.neon} intensity={k * 1.6} distance={1.4} decay={2} />
          </group>
        );
      })}
    </group>
  );
};

/** Glowing tube along points, revealed from 0..p. */
export const GlowTube: React.FC<{ pts: V3[]; p: number; r?: number; color?: string; k?: number }> = ({ pts, p, r = 0.012, color = C.neon, k = 2.2 }) => {
  const geo = useMemo(() => {
    const path = new THREE.CurvePath<THREE.Vector3>();
    for (let i = 1; i < pts.length; i++) path.add(new THREE.LineCurve3(new THREE.Vector3(...pts[i - 1]), new THREE.Vector3(...pts[i])));
    return new THREE.TubeGeometry(path as unknown as THREE.Curve<THREE.Vector3>, 160, r, 8, false);
  }, [pts, r]);
  const m = useMemo(() => mat.glow(color, k), [color, k]);
  const idx = geo.index!.count;
  geo.setDrawRange(0, Math.floor((idx * clamp(p)) / 6) * 6);
  return <mesh geometry={geo} material={m} />;
};

/** Point along a polyline at u (0..1). */
export function polyPoint(pts: V3[], u: number): V3 {
  const L = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1], p[2] - pts[i][2]));
  let d = clamp(u) * L.reduce((a, b) => a + b, 0);
  for (let i = 0; i < L.length; i++) {
    if (d <= L[i]) {
      const t = L[i] ? d / L[i] : 0;
      return [lerp(pts[i][0], pts[i + 1][0], t), lerp(pts[i][1], pts[i + 1][1], t), lerp(pts[i][2], pts[i + 1][2], t)];
    }
    d -= L[i];
  }
  return pts[pts.length - 1];
}

export { tween, ease };
