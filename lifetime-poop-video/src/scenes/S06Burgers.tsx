// SCENE 6 — The hamburger economy. A tower of 75 cement sacks (Bob tries to lift one and
// topples), then burgers rain from the sky into a ~25,000-burger heap (mass comparison), then
// Bob opens a restaurant, customers read the sign and flee, bankruptcy.
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, shakeAt } from "../components/three/Stage";
import { Toon, BOB, PROF, CUSTOMER, FACES, mat } from "../components/three/Toon";
import { Ground, Instanced, compose, sackGeometry, sackMat, burgerGeometry, vcMat, Burger, Sign, Poop, CityBlocks, Tree } from "../components/three/props";
import { cues, useT, FACTS } from "../lib/timeline";
import { clamp, easeInOut, mulberry32, ramp } from "../lib/math";
import { Pin, PopText, Footnote, Stamp, Equation, Y } from "../components/overlay";
import { makeProjector } from "../lib/projection";

const C = cues("burgers");
const B = C.beat;

const SackTower: React.FC<{ t: number }> = ({ t }) => (
  <Instanced geometry={sackGeometry()} material={sackMat()} count={75} deps={[Math.min(200, Math.round(t * 60))]} at={(i, m) => {
    const col = i % 5, row = Math.floor(i / 5);
    const t0 = 0.1 + row * 0.09 + col * 0.015, k = clamp((t - t0) / 0.25);
    const y = 0.17 + row * 0.33 + (1 - k * k) * 6;
    compose(m, [-2.2 + col * 1.04 + (row % 2) * 0.12, t < t0 ? -50 : y, 0], [0, (row * 7 + col) % 3 === 0 ? 0.04 : -0.03, 0], 1);
  }} />
);

const BurgerHeap: React.FC<{ t: number; t0: number }> = ({ t, t0 }) => {
  const pts = useMemo(() => {
    const r = mulberry32(14), out: { p: [number, number, number]; ry: number; k: number }[] = [];
    while (out.length < 2400) {
      const rr = 7 * Math.sqrt(r()), y = 5 * r(), k = rr / 7 + y / 5;
      if (k > 1) continue;
      const a = r() * 6.283;
      out.push({ p: [Math.cos(a) * rr, y * 0.9, Math.sin(a) * rr - 6], ry: r() * 6.28, k });
    }
    return out.sort((a, b) => a.k - b.k);
  }, []);
  const fill = Math.pow(clamp((t - t0) / 1.6), 0.8);
  return <Instanced geometry={burgerGeometry()} material={vcMat()} count={pts.length} visible={fill * pts.length} at={(i, m) => compose(m, pts[i].p, [(i % 5) * 0.15 - 0.3, pts[i].ry, (i % 3) * 0.1], 0.62)} />;
};

