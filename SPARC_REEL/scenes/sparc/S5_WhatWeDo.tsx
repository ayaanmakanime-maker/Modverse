import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../engine/motion/easing";
import { clamp, tween } from "../engine/motion/interp";
import { C, F, SCENES, mark } from "./brand";
import { Grain, Vignette } from "./kit";
import { CamKey, CircuitBoard, DetectBox, GlowTube, Mannequin, RobotArm, Stage, V3, camAt, makeBoard, mat } from "./three";

const S = SCENES.S5.from;
const L = (k: string) => mark(k) - S;

const CODE = [
  ["// smart room · presence → light + climate", "#8F84B8"],
  ["const int PIR = 2, LIGHT = 9;", C.white],
  ["", C.white],
  ["void loop() {", C.neon],
  ["  if (digitalRead(PIR)) {", C.white],
  ["    analogWrite(LIGHT, 255);", C.white],
  ["    climate.target(22);", C.white],
  ["  } else {", C.white],
  ["    idleOff(3000);", C.white],
  ["  }", C.white],
  ["}", C.neon],
] as const;

/** Laptop screen: code typed in over time (canvas texture, redrawn per visible character count). */
function useCodeTexture(chars: number) {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 1024;
    c.height = 640;
    const g = c.getContext("2d")!;
    g.fillStyle = "#0B0718";
    g.fillRect(0, 0, 1024, 640);
    g.fillStyle = "#170D45";
    g.fillRect(0, 0, 1024, 44);
    ["#F21B60", "#B44CFF", "#7028D9"].forEach((col, i) => {
      g.fillStyle = col;
      g.beginPath();
      g.arc(26 + i * 24, 22, 7, 0, Math.PI * 2);
      g.fill();
    });
    g.font = "500 22px 'JetBrains Mono'";
    g.fillStyle = "#8F84B8";
    g.fillText("smart_room.ino", 110, 29);
    g.font = "500 30px 'JetBrains Mono'";
    let left = chars;
    CODE.forEach(([line, col], i) => {
      const show = line.slice(0, Math.max(0, left));
      left -= line.length + 1;
      g.fillStyle = "#4A4170";
      g.fillText(String(i + 1).padStart(2, " "), 18, 92 + i * 48);
      g.fillStyle = col;
      g.fillText(show, 78, 92 + i * 48);
      if (left < 0 && left > -line.length - 2 && show.length === Math.max(0, line.length + left + 1)) {
        g.fillStyle = C.neon;
        g.fillRect(78 + g.measureText(show).width + 2, 68 + i * 48, 14, 32);
      }
    });
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [chars]);
}

/** Small rover prototype: chassis, wheels, sensor mast, tiny arm. `solid` 0 = holographic wireframe. */
const Rover: React.FC<{ pos: V3; solid: number; wheel: number; scale?: number; heading?: number }> = ({ pos, solid, wheel, scale = 1, heading = 0 }) => {
  const body = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#E9E6F4", roughness: 0.35, clearcoat: 0.6, transparent: true }), []);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({ color: "#1B1530", roughness: 0.6, transparent: true }), []);
  const wire = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon).multiplyScalar(1.6), wireframe: true, transparent: true, toneMapped: false }), []);
  const eye = useMemo(() => mat.glow(C.neon, 2), []);
  body.opacity = solid;
  dark.opacity = solid;
  wire.opacity = (1 - solid) * 0.9;
  const parts = (m: THREE.Material, d: THREE.Material) => (
    <>
      <mesh material={m} position={[0, 0.09, 0]}><boxGeometry args={[0.34, 0.08, 0.24]} /></mesh>
      <mesh material={m} position={[0.05, 0.16, 0]}><boxGeometry args={[0.16, 0.07, 0.16]} /></mesh>
      <mesh material={d} position={[0.12, 0.25, 0]}><cylinderGeometry args={[0.012, 0.012, 0.14, 8]} /></mesh>
      <mesh material={m} position={[0.12, 0.33, 0]}><boxGeometry args={[0.05, 0.04, 0.1]} /></mesh>
      {[[-0.11, 0.135], [0.11, 0.135], [-0.11, -0.135], [0.11, -0.135]].map(([x, z], i) => (
        <mesh key={i} material={d} position={[x, 0.05, z]} rotation={[Math.PI / 2, 0, wheel]}><cylinderGeometry args={[0.05, 0.05, 0.035, 18]} /></mesh>
      ))}
    </>
  );
  return (
    <group position={pos} scale={scale} rotation={[0, heading, 0]}>
      {solid > 0.01 && parts(body, dark)}
      {solid < 0.99 && parts(wire, wire)}
      {solid > 0.5 && <mesh material={eye} position={[0.148, 0.33, 0]}><boxGeometry args={[0.004, 0.015, 0.06]} /></mesh>}
    </group>
  );
};

