// SCENE 5 — Two entire SUVs. A giant balance scale: two SUVs drop onto one pan, Bob's
// lifetime poop piles onto the other until the beam levels (3,740 kg vs 3,737.6 kg, mass vs
// mass). A car salesman tries his luck; Bob has something better; the salesman leaves.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, shakeAt } from "../components/three/Stage";
import { Toon, BOB, SALESMAN, FACES, mat } from "../components/three/Toon";
import { SUV, PoopPile, Ground, CityBlocks, Puffs, chromeMat } from "../components/three/props";
import { cues, useT, FACTS } from "../lib/timeline";
import { clamp, easeInOut, ramp } from "../lib/math";
import { Pin, PopText, Footnote } from "../components/overlay";
import { makeProjector } from "../lib/projection";

const C = cues("suvs");
const B = C.beat;
const ARM = 4; // half beam length

export const Suvs: React.FC = () => {
  const t = useT();
  const car1 = B("car1"), car2 = B("car2"), pileT = B("pile"), bal = B("balance"), salesIn = B("salesIn"), away = B("walkAway");
  const drop = (t0: number) => { const k = clamp((t - t0) / 0.55); return t < t0 + 0.55 ? 14 * (1 - k * k) : 0; };
  const landed1 = t > car1 + 0.55 ? 1 : 0, landed2 = t > car2 + 0.55 ? 1 : 0;
  const fill = easeInOut(clamp((t - pileT) / (bal - 0.2 - pileT)));
  const mL = (landed1 + landed2) * FACTS.assumptions.suvKg, mR = FACTS.fecesKg * fill;
  const target = Math.max(-0.28, Math.min(0.28, ((mL - mR) / (2 * FACTS.assumptions.suvKg)) * 0.28));
  const wob = [car1 + 0.55, car2 + 0.55, bal].reduce((a, h) => (t > h ? a + 0.05 * Math.exp(-(t - h) * 3) * Math.sin((t - h) * 11) : a), 0);
  const ang = target + wob; // + = left side down
  const shake = shakeAt(t, [car1 + 0.55, car2 + 0.55], 0.35, 5);
  const endY = (s: number) => 7 - s * Math.sin(ang) * ARM; // beam end height (s=-1 left, +1 right)
  const panY = (s: number) => endY(s) - 4.2;
  const two = t > salesIn + 0.1;
  const salesX = t < away ? 9 - easeInOut(clamp((t - salesIn) / 1.4)) * 7.6 : 1.4 + (t - away) * 3.2;
  let cam: Cam;
  if (!two) cam = { position: [13 - t * 0.35, 8.5 - t * 0.1, 24 - t * 0.3], lookAt: [0, 3.6, 0], fov: 42 };
  else cam = { position: [-0.4 + (t - salesIn) * 0.05, 2.6, 16.5], lookAt: [-0.4, 2.5, 3.5], fov: 42 };
  const proj = makeProjector(cam);
  const pl = proj([-ARM, panY(-1) + 2.6, 0]), pr = proj([ARM, panY(1) + 2.6, 0]);
  const salesTalk = C.mouth("salesman", t), bobTalk = C.mouth("bob", t);
  const walkingIn = t > salesIn && t < salesIn + 1.4, leaving = t > away;
  return (
    <AbsoluteFill>
      <Stage cam={cam} shake={shake} sky={{ top: "#3d7fe0", mid: "#bfe3ff", bot: "#d8cbb8" }} fog={{ color: "#cfe6fb", near: 40, far: 110 }}
        sun={{ position: [10, 18, 12], target: [0, 0, 0], intensity: 2.6, size: 14 }} hemi={{ sky: "#d6ebff", ground: "#9a8a70", intensity: 1.0 }}
        focus={two ? [-0.2, 2.4, 4.4] : null} bloom={0.12}>
        <Ground kind="concrete" rep={40} color="#d6d0c4" />
        <CityBlocks z={-50} count={12} spread={100} seed={9} />
        {/* the balance */}
        <mesh material={mat("#455a64", 0.4, 0.7)} position={[0, 3.5, 0]} scale={[0.5, 7, 0.5]} castShadow><cylinderGeometry args={[1, 1.3, 1, 16]} /></mesh>
        <mesh material={mat("#37474f", 0.5, 0.6)} position={[0, 0.2, 0]} scale={[2.2, 0.4, 2.2]} castShadow receiveShadow><cylinderGeometry args={[1, 1.2, 1, 24]} /></mesh>
        <group position={[0, 7, 0]} rotation={[0, 0, ang]}>
          <mesh material={mat("#ffb300", 0.35, 0.6)} scale={[ARM * 2 + 0.6, 0.45, 0.6]} castShadow><boxGeometry /></mesh>
          <mesh material={mat("#ffb300", 0.35, 0.6)} position={[0, 0.9, 0]} rotation={[0, 0, Math.PI]} scale={[0.3, 1.4, 0.3]}><coneGeometry args={[1, 1, 4]} /></mesh>
        </group>
        <mesh material={mat("#e53935", 0.4, 0.5)} position={[0, 7, 0.35]} rotation={[Math.PI / 2, 0, 0]} scale={0.4}><cylinderGeometry args={[1, 1, 0.4, 20]} /></mesh>
        {[-1, 1].map((s) => (
          <group key={s} position={[s * ARM * Math.cos(ang), 0, 0]}>
            {[-1, 1].map((q) => <mesh key={q} material={chromeMat()} position={[q * 1.3, (endY(s) + panY(s)) / 2, 0]} rotation={[0, 0, -q * 0.36]} scale={[0.06, 4.4, 0.06]}><cylinderGeometry args={[1, 1, 1, 6]} /></mesh>)}
            <mesh material={mat("#78909c", 0.35, 0.8)} position={[0, panY(s), 0]} scale={[2.6, 0.3, 2.6]} castShadow receiveShadow><cylinderGeometry args={[1, 0.9, 1, 32]} /></mesh>
          </group>
        ))}
        <group position={[-ARM * Math.cos(ang), panY(-1) + 0.15, 0]}>
          <SUV position={[-0.75, drop(car1), 0]} scale={0.55} color="#2e7d32" />
          {t > car2 - 0.05 ? <SUV position={[0.75, drop(car2), 0]} scale={0.55} color="#1565c0" /> : null}
        </group>
        <PoopPile position={[ARM * Math.cos(ang), panY(1) + 0.15, 0]} count={380} radius={2.1} height={2.4} fill={fill} size={0.5} seed={8} />
        <Puffs t={t} t0={car1 + 0.55} origin={[-ARM, panY(-1) + 0.4, 0]} count={8} spread={3} rise={1} size={1.4} life={1} color="#e0d6c8" />
        <Puffs t={t} t0={car2 + 0.55} origin={[-ARM, panY(-1) + 0.4, 0]} count={8} spread={3} rise={1} size={1.4} life={1} color="#e0d6c8" />
        {/* Bob and the salesman */}
        <Toon look={BOB("adult")} t={t} seed={31} position={[-2.0, 0, 4.4]} rotation={two ? 0.45 : 0.2}
          face={{ ...(t > away ? FACES.proud : FACES.proud), open: bobTalk }}
          pose={{ armL: [0.2, 0.15, 0.4], armR: t > B("salesIn") + 3.6 && t < away + 0.8 ? [-1.5, -0.9, 0.2] : [-0.3, 0.6, 1.5], head: [two ? 0.35 : 0, 0.05, 0] }} />
        {two ? (
          <Toon look={SALESMAN} t={t} seed={32} position={[salesX, 0, 4.4]} rotation={leaving ? Math.PI / 2 : walkingIn ? -Math.PI / 2 : -0.5}
            face={{ ...(t > C.line("v3").end ? FACES.meh : FACES.grin), open: salesTalk }}
            pose={{ walk: t * 1.5, stride: walkingIn || leaving ? 1 : 0, armR: t > C.line("v2").start - 0.1 && t < C.line("v2").end + 0.3 ? [-1.3, -0.4, 0.3] : [0, 0.1, 0.3], armL: [-0.2, 0.1, 0.8] }} />
        ) : null}
      </Stage>
      {!two ? <Pin t={t} at={car2 + 0.6} until={salesIn} x={pl.x} y={pl.y} dy={-110} dx={0} size={38}>2 × 1,870 kg = 3,740 kg</Pin> : null}
      {!two ? <Pin t={t} at={pileT + 0.6} until={salesIn} x={pr.x} y={pr.y} dy={-200} dx={-40} size={38} color="#c8a27a">{(FACTS.fecesKg * fill).toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })} kg</Pin> : null}
      <PopText t={t} at={bal} until={salesIn + 0.2} y={330} size={84} color="#69f0ae">≈ BALANCED</PopText>
      <Footnote t={t} at={1.0} until={salesIn + 0.2} y={1215}>Mass vs mass · assumed SUV: 1,870 kg each</Footnote>
      <PopText t={t} at={B("rimshot")} y={430} size={70} color="#fff" rot={-6}>*BA-DUM-TSS*</PopText>
    </AbsoluteFill>
  );
};
