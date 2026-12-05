// SCENE 8 — Volume comparisons (volume vs volume): four full 10,000 L tanker trucks plus a
// fifth carrying 880 L; a field of 273 bathtubs (150 L); a mountain of half-litre bottles;
// then Bob's street, five tanker trucks parked outside, and the neighbour's verdict.
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, camPath, shakeAt } from "../components/three/Stage";
import { Toon, BOB, NEIGHBOUR, FACES, mat } from "../components/three/Toon";
import { TankerTruck, Ground, Instanced, compose, bathtubGeometry, bottleGeometry, vcMat, House, Tree, Sign, Duck, Puffs, CityBlocks } from "../components/three/props";
import { cues, useT, FACTS } from "../lib/timeline";
import { clamp, easeInOut, easeOutBack, mulberry32 } from "../lib/math";
import { PopText, Footnote, Y, Flash } from "../components/overlay";

const C = cues("tankers");
const B = C.beat;
const TRUCK_Z = [-2, -11, -20, -29];
const SMALL_Z = -36.5;

const Trucks: React.FC<{ t: number; arrive?: boolean }> = ({ t, arrive }) => {
  const t1 = B("truck1"), t5 = B("truck5");
  const at = (i: number) => t1 + i * 0.17;
  const y = (t0: number) => { if (!arrive) return 0; const k = clamp((t - t0) / 0.32); return t < t0 ? 99 : (1 - k * k) * 9; };
  return (
    <group>
      {TRUCK_Z.map((z, i) => (y(at(i)) < 50 ? <TankerTruck key={i} position={[-3.4, y(at(i)), z]} color={["#1e88e5", "#43a047", "#e53935", "#8e24aa"][i]} label={["LIQUID", "ASSETS"]} /> : null))}
      {y(t5) < 50 ? <TankerTruck position={[-3.4, y(t5), SMALL_Z]} color="#fb8c00" small /> : null}
    </group>
  );
};

const Tubs: React.FC<{ t: number; t0: number }> = ({ t, t0 }) => {
  const cells = useMemo(() => {
    const out: { p: [number, number, number]; d: number }[] = [];
    for (let r = 0; r < 13; r++) for (let c = 0; c < 21; c++) {
      const x = (c - 10) * 1.35, z = -r * 2.35 - 1;
      out.push({ p: [x, 0, z], d: Math.hypot(x, z + 1) });
    }
    return out.sort((a, b) => a.d - b.d);
  }, []);
  return (
    <Instanced geometry={bathtubGeometry()} material={vcMat()} count={273} deps={[Math.round(clamp((t - t0) / 1.2) * 90)]} at={(i, m) => {
      const k = clamp((t - t0 - cells[i].d * 0.035) / 0.25);
      const s = k <= 0 ? 0.0001 : easeOutBack(k);
      compose(m, cells[i].p, [0, 0, 0], s);
    }} />
  );
};

const Bottles: React.FC<{ t: number; t0: number }> = ({ t, t0 }) => {
  const pts = useMemo(() => {
    const r = mulberry32(21), out: { p: [number, number, number]; rot: [number, number, number]; k: number }[] = [];
    const R = 8.5, Hh = 6.5;
    while (out.length < 5200) {
      const rr = R * Math.sqrt(r()), y = Hh * r(), k = rr / R + y / Hh;
      if (k > 1) continue;
      const a = r() * 6.283;
      out.push({ p: [Math.cos(a) * rr, y, Math.sin(a) * rr - 7], rot: [r() * 3, r() * 6.28, r() * 3], k });
    }
    return out.sort((a, b) => a.k - b.k);
  }, []);
  const fill = Math.pow(clamp((t - t0) / 1.5), 0.7);
  return <Instanced geometry={bottleGeometry()} material={vcMat()} count={pts.length} visible={fill * pts.length} at={(i, m) => compose(m, pts[i].p, pts[i].rot, 0.95)} />;
};

