import React, { useMemo } from "react";
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../engine/motion/easing";
import { clamp, lerp, tween } from "../engine/motion/interp";
import { C, SCENES, mark } from "./brand";
import { Flash, Grain, Hud, Title, Vignette } from "./kit";
import { PcbMacro } from "./S1S2_Room";
import { CamKey, Car, DetectBox, Mannequin, RobotArm, Stage, V3, camAt, mat } from "./three";

const S = SCENES.S3.from;
const L = (k: string) => mark(k) - S;

/* ------------------------------ factory line ------------------------------ */

/** One pick-and-place cycle (period frames). Returns joint angles + whether a part is held. */
function pickPlace(t: number, period: number, seed: number) {
  const u = ((t + seed * 17) % period + period) % period / period;
  const k = (a: number, b: number) => clamp((u - a) / (b - a));
  const e = ease.heavyInOut;
  // reach down to the belt, grip, lift, swing 100°, lower, release, return
  const down = e(k(0.0, 0.18)) * (1 - e(k(0.28, 0.42))) + e(k(0.58, 0.7)) * (1 - e(k(0.78, 0.92)));
  const swing = e(k(0.36, 0.6)) * (1 - e(k(0.86, 1.0)));
  const grip = k(0.18, 0.24) * (1 - k(0.7, 0.76));
  return {
    yaw: lerp(0, 1.75, swing) + Math.sin(seed) * 0.1,
    shoulder: lerp(0.35, 0.95, down),
    elbow: lerp(1.15, 1.25, down),
    wrist: lerp(1.0, 0.9, down),
    grip,
    held: u > 0.22 && u < 0.72,
  };
}

export const Factory: React.FC<{ f: number; cam: CamKey[]; arms?: number; spacing?: number; heroGlow?: number; hero?: boolean; offsetZ?: number }> = ({ f, cam, arms = 6, spacing = 2.6, heroGlow = 0, hero = false, offsetZ = 0 }) => {
  const c = camAt(f, cam);
  const belt = useMemo(() => new THREE.MeshStandardMaterial({ color: "#16102A", roughness: 0.6, metalness: 0.3 }), []);
  const rail = useMemo(mat.metal, []);
  const floor = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#0F0A20", roughness: 0.35, metalness: 0.2, clearcoat: 0.5 }), []);
  const crate = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#7B5CC8", roughness: 0.35, clearcoat: 0.6 }), []);
  const strip = useMemo(() => mat.glow("#5B3FB0", 0.7), []);
  const lane = useMemo(() => mat.glow(C.neon, 1.4), []);
  const held = useMemo(() => mat.glow(C.neon, 1.0 + heroGlow * 0.4), [heroGlow]);
  const beltShift = (f * 0.035) % 0.6;
  return (
    <Stage cam={{ pos: c.pos, at: c.at, fov: c.fov }} exposure={1.05} env={0.4} fog={[C.void, 6, 22]}>
      <hemisphereLight args={[C.violet, "#05030C", 0.45]} />
      <directionalLight position={[4, 8, 6]} intensity={1.8} color="#F1ECFF" />
      <directionalLight position={[-6, 3, -6]} intensity={2.4} color={C.neon} />
      <mesh material={floor} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -4]}><planeGeometry args={[40, 40]} /></mesh>
      {hero && (
        <group>
          <RobotArm pos={[0, 0, 0]} yaw={0.15 + Math.sin(f / 30) * 0.12} shoulder={0.3} elbow={1.0 + Math.sin(f / 22) * 0.05} wrist={0.62} roll={f / 40} grip={0.85} ledOn={1}>
            <mesh material={held} position={[0, 0.07, 0]} rotation={[0.3, f / 25, 0.2]}><boxGeometry args={[0.13, 0.13, 0.13]} /></mesh>
            <pointLight color={C.neon} intensity={1.4} distance={1.5} decay={2} />
          </RobotArm>
          <pointLight position={[1.5, 2.2, 2.5]} intensity={6} distance={6} decay={2} color="#F1ECFF" />
        </group>
      )}
      <group position={hero ? [3.2, 0, -2.5] : [0, 0, 0]}>
      {/* conveyor along -z */}
      <mesh material={belt} position={[1.25, 0.42, -arms * spacing * 0.5 + 2]}><boxGeometry args={[0.9, 0.08, arms * spacing + 8]} /></mesh>
      <mesh material={rail} position={[0.78, 0.47, -arms * spacing * 0.5 + 2]}><boxGeometry args={[0.04, 0.06, arms * spacing + 8]} /></mesh>
      <mesh material={rail} position={[1.72, 0.47, -arms * spacing * 0.5 + 2]}><boxGeometry args={[0.04, 0.06, arms * spacing + 8]} /></mesh>
      {Array.from({ length: Math.ceil((arms * spacing + 8) / 0.6) }, (_, i) => (
        <mesh key={i} material={rail} position={[1.25, 0.465, 4 - i * 0.6 + beltShift]}><boxGeometry args={[0.86, 0.008, 0.02]} /></mesh>
      ))}
      {Array.from({ length: arms * 2 }, (_, i) => (
        <mesh key={`c${i}`} material={crate} position={[1.25, 0.58, 3 - i * spacing * 0.5 + ((f * 0.035) % (spacing * 0.5))]}><boxGeometry args={[0.32, 0.24, 0.32]} /></mesh>
      ))}
      {/* safety lane + overhead light strips */}
      <mesh material={lane} position={[-1.1, 0.002, -arms * spacing * 0.5 + 2]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.04, arms * spacing + 8]} /></mesh>
      {Array.from({ length: arms + 2 }, (_, i) => (
        <mesh key={`l${i}`} material={strip} position={[0.4, 5.4, 2 - i * spacing]}><boxGeometry args={[2.4, 0.04, 0.08]} /></mesh>
      ))}
      {Array.from({ length: arms }, (_, i) => {
        const pp = pickPlace(f, 60, i);
        return (
          <group key={`a${i}`} position={[0, 0, offsetZ]}>
            <RobotArm pos={[0, 0, -i * spacing]} yaw={pp.yaw - Math.PI / 2 + Math.PI} shoulder={pp.shoulder} elbow={pp.elbow} wrist={pp.wrist} grip={pp.grip} ledOn={i === 0 ? 1 : 0.6}>
              {pp.held && <mesh material={i === 0 ? held : crate} position={[0, 0.06, 0]}><boxGeometry args={[0.2, 0.15, 0.2]} /></mesh>}
            </RobotArm>
            <mesh material={belt} position={[-1.4, 0.3, -i * spacing]}><boxGeometry args={[0.8, 0.6, 0.8]} /></mesh>
          </group>
        );
      })}
      </group>
    </Stage>
  );
};