const Lab: React.FC<{ f: number }> = ({ f }) => {
  const code = useCodeTexture(Math.floor(tween(f, 4, L("s5_ideas") - 4, 0, 180, ease.linear)));
  const traces = useMemo(() => makeBoard(31, 26), []);
  const bench = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#1C1438", roughness: 0.45, clearcoat: 0.4 }), []);
  const wall = useMemo(() => new THREE.MeshStandardMaterial({ color: "#140C2E", roughness: 0.9 }), []);
  const floor = useMemo(() => new THREE.MeshStandardMaterial({ color: "#0D0820", roughness: 0.6 }), []);
  const white = useMemo(mat.white, []);
  const dark = useMemo(mat.dark, []);
  const metal = useMemo(mat.metal, []);
  const strip = useMemo(() => mat.glow("#EFE9FF", 1.6), []);
  const holo = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon), transparent: true, opacity: 0.12, toneMapped: false, depthWrite: false, side: THREE.DoubleSide }), []);
  const ledR = useMemo(() => mat.glow(C.magenta, 2), []);
  const ledV = useMemo(() => mat.glow(C.neon, 2), []);
  const ledOff = useMemo(() => new THREE.MeshStandardMaterial({ color: "#3A2E5C" }), []);
  const tipM = useMemo(() => mat.glow("#FFE9F6", 1.0), []);
  const smoke = useMemo(() => new THREE.MeshBasicMaterial({ color: "#CFC6EE", transparent: true, opacity: 0.05, depthWrite: false }), []);
  const screenM = useMemo(() => new THREE.MeshBasicMaterial({ toneMapped: false }), []);
  screenM.map = code;
  screenM.needsUpdate = true;
  const solid = tween(f, L("s5_ideas") + 6, L("s5_ideas") + 40, 0, 1, ease.quadInOut);
  const blink = (k: number) => (Math.floor((f + k * 7) / 8) % 3 === 0 ? 1 : 0);
  const ai = tween(f, L("s5_ai") + 2, L("s5_ai") + 10, 0, 1, ease.quintOut);
  const people = tween(f, L("s5_workshops") - 20, L("s5_workshops") + 10, 0, 1, ease.quadInOut);
  return (
    <>
      <hemisphereLight args={[C.violet, "#05030C", 0.5]} />
      <directionalLight position={[3, 6, 5]} intensity={1.7} color="#F1ECFF" />
      <directionalLight position={[-4, 3, -3]} intensity={2.2} color={C.neon} />
      <pointLight position={[4.6, 2.6, 1.5]} intensity={8 + people * 10} distance={10} decay={1.5} color="#FFF4EE" />
      <mesh material={floor} rotation={[-Math.PI / 2, 0, 0]} position={[4.6, 0, 0]}><planeGeometry args={[30, 20]} /></mesh>
      <mesh material={wall} position={[4.6, 2.5, -1.9]}><planeGeometry args={[30, 5]} /></mesh>
      {Array.from({ length: 12 }, (_, i) => (
        <mesh key={i} material={strip} position={[-1.5 + i * 1.2, 2.9, -1.88]}><boxGeometry args={[0.7, 0.025, 0.02]} /></mesh>
      ))}
      {/* pegboard rows */}
      {Array.from({ length: 6 }, (_, r) => (
        <mesh key={`pg${r}`} material={dark} position={[4.6, 1.45 + r * 0.18, -1.89]}><boxGeometry args={[13, 0.008, 0.01]} /></mesh>
      ))}
      {/* bench */}
      <mesh material={bench} position={[4.6, 0.88, -0.2]}><boxGeometry args={[12.5, 0.06, 1.3]} /></mesh>
      {[-1.4, 10.6].map((x) => <mesh key={x} material={dark} position={[x, 0.43, -0.2]}><boxGeometry args={[0.08, 0.86, 1.1]} /></mesh>)}

      {/* A · laptop with code */}
      <group position={[0, 0.91, 0.05]} rotation={[0, -0.12, 0]}>
        <mesh material={metal} position={[0, 0.01, 0]}><boxGeometry args={[0.62, 0.02, 0.42]} /></mesh>
        <group position={[0, 0.02, -0.2]} rotation={[-0.22, 0, 0]}>
          <mesh material={metal} position={[0, 0.2, -0.006]}><boxGeometry args={[0.62, 0.4, 0.012]} /></mesh>
          <mesh material={screenM} position={[0, 0.2, 0.001]}><planeGeometry args={[0.58, 0.36]} /></mesh>
        </group>
      </group>
      {/* B · idea -> reality: projector puck, light cone, rover resolving from wireframe */}
      <group position={[1.9, 0.91, 0]}>
        <mesh material={dark}><cylinderGeometry args={[0.12, 0.14, 0.04, 32]} /></mesh>
        <mesh material={holo} position={[0, 0.22, 0]} scale={[1, 1, 1]}><cylinderGeometry args={[0.32, 0.12, 0.4, 32, 1, true]} /></mesh>
        <Rover pos={[0, 0.08 + (1 - solid) * 0.12, 0]} solid={solid} wheel={0} scale={1.4} heading={f / 60} />
      </group>
      {/* C · robotics: rover prototype driving + small arm */}
      <group position={[3.8, 0.91, 0.05]}>
        <Rover pos={[Math.sin(f / 30) * 0.15, 0, 0]} solid={1} wheel={f / 4} scale={1.6} />
        <RobotArm pos={[0.55, 0, -0.25]} scale={0.28} yaw={0.6 + Math.sin(f / 26) * 0.5} shoulder={0.5 + Math.sin(f / 19) * 0.2} elbow={1.1} wrist={0.7} grip={0.5 + 0.5 * Math.sin(f / 15)} />
      </group>
      {/* D · AI / computer vision: camera on a stand looking at objects */}
      <group position={[5.6, 0.91, 0]}>
        <mesh material={dark} position={[-0.45, 0.2, 0.1]}><cylinderGeometry args={[0.012, 0.012, 0.4, 8]} /></mesh>
        <group position={[-0.45, 0.42, 0.1]} rotation={[0, -0.4, -0.15]}>
          <mesh material={white}><boxGeometry args={[0.16, 0.1, 0.1]} /></mesh>
          <mesh material={dark} position={[0.1, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.035, 0.04, 0.06, 18]} /></mesh>
          <mesh material={ledV} position={[0.131, 0, 0]} rotation={[0, 0, Math.PI / 2]}><circleGeometry args={[0.02, 16]} /></mesh>
        </group>
        <mesh material={white} position={[0.1, 0.06, -0.1]}><boxGeometry args={[0.12, 0.12, 0.12]} /></mesh>
        <mesh material={ledOff} position={[0.38, 0.08, 0.02]}><cylinderGeometry args={[0.05, 0.05, 0.16, 24]} /></mesh>
        <mesh material={metal} position={[0.22, 0.05, 0.22]}><sphereGeometry args={[0.05, 24, 16]} /></mesh>
        <DetectBox pos={[0.1, 0.06, -0.1]} size={[0.18, 0.18, 0.18]} label="CUBE 0.98" p={ai} flip />
        <DetectBox pos={[0.38, 0.08, 0.02]} size={[0.14, 0.22, 0.14]} label="CYLINDER 0.95" p={tween(f, L("s5_ai") + 6, L("s5_ai") + 14, 0, 1)} flip />
        <DetectBox pos={[0.22, 0.05, 0.22]} size={[0.13, 0.13, 0.13]} label="SPHERE 0.93" p={tween(f, L("s5_ai") + 10, L("s5_ai") + 18, 0, 1)} color={C.magenta} flip />
      </group>
      {/* E · smart systems: microcontroller, breadboard, sensors, LEDs */}
      <group position={[7.3, 0.92, 0.05]}>
        <group scale={0.07}><CircuitBoard traces={traces} pulses={[[1, (f % 30) / 30, 1], [5, ((f + 15) % 30) / 30, 1]]} dieGlow={0.6} size={7} label="MCU" /></group>
        <mesh material={white} position={[0.62, 0.02, 0]}><boxGeometry args={[0.55, 0.04, 0.35]} /></mesh>
        {[0, 1, 2, 3].map((i) => (
          <mesh key={i} material={blink(i) ? (i % 2 ? ledR : ledV) : ledOff} position={[0.45 + i * 0.1, 0.07, 0.08]}><sphereGeometry args={[0.018, 12, 10]} /></mesh>
        ))}
        {/* ultrasonic sensor */}
        <mesh material={dark} position={[0.75, 0.09, -0.1]}><boxGeometry args={[0.16, 0.07, 0.02]} /></mesh>
        {[-0.04, 0.04].map((x) => <mesh key={x} material={metal} position={[0.75 + x, 0.09, -0.08]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.027, 0.027, 0.03, 20]} /></mesh>)}
        <GlowTube pts={[[0.25, 0.02, 0.1], [0.35, 0.1, 0.1], [0.45, 0.06, 0.08]]} p={1} r={0.005} color={C.magenta} k={1.2} />
        <GlowTube pts={[[0.25, 0.02, -0.05], [0.5, 0.14, -0.1], [0.72, 0.09, -0.1]]} p={1} r={0.005} color={C.neon} k={1.2} />
      </group>
      {/* F · hands-on: soldering iron on a board, under a work lamp */}
      <pointLight position={[9.0, 1.7, 0.5]} intensity={3.2} distance={3} decay={1.8} color="#F3EEFF" />
      <group position={[9.0, 0.92, 0.05]}>
        <mesh material={dark} position={[0, 0.01, 0]}><boxGeometry args={[0.5, 0.015, 0.36]} /></mesh>
        {Array.from({ length: 8 }, (_, i) => <mesh key={i} material={metal} position={[-0.18 + i * 0.05, 0.022, 0.05]}><boxGeometry args={[0.02, 0.01, 0.02]} /></mesh>)}
        <group position={[0.02, 0.04, 0.06]} rotation={[0, 0.5, 0.85]}>
          <mesh material={metal} position={[0, 0.1, 0]}><cylinderGeometry args={[0.004, 0.009, 0.1, 10]} /></mesh>
          <mesh material={dark} position={[0, 0.27, 0]}><cylinderGeometry args={[0.022, 0.018, 0.25, 16]} /></mesh>
        </group>
        <mesh material={tipM} position={[0.02, 0.035, 0.06]}><sphereGeometry args={[0.008, 10, 8]} /></mesh>
        <pointLight position={[0.02, 0.06, 0.06]} intensity={0.06 + 0.02 * Math.sin(f / 2)} distance={0.3} decay={2} color="#FFD9F0" />
      </group>
      {/* people: a builder at each station; a workshop group gathers */}
      <Mannequin id={4} pos={[-0.75, 0, -1.05]} heading={0.5} pose="type" poseAmt={0.7} turn={Math.sin(f / 40) * 0.3} />
      <Mannequin id={5} pos={[3.2, 0, -1.1]} heading={0.15} headTilt={0.25} />
      <Mannequin id={6} pos={[9.75, 0, -1.15]} heading={-0.55} headTilt={0.35} pose="type" poseAmt={0.6} />
      {people > 0.01 && (
        <>
          <Mannequin id={7} pos={[4.9, 0, -1.15 + (1 - people) * -0.6]} heading={-0.1} pose="point" poseAmt={people} />
          <Mannequin id={8} pos={[6.4, 0, -1.1 + (1 - people) * -0.6]} heading={-0.4} headTilt={0.15} />
          <Mannequin id={9} pos={[2.4, 0, 1.25]} heading={Math.PI - 0.4} scale={1.02} />
          <Mannequin id={10} pos={[5.6, 0, 1.3]} heading={Math.PI + 0.2} scale={0.98} />
        </>
      )}
    </>
  );
};