export const Tankers: React.FC = () => {
  const t = useT();
  const tubsT = B("tubs"), bottlesT = B("bottles"), street = B("street"), sale = B("sale");
  const phase = t < tubsT ? "trucks" : t < bottlesT ? "tubs" : t < street ? "bottles" : "street";
  const neighbourTalk = C.mouth("neighbour", t), bobTalk = C.mouth("bob", t);
  let cam: Cam;
  let content: React.ReactNode;
  let overlay: React.ReactNode = null;
  let sky = { top: "#3b82e6", mid: "#bfe3ff", bot: "#e9f3d8" };
  if (phase === "trucks") {
    const k = clamp(t / tubsT);
    cam = { position: [7 - k, 6.5 - k * 0.5, 11 - k * 1.5], lookAt: [-3.4, 1.2, -16], fov: 46 };
    content = (
      <>
        <Ground kind="grass" rep={40} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-3.4, 0.01, -20]} receiveShadow><planeGeometry args={[7, 120]} /><meshStandardMaterial color="#5d6168" roughness={0.9} /></mesh>
        {Array.from({ length: 14 }, (_, i) => <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[-3.4, 0.02, 8 - i * 6]}><planeGeometry args={[0.2, 2.6]} /><meshStandardMaterial color="#fff59d" /></mesh>)}
        <Trucks t={t} arrive />
        <CityBlocks z={-70} count={12} spread={110} seed={12} />
      </>
    );
    overlay = (
      <>
        <PopText t={t} at={B("truck1") + 0.5} until={tubsT} y={250} size={70} color="#fff"><Y>4</Y> × 10,000 L TANKERS</PopText>
        <PopText t={t} at={B("truck5") + 0.2} until={tubsT} y={350} size={60} color="#fff">+ ONE WITH <Y>880 L</Y></PopText>
      </>
    );
  } else if (phase === "tubs") {
    const k = easeInOut(clamp((t - tubsT) / (bottlesT - tubsT)));
    cam = { position: [1.8 - k * 1.8, 1.7 + k * 12.5, 4.6 + k * 11.5], lookAt: [0, 0.8 - k * 0.6, -1.5 - k * 12], fov: 50 };
    content = (
      <>
        <Ground kind="grass" rep={40} />
        <Tubs t={t} t0={tubsT} />
        <Toon look={BOB("adult")} t={t} seed={81} position={[0, 0.12, -1]} rotation={0} scale={0.9} face={FACES.grin} pose={{ legL: -1.4, legR: -1.4, armL: [-0.2, 1.1, 0.3], armR: [-0.2, 1.1, 0.3] }} />
        <Duck position={[0.35, 0.72, -1.7]} scale={0.3} rotation={[0, 0.6, 0]} />
        <Tree position={[-16, 0, -12]} scale={1.6} />
        <Tree position={[16, 0, -20]} scale={1.8} color="#388e3c" />
      </>
    );
    overlay = (
      <>
        <PopText t={t} at={tubsT + 0.25} until={bottlesT} y={260} size={92} color="#fff"><Y>≈ 273</Y> BATHTUBS</PopText>
        <Footnote t={t} at={tubsT + 0.4} until={bottlesT} y={1215}>40,880 L ÷ 150 L per bathtub ≈ 272.5</Footnote>
      </>
    );
  } else if (phase === "bottles") {
    const k = easeInOut(clamp((t - bottlesT) / (street - bottlesT)));
    cam = { position: [2.5 - k * 1.5, 1.6 + k * 2.4, 9.5 + k * 3], lookAt: [0, 3.2 + k * 0.4, -6], fov: 50 };
    content = (
      <>
        <Ground kind="concrete" rep={30} color="#d6d0c4" />
        <Bottles t={t} t0={bottlesT} />
        <Toon look={BOB("adult")} t={t} seed={82} position={[1.4, 0, 3.4]} rotation={-0.25} face={FACES.shock}
          pose={{ head: [0, -0.35, 0], armL: [0.1, 0.2, 0.3], armR: [-1.4, 0.1, 1.2] }}
          holdR={<mesh geometry={bottleGeometry()} material={vcMat()} position={[0, -0.05, 0.1]} scale={0.6} />} />
        <CityBlocks z={-50} count={12} spread={100} seed={13} />
      </>
    );
    overlay = (
      <>
        <PopText t={t} at={bottlesT + 0.45} until={street} y={250} size={84} color="#fff"><Y>81,760</Y> BOTTLES</PopText>
        <PopText t={t} at={bottlesT + 0.9} until={street} y={340} size={48} color="#fff">(0.5 L each)</PopText>
        <Footnote t={t} at={bottlesT + 0.6} until={street} y={1215}>Volume vs volume · 40,880 L ÷ 0.5 L = {FACTS.bottles.toLocaleString("en-US")}</Footnote>
      </>
    );
  } else {
    const t2 = C.line("t2"), t3 = C.line("t3"), t4 = C.line("t4");
    const keys: [number, Cam][] = [
      [street, { position: [7.5, 4.6, 17], lookAt: [-1.5, 2.2, -10], fov: 48 }],
      [t2.start - 0.05, { position: [6.0, 3.8, 14], lookAt: [-1.0, 2.0, -8], fov: 46 }],
    ];
    if (t < t2.start) cam = camPath(t, keys);
    else if (t < t3.start - 0.15) cam = { position: [0.9 + (t - t2.start) * 0.04, 2.3, 9.8], lookAt: [0.5, 1.7, 0.8], fov: 42 };
    else if (t < t4.start - 0.2) cam = { position: [2.6, 2.1, 7.4], lookAt: [1.6, 1.9, 2.8], fov: 36 };
    else if (t < sale) cam = { position: [-0.9, 2.0, 6.2], lookAt: [-0.3, 1.8, 1.4], fov: 36 };
    else { const q = easeInOut(clamp((t - sale) / 0.8)); cam = { position: [1.0 - q * 0.3, 2.6 + q * 0.6, 10.5 + q * 2], lookAt: [0.2, 1.8, 0], fov: 46 }; }
    const leaving = t > sale + 0.2;
    const nx = leaving ? -0.4 - (t - sale - 0.2) * 2.0 : -0.4;
    const signK = clamp((t - sale) / 0.3);
    content = (
      <>
        <Ground kind="grass" rep={40} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-3.4, 0.01, -20]} receiveShadow><planeGeometry args={[7, 120]} /><meshStandardMaterial color="#5d6168" roughness={0.9} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.6, 0.015, -20]} receiveShadow><planeGeometry args={[1.4, 120]} /><meshStandardMaterial color="#cfc8bb" roughness={0.9} /></mesh>
        <Trucks t={t} />
        <House position={[5.2, 0, -4]} rotation={[0, -0.35, 0]} wall="#ffe0b2" roof="#c62828" sign="BOB" />
        <House position={[6.2, 0, -17]} rotation={[0, -0.35, 0]} wall="#c5e1a5" roof="#1565c0" />
        <Tree position={[2.6, 0, -9.5]} scale={1.2} />
        <Tree position={[9.5, 0, 3]} scale={1.3} color="#388e3c" />
        {Array.from({ length: 9 }, (_, i) => <mesh key={i} material={mat("#fafafa", 0.6)} position={[2.2, 0.45, -8 + i * 0.75]} scale={[0.1, 0.9, 0.1]} castShadow><boxGeometry /></mesh>)}
        <mesh material={mat("#fafafa", 0.6)} position={[2.2, 0.7, -5]} scale={[0.06, 0.1, 6.2]}><boxGeometry /></mesh>
        <Toon look={BOB("adult")} t={t} seed={83} position={[1.6, 0, 2.6]} rotation={-0.55}
          face={{ ...(t > t4.start + 0.2 ? FACES.meh : FACES.proud), open: bobTalk }}
          pose={{ armL: t > t3.start - 0.1 && t < t3.end + 0.4 ? [-0.3, 0.5, 0.3] : [0.1, 0.1, 0.3], armR: t > t3.start - 0.1 && t < t3.end + 0.4 ? [-0.3, 0.5, 0.3] : [-0.2, 0.5, 1.6], head: [-0.3, t > t3.start - 0.1 && t < t3.end + 0.4 ? -0.15 : 0, 0] }} />
        <Toon look={NEIGHBOUR} t={t} seed={84} position={[nx, 0, 1.3]} rotation={leaving ? Math.PI * 0.85 : 0.5}
          face={{ ...(t > t4.start - 0.1 ? FACES.meh : t > t2.start ? FACES.shock : FACES.neutral), open: neighbourTalk }}
          pose={{ walk: t * 1.6, stride: leaving ? 1 : 0, armL: !leaving && t > t2.start + 0.6 && t < t2.end ? [-0.6, 1.3, 0.1] : leaving ? [-0.2, 0.1, 0.4] : [0.1, 0.1, 0.3], armR: [0, 0.1, 0.3], head: [0.3, 0, 0] }}
          holdR={leaving ? <mesh material={mat("#6d4c41", 0.6)} position={[0, -0.25, 0]} scale={[0.5, 0.36, 0.16]} castShadow><boxGeometry /></mesh> : null} />
        {t > sale ? (
          <group position={[-0.9, (1 - easeOutBack(signK)) * -2.2, -1.6]} rotation={[0, 0.15, 0]}>
            <mesh material={mat("#8d6e63", 0.8)} position={[0, 0.9, 0]} scale={[0.09, 1.8, 0.09]} castShadow><boxGeometry /></mesh>
            <Sign lines={["FOR SALE", "MOVING TODAY"]} w={2.3} h={1.3} bg="#ffffff" fg="#c62828" border="#c62828" position={[0, 2.1, 0.07]} />
          </group>
        ) : null}
        {t > sale ? <Puffs t={t} t0={sale} origin={[-0.9, 0.2, -1.6]} count={8} spread={1.4} rise={0.8} size={1} life={0.7} opacity={0.7} color="#d7ccc8" /> : null}
      </>
    );
    sky = { top: "#3b82e6", mid: "#cde9ff", bot: "#e9f3d8" };
  }
  return (
    <AbsoluteFill>
      <Stage cam={cam} shake={phase === "trucks" ? shakeAt(t, [0, 1, 2, 3].map((i) => B("truck1") + i * 0.17 + 0.32).concat([B("truck5") + 0.32]), 0.12, 8) : 0} sky={sky} fog={{ color: "#d8ecff", near: 45, far: 140 }}
        sun={{ position: [10, 20, 14], target: [0, 0, -6], intensity: 2.6, size: phase === "street" ? 22 : 26 }} hemi={{ sky: "#d6ebff", ground: "#7a8a60", intensity: 1.0 }}
        focus={phase === "street" && t > C.line("t2").start ? [0.6, 1.8, 1.6] : null} bloom={0.1}>
        {content}
      </Stage>
      {overlay}
      <Flash t={t} at={tubsT} dur={0.2} peak={0.4} />
      <Flash t={t} at={bottlesT} dur={0.2} peak={0.4} />
      <Flash t={t} at={street} dur={0.2} peak={0.4} />
    </AbsoluteFill>
  );
};