/* ------------------------------ autonomous car ------------------------------ */

const Vehicle: React.FC<{ f: number }> = ({ f }) => {
  const lf = f - L("s3_vehicle");
  const cam = camAt(lf, [
    { f: 0, pos: [-0.9, 4.6, -9.5], at: [0.4, 0, 11], fov: 42 },
    { f: 40, pos: [-0.7, 4.2, -8.6], at: [0.4, 0, 11], fov: 42, e: ease.linear },
  ]);
  const road = useMemo(() => new THREE.MeshStandardMaterial({ color: "#0D0A18", roughness: 0.55, metalness: 0.1 }), []);
  const dash = useMemo(() => mat.glow("#E7E1FF", 1.2), []);
  const bld = useMemo(() => new THREE.MeshStandardMaterial({ color: "#120B26", roughness: 0.8 }), []);
  const win = useMemo(() => mat.glow(C.violet, 1.3), []);
  const speed = 0.32;
  const off = -((f * speed) % 4);
  const rings = [0, 1, 2].map((i) => ((lf + i * 12) % 36) / 36);
  return (
    <Stage cam={{ pos: cam.pos, at: cam.at, fov: cam.fov }} exposure={1.0} env={0.35} fog={[C.void, 10, 46]}>
      <hemisphereLight args={[C.violet, "#05030C", 0.4]} />
      <directionalLight position={[-5, 6, 8]} intensity={1.4} color="#ECE6FF" />
      <directionalLight position={[6, 3, 14]} intensity={1.2} color={C.neon} />
      <directionalLight position={[-3, 5, -8]} intensity={1.4} color="#DCD3FF" />
      <mesh material={road} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 15]}><planeGeometry args={[16, 90]} /></mesh>
      {Array.from({ length: 22 }, (_, i) => (
        <mesh key={i} material={dash} position={[-1.8, 0.005, 40 - i * 4 + off]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.12, 1.8]} /></mesh>
      ))}
      {Array.from({ length: 22 }, (_, i) => (
        <mesh key={`e${i}`} material={dash} position={[1.8, 0.005, 40 - i * 4 + off]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.12, 1.8]} /></mesh>
      ))}
      {Array.from({ length: 14 }, (_, i) => {
        const side = i % 2 ? 1 : -1;
        const z = 40 - Math.floor(i / 2) * 9 - ((f * speed) % 9);
        const h = 6 + ((i * 37) % 9);
        return (
          <group key={`b${i}`} position={[side * (8 + (i % 3)), h / 2, z - 10]}>
            <mesh material={bld}><boxGeometry args={[4, h, 6]} /></mesh>
            {Array.from({ length: 5 }, (_, j) => (
              <mesh key={j} material={win} position={[-side * 2.01, -h / 2 + 1.5 + j * 1.2, ((j * 13 + i * 7) % 5) - 2]} rotation={[0, side * Math.PI / 2 * -1, 0]}><planeGeometry args={[0.9, 0.3]} /></mesh>
            ))}
          </group>
        );
      })}
      <Car pos={[0, 0, 0]} heading={0} wheelSpin={f * 0.9} lidar={f / 30} />
      {rings.map((r, i) => (
        <mesh key={`r${i}`} position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={1 + r * 9}>
          <ringGeometry args={[0.98, 1.0, 96]} />
          <meshBasicMaterial color={new THREE.Color(C.neon).multiplyScalar(2)} transparent opacity={(1 - r) * 0.7} toneMapped={false} side={THREE.DoubleSide} depthWrite={false} />
        </mesh>
      ))}
      {/* what the car perceives */}
      <Mannequin id={2} pos={[3.4 - lf * 0.035, 0, 12]} heading={-Math.PI / 2} phase={lf * 0.3} walk={1} />
      <DetectBox pos={[3.4 - lf * 0.035, 0.95, 12]} size={[0.8, 1.9, 0.7]} label="PEDESTRIAN 0.97" p={tween(lf, 4, 12, 0, 1, ease.quintOut)} />
      <Car pos={[-3.6, 0, 20]} heading={0} wheelSpin={f} body="#8E7BC9" />
      <DetectBox pos={[-3.6, 0.8, 20]} size={[2.3, 1.7, 4.8]} label="VEHICLE 0.94" p={tween(lf, 9, 17, 0, 1, ease.quintOut)} color={C.magenta} />
      <DetectBox pos={[3.0, 0.5, 24]} size={[0.5, 1.0, 0.5]} label="SIGN 0.91" p={tween(lf, 14, 22, 0, 1, ease.quintOut)} />
      <mesh position={[3.0, 0.5, 24]}><cylinderGeometry args={[0.05, 0.05, 1, 8]} /><meshStandardMaterial color="#B9B3D2" /></mesh>
    </Stage>
  );
};