export const Burgers: React.FC = () => {
  const t = useT();
  const lift = B("lift"), fall = B("fall"), burgersT = B("burgers"), zoomT = B("zoomOut"), rest = B("restaurant"), cust = B("customers"), run = B("run"), bank = B("bankrupt");
  const phase = t < fall + 0.25 ? "sacks" : t < rest ? "burgers" : "shop";
  const rain = useMemo(() => { const r = mulberry32(3); return Array.from({ length: 26 }, () => [r() * 10 - 5, r(), r() * 6 - 9, r()]); }, []);
  let cam: Cam;
  let content: React.ReactNode;
  let overlay: React.ReactNode = null;
  if (phase === "sacks") {
    const k = clamp((t - lift + 0.3) / 0.8);
    cam = { position: [1.2 - k * 0.3, 2.6 + (1 - k) * 0.8, 11.5 - k * 2], lookAt: [0.4, 2.2 - k * 0.5, 0], fov: 44 };
    const fk = clamp((t - fall) / 0.35);
    const strain = t > lift && t < fall;
    content = (
      <>
        <SackTower t={t} />
        <Toon look={BOB("adult")} t={t} seed={41} position={[1.6, fk * 0.25, 1.8]} rotation={-0.4}
          face={t > fall ? FACES.shock : strain ? FACES.strain : FACES.proud}
          pose={{ lean: t > fall ? -1.45 * easeInOut(fk) : strain ? 0.35 : 0, armL: strain || t > fall ? [-1.3, 0.2, 0.6] : [0.1, 0.1, 0.3], armR: strain || t > fall ? [-1.3, 0.2, 0.6] : [0.1, 0.1, 0.3], squash: strain ? 0.93 + Math.sin(t * 40) * 0.02 : 1 }}
          holdR={strain || t > fall ? <mesh geometry={sackGeometry()} material={sackMat()} position={[-0.3, -0.1, 0.25]} rotation={[0, 0, Math.PI / 2]} scale={0.8} castShadow /> : null} />
      </>
    );
    const p = makeProjector(cam)([0, 5.0, 0]);
    overlay = <Pin t={t} at={1.3} until={fall + 0.25} x={p.x} y={Math.max(330, p.y)} dy={-90} size={40}>75 × 50 kg sacks = 3,750 kg</Pin>;
  } else if (phase === "burgers") {
    const z = easeInOut(clamp((t - zoomT) / 0.9));
    cam = { position: [0, 3 + z * 9, 9 + z * 16], lookAt: [0, 2.6 + z * 0.4, -5], fov: 44 + z * 4 };
    content = (
      <>
        <BurgerHeap t={t} t0={fall + 0.2} />
        {rain.map(([x, ph, zz, s], i) => <Burger key={i} position={[x, 14 - ((t * 1.1 + ph) % 1) * 12, zz]} rotation={[t * 3 + s * 6, s * 6, 0]} scale={0.7} />)}
        <Toon look={PROF} t={t} seed={42} position={[2.7, 0, 3.4]} rotation={-0.5} face={{ ...FACES.stern, open: 0 }} pose={{ armR: [-1.6, -0.3, 0.6], armL: [-0.6, 0.2, 1.4] }} />
      </>
    );
    overlay = (
      <>
        <Equation t={t} y={210} until={rest} size={56} rows={[
          { at: fall + 0.5, text: <>3,737,600 g ÷ <Y>150 g</Y> burgers</> },
          { at: zoomT, text: <>≈ <Y>{Math.round(FACTS.burgers).toLocaleString("en-US")}</Y> BURGERS</>, big: true },
        ]} />
        <Footnote t={t} at={fall + 0.6} until={rest} y={1215}>Comparisons by mass, not volume · assumed burger: 150 g</Footnote>
      </>
    );
  } else {
    const k = clamp((t - rest) / 3);
    cam = t < run - 0.1 ? { position: [0.2, 3.0, 15.5 - k * 1.2], lookAt: [0.1, 3.2, 0], fov: 46 } : { position: [0.2, 3.3, 16], lookAt: [0, 3.1, 0], fov: 48 };
    const custs = [0, 1, 2].map((i) => {
      const walkIn = clamp((t - cust + 1.2 + i * 0.2) / 1.4);
      const fleeing = t > run;
      const x = fleeing ? -0.6 - i * 0.9 - (t - run) * (5 + i) : -9 + walkIn * (8.4 - i * 0.9);
      return { i, x, fleeing, walking: (walkIn > 0 && walkIn < 1) || fleeing };
    });
    content = (
      <>
        <CityBlocks z={-30} count={10} spread={70} seed={4} />
        <Tree position={[-6, 0, -2]} scale={1.2} />
        <group position={[0, 0, -1.5]}>
          <mesh material={mat("#a1887f", 0.8)} position={[0, 2.2, 0]} scale={[7, 4.4, 4]} castShadow receiveShadow><boxGeometry /></mesh>
          <mesh material={mat("#33691e", 0.6)} position={[0, 4.5, 0]} scale={[7.4, 0.3, 4.4]} castShadow><boxGeometry /></mesh>
          {Array.from({ length: 8 }, (_, i) => <mesh key={i} material={mat(i % 2 ? "#ffffff" : "#6d4c41", 0.7)} position={[-3.06 + i * 0.875, 3.35, 2.35]} rotation={[0.5, 0, 0]} scale={[0.875, 0.06, 0.9]} castShadow><boxGeometry /></mesh>)}
          <mesh material={mat("#3e2723", 0.5)} position={[0, 1.2, 2.02]} scale={[1.4, 2.4, 0.05]}><boxGeometry /></mesh>
          {[-2.3, 2.3].map((x) => <mesh key={x} material={mat("#bfe6ff", 0.1, 0, { emissive: "#ffe9b0", emissiveIntensity: 0.3 })} position={[x, 1.9, 2.02]} scale={[1.8, 1.6, 0.05]}><boxGeometry /></mesh>)}
          <Sign lines={["Plop's"]} w={5.6} h={1.5} bg="#4e342e" fg="#ffd43b" border="#8bc34a" position={[0, 5.6, 1.6]} />
          <Poop position={[2.9, 6.3, 1.6]} scale={0.9} face />
          <Sign lines={["NOW OPEN!", "FRESH DAILY"]} w={2.2} h={1.2} bg="#fff" fg="#2e7d32" position={[-2.3, 3.0, 2.06]} />
          {t > bank ? <Sign lines={["CLOSED"]} w={1.3} h={0.6} bg="#c62828" fg="#fff" position={[0, 1.7, 2.08]} /> : null}
        </group>
        <Toon look={{ ...BOB("adult"), shirt: "#ffffff", hardhat: null }} t={t} seed={43} position={[1.9, 0, 1.6]} rotation={-0.35}
          face={t > bank - 0.2 ? FACES.sad : t > run ? FACES.worried : FACES.grin}
          pose={{ armR: t < run ? [-2.4 + Math.sin(t * 6) * 0.3, 0.2, 0.3] : [0.1, 0.05, 0.2], armL: [0.1, 0.1, 0.4], head: [0, t > bank ? 0.25 : 0, 0] }} />
        {custs.map((c) => (
          <Toon key={c.i} look={CUSTOMER(c.i + 1)} t={t} seed={44 + c.i} position={[c.x, 0, 2.8 + c.i * 0.6]} rotation={c.fleeing ? -Math.PI / 2 : c.walking ? Math.PI / 2 : 0.1}
            face={c.fleeing ? FACES.horror : t > cust + 0.3 ? FACES.shock : FACES.happy}
            pose={{ walk: t * (c.fleeing ? 2.6 : 1.3), stride: c.walking ? (c.fleeing ? 1.3 : 1) : 0, lean: c.fleeing ? 0.3 : 0, armL: c.fleeing ? [-2.8, 0.4, 0.2] : undefined, armR: c.fleeing ? [-2.8, 0.4, 0.2] : undefined }} />
        ))}
      </>
    );
    overlay = <Stamp t={t} at={bank} y={720} text="BANKRUPT" />;
  }
  return (
    <AbsoluteFill>
      <Stage cam={cam} shake={shakeAt(t, [fall + 0.3], 0.3, 6)} sky={{ top: "#4a8ee8", mid: "#cde9ff", bot: "#e0d4bc" }} fog={{ color: "#d8ecff", near: 30, far: 100 }}
        sun={{ position: [8, 16, 12], target: [0, 0, -2], intensity: 2.6, size: phase === "burgers" ? 18 : 10 }} hemi={{ sky: "#d6ebff", ground: "#9a8a70", intensity: 1.0 }}
        focus={phase === "shop" ? [0.5, 2.4, 1.8] : null} bloom={0.12}>
        <Ground kind={phase === "shop" ? "asphalt" : "concrete"} rep={36} color={phase === "shop" ? "#ffffff" : "#d6d0c4"} />
        {content}
      </Stage>
      {overlay}
    </AbsoluteFill>
  );
};
