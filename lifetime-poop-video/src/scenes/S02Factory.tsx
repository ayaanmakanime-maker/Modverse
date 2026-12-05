// SCENE 2 — The factory inside you. The camera dives into Bob's belly and lands in a
// miniature industrial plant: food on conveyor belts, a digesting machine with gears and
// steam, poops riding out, golden liquid piped into tanks, tiny workers, a stressed manager,
// then alarms when another burger is ordered.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, camPath, shakeAt } from "../components/three/Stage";
import { Toon, BOB, MANAGER, WORKER, FACES } from "../components/three/Toon";
import { Poop, Burger, Conveyor, Gear, Pipe, Tank, Sign, LiveSign, Beacon, Puffs, Ground, Instanced, compose, poopGeometry, poopMat } from "../components/three/props";
import { mat } from "../components/three/Toon";
import { cues, useT } from "../lib/timeline";
import { clamp, ramp } from "../lib/math";
import { PopText, Flash, Note } from "../components/overlay";
import { makeProjector } from "../lib/projection";

const C = cues("factory");
const B = C.beat;

const Apple: React.FC<{ position: [number, number, number] }> = ({ position }) => (
  <group position={position}>
    <mesh material={mat("#e53935", 0.3, 0, { clearcoat: 0.8 })} scale={0.32} castShadow><sphereGeometry args={[1, 16, 12]} /></mesh>
    <mesh material={mat("#43a047", 0.6)} position={[0.08, 0.34, 0]} rotation={[0, 0, -0.6]} scale={[0.12, 0.04, 0.07]}><sphereGeometry args={[1, 8, 6]} /></mesh>
  </group>
);

const Intro: React.FC<{ t: number }> = ({ t }) => {
  const k = clamp(t / 0.95);
  const z = 6 - k * k * 5.4;
  return (
    <Stage cam={{ position: [0, 1.15, z], lookAt: [0, 1.05, 0], fov: 40 + k * 30 }} sky={{ top: "#4f7fd6", mid: "#ffc98a" }} sun={{ position: [-9, 8, 6], intensity: 2.6 }} hemi={{ sky: "#bcd4ff", ground: "#8a6a50", intensity: 1.1 }} focus={null} bloom={0.1}>
      <Ground kind="asphalt" rep={40} />
      <Toon look={BOB("adult")} t={t} face={FACES.shock} pose={{ armL: [-0.3, 0.6, 0.8], armR: [-0.3, 0.6, 0.8] }} />
    </Stage>
  );
};

