/**
 * SPARC 3D kit (original procedural models, frame-driven, deterministic):
 * Mannequin (walk cycle), RobotArm (6-axis + gripper), Car (with lidar), CircuitBoard (traces + pulses),
 * TextTag (canvas label), Tube pulse helpers, Cam (camera rig from keyframes).
 */
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import React, { useEffect, useMemo } from "react";
import { useVideoConfig } from "remotion";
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
export function camAt(frame: number, keys: CamKey[]) {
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

/* --------------------------------- mannequin -------------------------------- */

const Limb: React.FC<{ len: number; r: number; m: THREE.Material; rot?: number; rotZ?: number; children?: React.ReactNode }> = ({ len, r, m, rot = 0, rotZ = 0, children }) => (
  <group rotation={[rot, 0, rotZ]}>
    <mesh position={[0, -len / 2, 0]} material={m} castShadow>
      <capsuleGeometry args={[r, Math.max(0.01, len - 2 * r), 6, 14]} />
    </mesh>
    <group position={[0, -len, 0]}>{children}</group>
  </group>
);

export type Pose = "walk" | "stand" | "point" | "type" | "cheer";

/**
 * Stylised human figure (faceless, gender-neutral). `phase` drives the walk cycle; `walk` 0..1 blends
 * from standing to walking. Heading in radians (0 = facing +z, toward camera).
 */
export const Mannequin: React.FC<{
  pos: V3; heading?: number; phase?: number; walk?: number; pose?: Pose; poseAmt?: number; scale?: number;
  material?: THREE.Material; headTilt?: number; turn?: number;
}> = ({ pos, heading = 0, phase = 0, walk = 0, pose = "stand", poseAmt = 1, scale = 1, material, headTilt = 0, turn = 0 }) => {
  const m = useMemo(() => material ?? mat.figure(), [material]);
  const s = Math.sin(phase), c = Math.cos(phase);
  const hipL = s * 0.48 * walk, hipR = -s * 0.48 * walk;
  const kneeL = walk * 0.75 * Math.max(0, -Math.sin(phase - 0.9)) + 0.04;
  const kneeR = walk * 0.75 * Math.max(0, Math.sin(phase - 0.9)) + 0.04;
  let shL = -hipL * 0.75, shR = -hipR * 0.75, elL = -0.18 - 0.25 * walk, elR = -0.18 - 0.25 * walk, armOutL = 0.07, armOutR = -0.07;
  if (pose === "point") { shR = lerp(shR, -1.45, poseAmt); elR = lerp(elR, -0.05, poseAmt); armOutR = lerp(armOutR, -0.2, poseAmt); }
  if (pose === "type") { shL = lerp(shL, -0.6, poseAmt); shR = lerp(shR, -0.6, poseAmt); elL = lerp(elL, -1.0, poseAmt); elR = lerp(elR, -1.0, poseAmt); }
  if (pose === "cheer") { shR = lerp(shR, -2.8, poseAmt); elR = lerp(elR, -0.2, poseAmt); }
  const bob = Math.abs(c) * 0.035 * walk;
  return (
    <group position={[pos[0], pos[1] + bob, pos[2]]} rotation={[0, heading, 0]} scale={scale}>
      <group position={[0, 0.94, 0]} rotation={[0, turn * 0.3, 0]}>
        {/* pelvis */}
        <mesh material={m} position={[0, 0.02, 0]} scale={[1, 0.7, 0.75]}>
          <sphereGeometry args={[0.15, 20, 14]} />
        </mesh>
        {/* legs */}
        <group position={[0.095, 0, 0]}>
          <Limb len={0.45} r={0.072} m={m} rot={hipL}>
            <Limb len={0.44} r={0.058} m={m} rot={kneeL}>
              <mesh material={m} position={[0, -0.02, 0.06]} scale={[1, 0.55, 1.8]}><sphereGeometry args={[0.055, 12, 10]} /></mesh>
            </Limb>
          </Limb>
        </group>
        <group position={[-0.095, 0, 0]}>
          <Limb len={0.45} r={0.072} m={m} rot={hipR}>
            <Limb len={0.44} r={0.058} m={m} rot={kneeR}>
              <mesh material={m} position={[0, -0.02, 0.06]} scale={[1, 0.55, 1.8]}><sphereGeometry args={[0.055, 12, 10]} /></mesh>
            </Limb>
          </Limb>
        </group>
        {/* torso */}
        <group rotation={[0.04 + 0.05 * walk, turn * 0.4, 0]}>
          <mesh material={m} position={[0, 0.3, 0]} scale={[1, 1, 0.62]}>
            <capsuleGeometry args={[0.16, 0.3, 8, 18]} />
          </mesh>
          {/* neck + head */}
          <mesh material={m} position={[0, 0.6, 0]}><cylinderGeometry args={[0.045, 0.05, 0.1, 12]} /></mesh>
          <group position={[0, 0.72, 0.01]} rotation={[headTilt, turn * 0.5, 0]}>
            <mesh material={m} scale={[0.92, 1.12, 1]}><sphereGeometry args={[0.105, 24, 18]} /></mesh>
          </group>
          {/* arms */}
          <group position={[0.21, 0.52, 0]} rotation={[0, 0, armOutL]}>
            <Limb len={0.3} r={0.05} m={m} rot={shL}>
              <Limb len={0.28} r={0.042} m={m} rot={elL} />
            </Limb>
          </group>
          <group position={[-0.21, 0.52, 0]} rotation={[0, 0, armOutR]}>
            <Limb len={0.3} r={0.05} m={m} rot={shR}>
              <Limb len={0.28} r={0.042} m={m} rot={elR} />
            </Limb>
          </group>
        </group>
      </group>
    </group>
  );
};

/** Walk along a polyline at constant speed: returns position, heading and gait phase for a frame. */
export function walkPath(frame: number, f0: number, pts: V3[], speed = 0.045) {
  const segs = pts.slice(1).map((p, i) => {
    const a = pts[i];
    return { a, b: p, len: Math.hypot(p[0] - a[0], p[2] - a[2]) };
  });
  const total = segs.reduce((s, x) => s + x.len, 0);
  let d = clamp((frame - f0) * speed, 0, total);
  const moving = frame > f0 && (frame - f0) * speed < total;
  const dist = d;
  for (const sgm of segs) {
    if (d <= sgm.len || sgm === segs[segs.length - 1]) {
      const t = sgm.len ? Math.min(1, d / sgm.len) : 1;
      const pos: V3 = [lerp(sgm.a[0], sgm.b[0], t), sgm.a[1], lerp(sgm.a[2], sgm.b[2], t)];
      const heading = Math.atan2(sgm.b[0] - sgm.a[0], sgm.b[2] - sgm.a[2]);
      return { pos, heading, phase: dist * 4.4, moving, done: dist >= total };
    }
    d -= sgm.len;
  }
  return { pos: pts[pts.length - 1], heading: 0, phase: 0, moving: false, done: true };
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