/* ---------------------------------- scene ---------------------------------- */

export const S3Automation: React.FC = () => {
  const f = useCurrentFrame();
  const fac = L("s3_factory"), veh = L("s3_vehicle"), rob = L("s3_robots"), det = L("s3_detect");
  const end = SCENES.S3.durationInFrames;
  const facCam: CamKey[] = [
    { f: fac, pos: [-2.4, 1.2, 3.6], at: [0.6, 0.9, -6], fov: 50 },
    { f: veh, pos: [-2.0, 1.35, 1.2], at: [0.8, 0.9, -8], fov: 50, e: ease.linear },
  ];
  const robCam: CamKey[] = [
    { f: rob, pos: [-1.5, 1.9, 2.7], at: [0.15, 1.3, 0.9], fov: 40 },
    { f: end, pos: [-1.2, 1.75, 2.3], at: [0.15, 1.3, 0.9], fov: 40, e: ease.linear },
  ];
  const blur = tween(f, det - 2, det + 10, 0, 1, ease.quadInOut);
  const words = [L("s3_detect"), L("s3_decide"), L("s3_execute")];
  return (
    <AbsoluteFill style={{ background: C.void }}>
      <Sequence durationInFrames={fac}>
        <PcbMacro variant="chip" />
        <Hud text="SAME INTELLIGENCE · ANY SCALE" x={0} y={420} at={L("s3_chip")} align="center" size={28} />
      </Sequence>
      <Sequence from={fac} durationInFrames={veh - fac}>
        <Factory f={f} cam={facCam} />
        <Hud text="AUTOMATED MANUFACTURING" x={0} y={420} at={4} align="center" size={28} />
      </Sequence>
      <Sequence from={veh} durationInFrames={rob - veh}>
        <Vehicle f={f} />
        <Hud text="AUTONOMOUS VEHICLES" x={0} y={420} at={4} align="center" size={28} />
      </Sequence>
      <Sequence from={rob}>
        <AbsoluteFill style={{ filter: `blur(${blur * 9}px) brightness(${1 - blur * 0.45})`, transform: `scale(${1 + blur * 0.04})` }}>
          <Factory f={f} cam={robCam} arms={4} heroGlow={1} hero offsetZ={-3} />
        </AbsoluteFill>
        <Hud text="ROBOTICS" x={0} y={420} at={4} align="center" on={1 - blur} size={28} />
      </Sequence>
      <Title
        lines={[[{ t: "DETECT.", c: C.neon }], [{ t: "DECIDE." }], [{ t: "EXECUTE.", c: C.magenta }]]}
        at={words[0]}
        wordAt={words}
        size={132}
        lineHeight={1.0}
        y={600}
        dur={10}
      />
      <Flash at={words[2]} peak={0.28} color={C.magenta} />
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
