// SCENE 4 — The lifetime poop calculation. The equation builds step by step while Bob ages
// from baby to 80, the warehouse behind him fills, the walls are pushed out, the camera keeps
// pulling back to reveal a poop mountain, the counter hits 3,737.6 kg, confetti, and Bob
// receives the "Employee of the Century" award.
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam } from "../components/three/Stage";
import { Toon, BOB, BobAge, FACES, WORKER, mat } from "../components/three/Toon";
import { PoopPile, Ground, Conveyor, Instanced, compose, poopGeometry, poopMat, Confetti, Puffs, Trophy, Sign } from "../components/three/props";
import { cues, useT, FACTS } from "../lib/timeline";
import { clamp, easeInOut, ramp } from "../lib/math";
import { Equation, Y, Counter, Card, Footnote, Pin, PopText } from "../components/overlay";
import { makeProjector } from "../lib/projection";
import { DISPLAY, SANS } from "../lib/fonts";

const C = cues("lifetime");
const B = C.beat;
const AGES: [number, BobAge, number][] = [[0, "baby", 0], [0.95, "kid", 8], [1.94, "teen", 16], [2.9, "adult", 35], [4.1, "old", 80]];

export const Lifetime: React.FC = () => {
  const t = useT();
  const total = B("total"), award = B("award");
  const fill = Math.pow(clamp((t - 0.3) / (total - 0.3)), 1.25);
  const stage = AGES.filter((a) => t >= a[0]).pop()!;
  const age = Math.round(80 * easeInOut(clamp((t - 0.3) / 4.0)));
  // camera pulls back in steps on the zoom beats, then returns to Bob for the award
  const steps = [B("zoom1"), B("zoom2"), B("zoom3"), total - 1.2];
  const pull = steps.reduce((a, s) => a + easeInOut(clamp((t - s) / 0.7)), 0) / steps.length;
  const back = easeInOut(clamp((t - (award - 0.9)) / 1.0));
  const far: Cam = { position: [0, 2.2 + pull * 9, 7.5 + pull * 26], lookAt: [0, 1.9 + pull * 4, 1 - pull * 4], fov: 40 + pull * 6 };
  const near: Cam = { position: [1.0, 3.0, 11.5], lookAt: [0, 2.6, 2.4], fov: 40 };
  const L = (a: number, b: number) => a + (b - a) * back;
  const cam: Cam = { position: [L(far.position[0], near.position[0]), L(far.position[1], near.position[1]), L(far.position[2], near.position[2])], lookAt: [L(far.lookAt[0], near.lookAt[0]), L(far.lookAt[1], near.lookAt[1]), L(far.lookAt[2], near.lookAt[2])], fov: L(far.fov!, near.fov!) };
  const proj = makeProjector(cam);
  const wallX = 9 + easeInOut(clamp((t - B("zoom2")) / 0.6)) * 5 + easeInOut(clamp((t - B("zoom3") - 0.6) / 0.6)) * 6;
  const beltT = t * (1.5 + fill * 6);
  const falling = useMemo(() => Array.from({ length: 12 }, (_, i) => ({ x: [-3, 0, 3][i % 3], ph: i / 12 })), []);
  const head = proj([0, stage[1] === "baby" ? 1.6 : stage[1] === "kid" ? 2.3 : 2.9, 2.5]);
  const holding = t > award - 0.2;
  return (
    <AbsoluteFill>
      <Stage cam={cam} background="#33414e" fog={{ color: "#4a5b6a", near: 30, far: 95 }}
        sun={{ position: [8, 30, 14], target: [0, 0, -3], intensity: 2.3, size: 26, color: "#fff4e0" }}
        hemi={{ sky: "#dfe9f5", ground: "#6d5a4a", intensity: 1.0 }} ambient={0.25} focus={back > 0.5 ? [0, 2, 2.4] : null} bloom={0.15}>
        <Ground kind="concrete" rep={30} size={140} color="#c8c2b8" />
        <mesh position={[0, 9, -16]} receiveShadow><planeGeometry args={[80, 18]} /><meshStandardMaterial color="#7f95a6" roughness={0.8} /></mesh>
        {[-1, 1].map((s) => (
          <group key={s} position={[s * wallX, 0, -2]}>
            <mesh material={mat("#8fa3b3", 0.8)} position={[0, 8, 0]} scale={[0.6, 16, 28]} castShadow receiveShadow><boxGeometry /></mesh>
            {Array.from({ length: 9 }, (_, i) => <mesh key={i} material={mat("#ffca28", 0.5, 0.3)} position={[-s * 0.35, 8, -13 + i * 3.2]} scale={[0.1, 16, 0.25]}><boxGeometry /></mesh>)}
          </group>
        ))}
        <PoopPile position={[0, 0, -7.5]} count={1800} radius={7.4} height={10} fill={fill} size={1.15} />
        {/* poops raining from chutes, faster and faster */}
        {[-3, 0, 3].map((x) => <mesh key={x} material={mat("#546e7a", 0.5, 0.6)} position={[x, 17, -7.5]} scale={[1.2, 2, 1.2]}><cylinderGeometry args={[1, 0.8, 1, 16]} /></mesh>)}
        <Instanced geometry={poopGeometry()} material={poopMat()} count={falling.length} deps={[Math.round(t * 60)]} at={(i, m) => {
          const f = falling[i], k = ((t * (0.8 + fill * 1.6) + f.ph) % 1);
          compose(m, [f.x + Math.sin(i) * 0.6, 16 - k * (16 - fill * 9.5), -7.5 + Math.cos(i) * 0.6], [k * 4, i, 0], t < 0.3 ? 0.001 : 0.9);
        }} />
        <Conveyor position={[-9, 0, 1]} rotation={[0, 0.5, 0]} length={9} t={beltT} />
        <Conveyor position={[9, 0, 1]} rotation={[0, -0.5, 0]} length={9} t={-beltT} />
        <Instanced geometry={poopGeometry()} material={poopMat()} count={8} deps={[Math.round(t * 60)]} at={(i, m) => {
          const side = i % 2 ? 1 : -1, u = ((beltT * 0.11 + i / 8) % 1);
          const lx = side < 0 ? -4.5 + u * 9 : 4.5 - u * 9, c = Math.cos(0.5), sn = Math.sin(0.5);
          compose(m, [side * 9 + lx * c, 0.72, 1 + (side < 0 ? -lx * sn : lx * sn)], [0, i, 0], 0.6);
        }} />
        {/* construction workers pushing the walls out */}
        {[-1, 1].map((s) => <Toon key={s} look={WORKER(s > 0 ? 1 : 2)} t={t} seed={20 + s} position={[s * (wallX - 1.1), 0, 3]} rotation={s > 0 ? Math.PI / 2 : -Math.PI / 2} scale={0.9} face={FACES.strain} pose={{ lean: 0.5, armL: [-1.5, 0, 0.2], armR: [-1.5, 0, 0.2], walk: t * 1.4, stride: t > B("zoom2") && t < B("zoom3") + 1.4 ? 0.8 : 0 }} />)}
        {/* Bob, aging */}
        <Toon look={BOB(stage[1])} t={t} seed={21} position={[0, 0, 2.8]} rotation={0}
          face={holding ? { ...FACES.grin, tear: 0 } : stage[1] === "baby" ? FACES.happy : t > total ? FACES.grin : FACES.proud}
          pose={{ armL: holding ? [-2.7, 0.3, 0.3] : [0.1, 0.1, 0.3], armR: holding ? [-2.7, 0.3, 0.3] : [0.1, 0.1, 0.3], hop: t > total && t < total + 0.5 ? Math.sin(((t - total) / 0.5) * Math.PI) * 0.4 : 0 }}
          holdR={holding ? <Trophy position={[0, -0.2, 0.15]} rotation={[Math.PI, 0, 0]} scale={0.55} /> : null} />
        {AGES.slice(1).map(([at]) => <Puffs key={at} t={t} t0={at} origin={[0, 1.2, 2.6]} count={9} spread={1.6} rise={1.2} size={1.6} life={0.8} opacity={0.75} />)}
        <Confetti t={t} t0={total} origin={[0, 3, 1]} count={260} power={12} />
        <Confetti t={t} t0={award} origin={[0, 4, 3]} count={160} power={8} seed={5} />
      </Stage>
      <Equation t={t} y={190} until={award - 0.4} size={60} rows={[
        { at: B("eq1"), text: <><Y>128 g</Y> × 365 days × <Y>80</Y> years</> },
        { at: B("eq3"), text: <>= 3,737,600 g</> },
        { at: B("eq3") + 1.0, text: <>= <Y>3,737.6 kg</Y></> },
        { at: B("eq4"), text: <>≈ <Y>3.74</Y> metric tonnes</>, big: true },
      ]} />
      <Counter t={t} from={0} to={FACTS.fecesKg} a={0.4} b={total} decimals={1} suffix=" KG" y={700} size={96} at={0.4} until={award - 0.4} />
      {t < 4.6 ? <Pin t={t} at={0.35} until={4.6} x={head.x} y={head.y} dy={-70} dx={150} size={40} color="#ffffff">AGE {age}</Pin> : null}
      <Footnote t={t} at={2.2} until={award - 0.3} y={1210}>Simplified: adult median rate × 365 days × 80 years. Children produce less, and real totals vary with diet, hydration, health and body size.</Footnote>
      <Card t={t} at={award} until={C.duration + 1} y={250} width={820} bg="#fff8e1" border="#b8860b" rot={-2}>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 30, color: "#8d6e00", letterSpacing: "0.2em" }}>OFFICIAL AWARD</div>
        <div style={{ fontFamily: DISPLAY, fontSize: 78, color: "#5d4037", lineHeight: 1.05, marginTop: 6 }}>EMPLOYEE OF<br />THE CENTURY</div>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 30, color: "#6d4c41", marginTop: 8 }}>3,737.6 kg delivered · 0 days off</div>
      </Card>
      <Card t={t} at={B("linkedin")} until={C.duration + 1} y={640} width={700} bg="#ffffff" border="#1b0f08" rot={2}>
        <div style={{ display: "flex", alignItems: "center", gap: 22, textAlign: "left" }}>
          <div style={{ width: 96, height: 96, borderRadius: 48, background: "#4FC3F7", border: "5px solid #1b0f08", flexShrink: 0 }} />
          <div>
            <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 36, color: "#1b0f08" }}>Bob · Profile</div>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 26, color: "#444" }}>Lifetime Waste Producer (80 yrs)</div>
            <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 26, color: "#c62828" }}>Achievement: not listed. 0 endorsements.</div>
          </div>
        </div>
      </Card>
      <PopText t={t} at={total} until={award - 0.4} y={850} size={58} color="#fff" rot={-3}>MILESTONE REACHED!</PopText>
    </AbsoluteFill>
  );
};