const WORDS = ["EXPLORE.", "EXPERIMENT.", "AUTOMATE.", "BUILD."];

const WordStep: React.FC = () => {
  const f = useCurrentFrame();
  const at = [0, L("s5_experiment"), L("s5_automate"), L("s5_build")];
  const end = SCENES.S5.durationInFrames;
  return (
    <>
      {WORDS.map((w, i) => {
        const a = at[i] + (i === 0 ? 6 : 0);
        const b = i < 3 ? at[i + 1] : end - 8;
        const inP = tween(f, a, a + 14, 0, 1, ease.typeIn);
        const outP = tween(f, b - 6, b + 4, 0, 1, ease.exit);
        if (f < a - 1 || f > b + 6) return null;
        return (
          <div key={w} style={{ position: "absolute", top: 380, width: "100%", textAlign: "center" }}>
            <div style={{ fontFamily: F.mono, fontSize: 26, letterSpacing: "0.3em", color: C.neon, opacity: inP * (1 - outP), marginBottom: 6 }}>
              0{i + 1} <span style={{ color: "rgba(245,243,255,0.4)" }}>/ 04</span>
            </div>
            <div style={{ overflow: "hidden", paddingBottom: 12 }}>
              <div
                style={{
                  fontFamily: F.display, fontWeight: 700, fontSize: 118, letterSpacing: "-0.02em", color: C.white,
                  transform: `translateY(${(1 - inP) * 100 - outP * 30}%)`, opacity: 1 - outP, filter: outP > 0 ? `blur(${outP * 8}px)` : undefined,
                }}
              >
                {w.slice(0, -1)}
                <span style={{ color: i === 3 ? C.magenta : C.neon }}>.</span>
              </div>
            </div>
          </div>
        );
      })}
    </>
  );
};

