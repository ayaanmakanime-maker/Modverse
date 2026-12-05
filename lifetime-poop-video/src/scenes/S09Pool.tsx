// SCENE 9 — The pool. An empty 8 m × 5 m pool is measured out in 3D, then fills with golden
// liquid to about 1.02 m (8 × 5 × 1.022 = 40.88 m³ = 40,880 L, volume vs volume). Bob steps
// onto the diving board with a duck ring, notices what he is about to jump into, and a
// lifeguard sprints in: "Absolutely not." Big warning sign.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, camPath } from "../components/three/Stage";
import { Toon, BOB, LIFEGUARD, FACES, mat } from "../components/three/Toon";
import { Ground, Sign, Duck, PalmTree, peeMat, PEE, chromeMat } from "../components/three/props";
import { cues, useT, FACTS } from "../lib/timeline";
import { clamp, easeInOut } from "../lib/math";
import { Warning, Equation, Y, Footnote } from "../components/overlay";

const C = cues("pool");
const B = C.beat;
const L = 8, Wd = 5, DECK = 1.1;
const DEPTH = FACTS.poolDepthM; // 1.022

/** Yellow dimension arrow with end ticks and a label, grown by k (0..1). */
const Dim: React.FC<{ from: [number, number, number]; to: [number, number, number]; k: number; label: string; labelAt: [number, number, number]; rotY?: number }> = ({ from, to, k, label, labelAt, rotY = 0 }) => {
  if (k <= 0) return null;
  const mid: [number, number, number] = [(from[0] + to[0]) / 2, (from[1] + to[1]) / 2, (from[2] + to[2]) / 2];
  const d = [to[0] - from[0], to[1] - from[1], to[2] - from[2]];
  const len = Math.hypot(d[0], d[1], d[2]);
  const axis = Math.abs(d[1]) > 0.5 ? "y" : Math.abs(d[0]) > 0.5 ? "x" : "z";
  const scale: [number, number, number] = axis === "x" ? [len * k, 0.09, 0.09] : axis === "y" ? [0.09, len * k, 0.09] : [0.09, 0.09, len * k];
  const tick: [number, number, number] = axis === "y" ? [0.5, 0.06, 0.06] : axis === "x" ? [0.06, 0.06, 0.5] : [0.5, 0.06, 0.06];
  const m = mat("#ffd43b", 0.4, 0, { emissive: "#ffb300", emissiveIntensity: 0.35 });
  return (
    <group>
      <mesh material={m} position={mid} scale={scale}><boxGeometry /></mesh>
      {k > 0.95 ? [from, to].map((p, i) => <mesh key={i} material={m} position={p} scale={tick}><boxGeometry /></mesh>) : null}
      {k > 0.6 ? <Sign lines={[label]} w={2.6} h={1.0} bg="#ffd43b" fg="#1b0f08" border="#1b0f08" position={labelAt} rotation={[0, rotY, 0]} scale={Math.min(1, (k - 0.6) / 0.4)} /> : null}
    </group>
  );
};