export const Factory: React.FC = () => {
  const t = useT();
  const inside = B("inside");
  if (t < inside) {
    const r = 1 - clamp((t - (inside - 0.35)) / 0.35);
    return (
      <AbsoluteFill>
        <Intro t={t} />
        <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 50% 50%, rgba(0,0,0,0) ${r * 70}%, #ffb4a8 ${r * 70 + 0.5}%)` }} />
      </AbsoluteFill>
    );
  }
  const alarm = B("alarm"), burgerT = B("burger"), runT = B("workerRun");
  const mgrT = C.line("f3").words[0].start - 0.19, wkrT = C.line("f4").words[0].start - 0.14; // cut to each speaker just before they talk
  const al = ramp(t, alarm, alarm + 0.2);
  const speed = 1 + ramp(t, alarm - 0.6, alarm + 0.6) * 1.8;
  const tw = t * 1.6 + Math.max(0, t - alarm) * 2.2; // belt time accelerates in the panic
  const keys: [number, Cam][] = [
    [inside, { position: [0, 5.0, 14], lookAt: [0, 3.4, -5], fov: 50 }],
    [4.0, { position: [-3.5, 3.8, 10], lookAt: [-1, 3.0, -4], fov: 46 }],
    [4.3, { position: [2.5, 1.9, 5.5], lookAt: [5, 1.2, -1.5], fov: 44 }],
    [7.3, { position: [7.2, 2.6, 5.0], lookAt: [9.2, 2.4, -7], fov: 42 }],
  ];
  let cam: Cam = camPath(t, keys);
  if (t >= 4.0 && t < 4.3) cam = keys[1][1];
  if (t >= mgrT && t < wkrT) cam = { position: [-4.4 + (t - mgrT) * 0.12, 4.1, 5.4 - (t - mgrT) * 0.4], lookAt: [-4, 3.7, -1], fov: 36 };
  const runX = -14 + clamp((t - runT + 0.6) / 1.4) * 8.5;
  if (t >= wkrT && t < burgerT) cam = { position: [runX - 0.2, 2.2, 8.6], lookAt: [runX + 0.8, 1.5, 1.2], fov: 38 };
  if (t >= burgerT) { const k = clamp((t - burgerT) / 1.2); cam = { position: [0, 5.8 + k, 17 + k * 2], lookAt: [0, 3.2, -4], fov: 50 }; }
  const shake = shakeAt(t, [alarm], 0.25, 2) + (t > alarm ? 0.08 : 0);
  const proj = makeProjector(cam);
  const out = Math.floor(t * 1.6 * 4128) + 1280000;
  const managerTalk = C.mouth("manager", t), workerTalk = C.mouth("worker", t);
  const bx = (i: number) => ((((i * 2.2 + tw) % 13) + 13) % 13) - 15; // food along the input belt
  const px = (i: number) => (((i * 2.0 + tw) % 14) + 14) % 14; // poops along the output belt
  const burgerY = t > burgerT - 0.6 ? Math.max(2.4, 10 - (t - burgerT + 0.6) * 12) : 99;
  return (
    <AbsoluteFill>
      <Stage cam={cam} shake={shake} background="#2a1418" fog={{ color: "#3a1e24", near: 14, far: 48 }}
        sun={{ position: [6, 14, 10], target: [0, 0, -3], intensity: 2.2, size: 16, color: "#fff2e0" }}
        hemi={{ sky: "#ffd6d0", ground: "#5a2a2a", intensity: 1.2 }} ambient={0.3} focus={t >= mgrT && t < wkrT ? [-4, 3.6, -1] : null} bloom={0.2}>
        <Ground kind="concrete" rep={18} color="#b9a8a4" size={80} />
        {/* fleshy walls of the body + ribs */}
        <mesh position={[0, 8, -12]} receiveShadow><planeGeometry args={[60, 18]} /><meshStandardMaterial color="#d9827f" roughness={0.7} /></mesh>
        {[-16, -8, 0, 8, 16].map((x) => <mesh key={x} position={[x, 8, -11.6]} rotation={[0, 0, 0]} scale={[0.7, 18, 0.7]} castShadow><cylinderGeometry args={[1, 1, 1, 12]} /><meshStandardMaterial color="#c96c6a" roughness={0.6} /></mesh>)}
        {[-18, 18].map((x) => <mesh key={x} position={[x, 8, 0]} rotation={[0, x < 0 ? Math.PI / 2 : -Math.PI / 2, 0]}><planeGeometry args={[30, 18]} /><meshStandardMaterial color="#cf7774" roughness={0.7} /></mesh>)}
        <Sign lines={["WASTE MANAGEMENT", "DEPARTMENT"]} w={9} h={2.2} bg="#263238" fg="#ffd43b" border="#ffd43b" position={[-6, 9.6, -11.5]} emissive={0.25} />
        <Sign lines={["VACATION DAYS", "USED: 0"]} w={3.6} h={1.8} bg="#fff8e1" fg="#b71c1c" border="#b71c1c" position={[6.5, 3.4, -11.5]} />
        <Sign lines={["⚠ WASH", "YOUR HANDS"]} w={2.4} h={1.4} bg="#ffd400" fg="#111" position={[12.5, 2.6, -11.5]} />
        <LiveSign text={["DAILY OUTPUT", `${out.toLocaleString("en-US")} g`]} w={7} h={2.6} position={[0, 9.4, -9]} emissive={0.45} fg={t > alarm ? "#ff5252" : "#7CFC9A"} />
        {/* digesting machine */}
        <group position={[0, 0, -6]}>
          <mesh material={mat("#26a69a", 0.35, 0.6)} position={[0, 2.8, 0]} scale={[5.2, 5.6, 4]} castShadow receiveShadow><boxGeometry /></mesh>
          <mesh material={mat("#ffca28", 0.35, 0.6)} position={[0, 5.9, 0]} scale={[5.6, 0.5, 4.4]} castShadow><boxGeometry /></mesh>
          <Gear position={[-1.3, 3.6, 2.05]} angle={tw * 0.8} r={0.9} />
          <Gear position={[0.35, 4.3, 2.08]} angle={-tw * 1.1 + 0.2} r={0.6} teeth={10} color="#ff7043" />
          <Gear position={[1.4, 2.6, 2.05]} angle={tw * 0.9} r={0.75} color="#90caf9" />
          <mesh material={mat("#37474f", 0.5, 0.6)} position={[0, 1.1, 2.02]} scale={[2.6, 1.4, 0.1]}><boxGeometry /></mesh>
          <mesh material={mat("#b0bec5", 0.25, 0.9)} position={[1.8, 6.2 + Math.abs(Math.sin(tw * 3)) * 0.8, 0.8]} scale={[0.35, 1.4, 0.35]} castShadow><cylinderGeometry args={[1, 1, 1, 14]} /></mesh>
          <mesh material={mat("#8d6e63", 0.6, 0.3)} position={[-1.6, 7.2, -0.6]} scale={[0.7, 2.6, 0.7]} castShadow><cylinderGeometry args={[1, 1, 1, 16]} /></mesh>
          <Puffs t={t} origin={[-1.6, 8.6, -0.6]} count={10} rate={0.55 * speed} spread={1} rise={4} size={1.6} color="#ffffff" opacity={0.5} />
          <Beacon position={[2.4, 6.3, 1.8]} t={t} on={al} />
          <Beacon position={[-2.4, 6.3, 1.8]} t={t + 0.3} on={al} />
        </group>
        {/* input belt: food */}
        <Conveyor position={[-8.5, 1.2, -6]} length={11} t={tw} />
        {Array.from({ length: 6 }, (_, i) => {
          const x = bx(i);
          if (x > -2.6) return null;
          return i % 2 ? <Burger key={i} position={[x + 8.5 - 8.5, 2.08, -6]} scale={0.9} rotation={[0, i, 0]} /> : <Apple key={i} position={[x, 2.25, -6]} />;
        })}
        {/* output belt: poops */}
        <Conveyor position={[6.8, 0, -2.4]} length={12} t={tw} />
        <Instanced geometry={poopGeometry()} material={poopMat()} count={7} deps={[Math.round(t * 60)]} at={(i, m) => compose(m, [px(i) - 0.2 + 0.8, 0.72, -2.4], [0, i * 1.3 + tw, 0], 0.62)} />
        {/* golden pipeline into the tanks */}
        <Pipe points={[[2.6, 4.6, -6.5], [5, 5.6, -7.2], [7.5, 5.2, -8], [8.6, 4.6, -8.3]]} radius={0.28} glass t={t * speed} />
        <Pipe points={[[2.6, 3.6, -5.5], [6, 6.2, -6.2], [10.2, 5.8, -7.4], [11.2, 4.6, -8.3]]} radius={0.24} glass t={t * speed + 0.4} />
        <Tank position={[8.6, 0, -8.3]} level={0.35 + t * 0.03 * speed} height={4.4} radius={1.25} t={t} />
        <Tank position={[11.2, 0, -8.3]} level={0.55 + t * 0.025 * speed} height={4.4} radius={1.25} t={t + 3} />
        {/* manager's platform */}
        <group position={[-4, 0, -1]}>
          <mesh material={mat("#455a64", 0.5, 0.7)} position={[0, 2.05, 0]} scale={[3.2, 0.2, 2.2]} castShadow receiveShadow><boxGeometry /></mesh>
          {[-1.4, 1.4].map((x) => <mesh key={x} material={mat("#ffca28", 0.4, 0.5)} position={[x, 1.0, 0.9]} scale={[0.12, 2.0, 0.12]} castShadow><boxGeometry /></mesh>)}
          <mesh material={mat("#ffca28", 0.4, 0.5)} position={[0, 2.9, 1.05]} scale={[3.2, 0.08, 0.08]}><boxGeometry /></mesh>
          <Toon look={MANAGER} t={t} seed={4} position={[0, 2.15, 0]} scale={0.82}
            face={{ ...(t > mgrT - 0.1 ? FACES.panic : FACES.worried), open: managerTalk * 0.9 }}
            pose={{ armL: t > mgrT - 0.1 ? [-2.6 + Math.sin(t * 9) * 0.3, 0.4, 0.4] : [-0.6, 0.2, 1.2], armR: t > mgrT - 0.1 ? [-2.4 + Math.cos(t * 8) * 0.3, 0.4, 0.4] : [-0.5, 0.2, 1.4], head: [0, -0.05 + Math.sin(t * 2) * 0.05, 0], hop: t > mgrT && t < wkrT ? Math.abs(Math.sin(t * 7)) * 0.08 : 0 }} />
        </group>
        {/* workers */}
        <Toon look={WORKER(0)} t={t} seed={5} position={[3 + ((t * 0.9) % 6), 0, 0.2]} rotation={Math.PI / 2} scale={0.7} face={FACES.happy} pose={{ walk: t * 1.2, stride: 1, armL: [-1.2, 0, 0.6], armR: [-1.2, 0, 0.6] }}
          holdL={null} />
        <Toon look={WORKER(1)} t={t} seed={6} position={[-8, 0, -3.2]} rotation={0.3} scale={0.7} face={t > alarm ? FACES.panic : FACES.stern} pose={{ armR: [-1.6 + Math.sin(tw * 2) * 0.4, 0, 0.3], armL: [-0.2, 0.1, 0.3] }} />
        <Toon look={WORKER(2)} t={t} seed={7} position={[10, 0, 1]} rotation={-0.6} scale={0.7} face={FACES.happy} pose={{ armL: [-0.3, 0.2, 1.4], armR: [-2.8, 0.3, 0.2] }} />
        {t > runT - 0.6 ? (
          <Toon look={WORKER(3)} t={t} seed={8} position={[runX, 0, 1.4]} rotation={t > burgerT ? 0.4 : Math.PI / 2} scale={0.72}
            face={{ ...FACES.panic, open: Math.max(workerTalk, 0.4) }} pose={{ walk: t * 2.4, stride: t < runT + 0.8 ? 1.2 : 0.3, lean: 0.25, armL: [-2.9, 0.3, 0.2], armR: [-2.7, 0.2, 0.3] }} />
        ) : null}
        {burgerY < 50 ? <Burger position={[-3.2, burgerY, 1.6]} scale={1.4} rotation={[0.3, t * 3, 0.2]} /> : null}
      </Stage>
      <Note t={t} at={B("vacation") - 0.3} until={mgrT} y={proj([6.5, 3.4, -11.5]).y - 140} x={Math.min(900, Math.max(180, proj([6.5, 3.4, -11.5]).x))} width={420} size={30} bg="rgba(255,212,59,0.95)" color="#1b0f08">0 DAYS OFF. EVER.</Note>
      <Flash t={t} at={alarm} dur={0.25} color="#ff1744" peak={0.35} />
      {t > alarm ? <div style={{ position: "absolute", inset: 0, background: "#ff1a1a", opacity: 0.12 + 0.1 * Math.sin(t * 14) }} /> : null}
      <PopText t={t} at={alarm + 0.05} y={330} size={84} color="#ff5252" rot={-4}>⚠ MAXIMUM<br />CAPACITY!</PopText>
    </AbsoluteFill>
  );
};