export const S5WhatWeDo: React.FC = () => {
  const f = useCurrentFrame();
  const end = SCENES.S5.durationInFrames;
  // one continuous camera move along the bench, then up and back to reveal the workshop
  const keys: CamKey[] = [
    { f: 0, pos: [0.25, 1.62, 1.95], at: [0.05, 1.22, 0], fov: 40 },
    { f: L("s5_ideas") - 8, pos: [0.45, 1.6, 1.85], at: [0.2, 1.22, 0], fov: 40, e: ease.linear },
    { f: L("s5_ideas") + 10, pos: [1.95, 1.6, 1.9], at: [1.9, 1.28, 0], fov: 40 },
    { f: L("s5_experiment") - 6, pos: [2.1, 1.58, 1.8], at: [1.95, 1.28, 0], fov: 40, e: ease.linear },
    { f: L("s5_experiment") + 10, pos: [3.95, 1.6, 1.9], at: [3.95, 1.20, 0], fov: 40 },
    { f: L("s5_ai") - 4, pos: [4.1, 1.58, 1.85], at: [4.05, 1.20, 0], fov: 40, e: ease.linear },
    { f: L("s5_ai") + 12, pos: [5.75, 1.55, 1.7], at: [5.7, 1.20, 0], fov: 40 },
    { f: L("s5_automate") - 4, pos: [5.85, 1.55, 1.65], at: [5.75, 1.20, 0], fov: 40, e: ease.linear },
    { f: L("s5_automate") + 10, pos: [7.7, 1.55, 1.6], at: [7.65, 1.18, 0], fov: 40 },
    { f: L("s5_build") - 4, pos: [7.8, 1.53, 1.55], at: [7.7, 1.18, 0], fov: 40, e: ease.linear },
    { f: L("s5_build") + 10, pos: [9.15, 1.42, 1.25], at: [9.02, 1.18, 0.05], fov: 38 },
    { f: L("s5_workshops") - 6, pos: [9.2, 1.4, 1.15], at: [9.02, 1.18, 0.05], fov: 38, e: ease.linear },
    { f: L("s5_workshops") + 26, pos: [6.6, 2.7, 5.6], at: [4.8, 1.0, -0.3], fov: 46, e: ease.heavyInOut },
    { f: end, pos: [5.6, 3.3, 7.2], at: [4.6, 1.0, -0.3], fov: 46, e: ease.linear },
  ];
  const c = camAt(f, keys);
  return (
    <AbsoluteFill style={{ background: C.void }}>
      <Stage cam={{ pos: c.pos, at: c.at, fov: c.fov }} exposure={1.05} env={0.35} fog={[C.void, 6, 18]}>
        <Lab f={f} />
      </Stage>
      <WordStep />
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