export const Pool: React.FC = () => {
  const t = useT();
  const len = B("len"), wid = B("wid"), dep = B("dep"), fillT = B("fill"), bobT = B("bob"), notice = B("notice"), horror = B("horror"), run = B("run"), warn = B("warning");
  const fill = easeInOut(clamp((t - fillT) / 1.0));
  const level = 0.04 + fill * (DEPTH - 0.04);
  const guardTalk = C.mouth("lifeguard", t);
  const onBoard = t > bobT - 0.15;
  const keys: [number, Cam][] = [
    [0, { position: [5.5, 15, 19], lookAt: [0, 0.4, -0.5], fov: 46 }],
    [len, { position: [5, 14, 18], lookAt: [0, 0.4, -0.5], fov: 46 }],
    [dep - 0.2, { position: [4.5, 10, 15], lookAt: [0, 0.4, 0], fov: 46 }],
    [bobT - 0.16, { position: [4, 8.5, 14], lookAt: [0, 0.6, 0], fov: 46 }],
  ];
  let cam: Cam = camPath(t, keys);
  if (onBoard) {
    if (t < horror) cam = { position: [2.2 - (t - bobT) * 0.1, 2.9, -2.4], lookAt: [0, 2.3, 3.8], fov: 44 };
    else if (t < run) { const z = easeInOut(clamp((t - horror) / 0.25)); cam = { position: [1.4, 3.2, -1.6 + z * 1.2], lookAt: [0, 3.45, 3.8], fov: 44 - z * 10 }; }
    else { const k = easeInOut(clamp((t - warn) / 1.4)); cam = { position: [3.0 + k * 3, 3.0 + k * 4, -3.4 - k * 5], lookAt: [0.6, 2.2 - k * 0.6, 3.6 - k * 2], fov: 46 }; }
  }
  const guardX = t < run ? 14 : Math.max(1.5, 14 - (t - run) * 22);
  const guardHere = t > run && guardX <= 1.6;
  const bobFace = t > horror ? FACES.horror : t > notice ? FACES.worried : FACES.grin;
  const bobLook = { ...BOB("adult"), shirt: "#f2c29b", pants: "#e53935" };
  const armsUp = t > horror && t < run + 0.3;
  return (
    <AbsoluteFill>
      <Stage cam={cam} sky={{ top: "#2f7fe6", mid: "#bfe8ff", bot: "#f2e6c8" }} fog={{ color: "#dff1ff", near: 40, far: 120 }}
        sun={{ position: [9, 18, 10], target: [0, 0, 0], intensity: 2.6, size: 14 }} hemi={{ sky: "#d6ebff", ground: "#9a8a6a", intensity: 0.9 }} exposure={0.92}
        focus={onBoard && t < warn ? [0, 2.6, 3.8] : null} bloom={0.08}>
        <Ground kind="grass" rep={40} />
        {/* raised deck with an 8 x 5 m hole */}
        {[
          [0, -L / 2 - 6, 30, 12], [0, L / 2 + 6, 30, 12], [-Wd / 2 - 6, 0, 12, L], [Wd / 2 + 6, 0, 12, L],
        ].map(([x, z, w, d], i) => <mesh key={i} material={mat("#d2bf9c", 0.85)} position={[x, DECK / 2, z]} scale={[w, DECK, d]} receiveShadow castShadow><boxGeometry /></mesh>)}
        {/* tiled walls & floor */}
        <mesh material={mat("#2f9fd0", 0.3)} position={[0, 0.03, 0]} scale={[Wd, 0.06, L]} receiveShadow><boxGeometry /></mesh>
        {[-1, 1].map((s) => <mesh key={`x${s}`} material={mat("#45b0da", 0.3)} position={[s * (Wd / 2 - 0.03), DECK / 2, 0]} scale={[0.06, DECK, L]} receiveShadow><boxGeometry /></mesh>)}
        {[-1, 1].map((s) => <mesh key={`z${s}`} material={mat("#45b0da", 0.3)} position={[0, DECK / 2, s * (L / 2 - 0.03)]} scale={[Wd, DECK, 0.06]} receiveShadow><boxGeometry /></mesh>)}
        {[-1, 1].map((s) => <mesh key={`r${s}`} material={mat("#ffffff", 0.5)} position={[s * (Wd / 2 + 0.15), DECK + 0.04, 0]} scale={[0.3, 0.08, L + 0.6]} castShadow><boxGeometry /></mesh>)}
        {[-1, 1].map((s) => <mesh key={`q${s}`} material={mat("#ffffff", 0.5)} position={[0, DECK + 0.04, s * (L / 2 + 0.15)]} scale={[Wd, 0.08, 0.3]} castShadow><boxGeometry /></mesh>)}
        {/* the liquid */}
        {fill > 0 ? (
          <>
            <mesh material={peeMat()} position={[0, 0.06 + level / 2, 0]} scale={[Wd - 0.1, level, L - 0.1]}><boxGeometry /></mesh>
            <mesh position={[0, 0.07 + level, 0]} rotation={[-Math.PI / 2, 0, 0]}>
              <planeGeometry args={[Wd - 0.1, L - 0.1]} />
              <meshPhysicalMaterial color="#ffe066" roughness={0.05} clearcoat={1} transparent opacity={0.75} emissive="#e0a000" emissiveIntensity={0.25 + 0.05 * Math.sin(t * 4)} />
            </mesh>
          </>
        ) : null}
        {/* measurements */}
        <Dim from={[-Wd / 2 - 0.8, DECK + 0.15, -L / 2]} to={[-Wd / 2 - 0.8, DECK + 0.15, L / 2]} k={clamp((t - len) / 0.5)} label="8 m" labelAt={[-Wd / 2 + 0.2, DECK + 1.3, 0.6]} rotY={0.28} />
        <Dim from={[-Wd / 2, DECK + 0.15, -L / 2 - 0.8]} to={[Wd / 2, DECK + 0.15, -L / 2 - 0.8]} k={clamp((t - wid) / 0.5)} label="5 m" labelAt={[0.6, DECK + 0.8, -L / 2 - 1.4]} rotY={0.28} />
        <Dim from={[Wd / 2 - 0.25, 0.06, L / 2 - 0.25]} to={[Wd / 2 - 0.25, 0.06 + DEPTH, L / 2 - 0.25]} k={clamp((t - dep) / 0.4)} label="≈ 1.02 m" labelAt={[Wd / 2 + 0.2, DECK + 1.7, L / 2 + 0.3]} rotY={0.28} />
        {/* diving board */}
        <mesh material={mat("#90a4ae", 0.4, 0.6)} position={[0, DECK + 0.3, L / 2 + 1.6]} scale={[0.9, 0.6, 1.2]} castShadow><boxGeometry /></mesh>
        <mesh material={mat("#1e88e5", 0.4, 0, { clearcoat: 0.6 })} position={[0, DECK + 0.65, L / 2 + 0.6]} scale={[0.75, 0.1, 3.2]} castShadow><boxGeometry /></mesh>
        {/* ladder rails */}
        {[-0.35, 0.35].map((x) => <mesh key={x} material={chromeMat()} position={[-Wd / 2 + 0.6 + x, DECK + 0.5, -L / 2 + 0.25]} scale={[0.05, 1.0, 0.05]}><cylinderGeometry args={[1, 1, 1, 8]} /></mesh>)}
        <Sign lines={["POOL CLOSED", "FOREVER"]} w={2.8} h={1.2} bg="#ffffff" fg="#c62828" border="#c62828" position={[-4.2, DECK + 1.5, -L / 2 - 0.8]} rotation={[0, 0.4, 0]} />
        <mesh material={mat("#8d6e63", 0.8)} position={[-4.2, DECK + 0.6, -L / 2 - 0.85]} scale={[0.08, 1.2, 0.08]}><boxGeometry /></mesh>
        <PalmTree position={[-6.5, DECK, 3]} t={t} seed={1} scale={1.1} />
        <PalmTree position={[6.5, DECK, -4]} t={t} seed={3} />
        <PalmTree position={[-5.5, DECK, -9]} t={t} seed={5} scale={1.2} />
        {/* Bob on the board with a duck ring */}
        {onBoard ? (
          <group position={[0, DECK + 0.7, L / 2 - 0.25]}>
            <Toon look={bobLook} t={t} seed={91} rotation={Math.PI}
              face={bobFace}
              pose={{ head: [0, t > notice && t < horror ? 0.45 : 0, 0], armL: armsUp ? [-2.9, 0.4, 0.2] : [-0.3, 0.6, 1.2], armR: armsUp ? [-2.9, 0.4, 0.2] : [-0.3, 0.6, 1.2], squash: t > horror && t < horror + 0.3 ? 1.12 : 1, hop: t > bobT && t < notice ? Math.abs(Math.sin((t - bobT) * 4)) * 0.12 : 0 }} />
            <Duck position={[0, 0.9, 0]} rotation={[0, Math.PI, 0]} scale={0.78} />
          </group>
        ) : null}
        {/* the lifeguard */}
        {t > run ? (
          <Toon look={LIFEGUARD} t={t} seed={92} position={[guardX, DECK, L / 2 + 0.8]} rotation={guardHere ? Math.PI + 0.25 : -Math.PI / 2}
            face={{ ...FACES.stern, open: guardTalk }}
            pose={guardHere ? { armL: [-1.25, -0.55, 1.5], armR: [-1.25, -0.55, 1.5] } : { walk: t * 2.6, stride: 1.3, lean: 0.3, armL: [-0.8, 0.2, 0.6], armR: [-0.8, 0.2, 0.6] }} />
        ) : null}
      </Stage>
      <Equation t={t} y={200} until={bobT} size={54} rows={[
        { at: dep + 0.3, text: <><Y>8</Y> × <Y>5</Y> × <Y>1.022</Y> m = 40.88 m³</> },
        { at: fillT + 0.3, text: <>= <Y>40,880 L</Y></>, big: true },
      ]} />
      <Footnote t={t} at={dep + 0.4} until={bobT} y={1215}>Volume vs volume · 1 m³ = 1,000 L</Footnote>
      <Warning t={t} at={warn} y={210} title="DO NOT ATTEMPT" sub="NOT APPROVED BY ANYONE, ANYWHERE." />
    </AbsoluteFill>
  );
};
