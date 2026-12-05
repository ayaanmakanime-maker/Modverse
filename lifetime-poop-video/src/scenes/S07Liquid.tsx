// SCENE 7 — The liquid division. "But wait": the solid-waste floor freezes, the camera turns
// to a glowing door and dives through into a gleaming golden facility. The manager slams the
// big red button, glass tanks and pipes fill, the back wall drops to reveal the colossal
// lifetime reservoir (40,880 L), then outside: a giant water tower lands next to Bob, who is
// promoted to municipal water supplier.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, camPath, shakeAt } from "../components/three/Stage";
import { Toon, BOB, MANAGER, WORKER, FACES, mat } from "../components/three/Toon";
import { Conveyor, Instanced, compose, poopGeometry, poopMat, Sign, Tank, Pipe, Ground, Beacon, Puffs, House, Tree, PEE, chromeMat } from "../components/three/props";
import { cues, useT, FACTS } from "../lib/timeline";
import { clamp, easeInOut, ramp } from "../lib/math";
import { Equation, Y, Counter, Flash, Footnote, PopText } from "../components/overlay";

const C = cues("liquid");
const B = C.beat;
type V3 = [number, number, number];

/** Big water tower painted pee-gold; `level` drives the gauge stripe. */
const WaterTower: React.FC<{ position: V3; drop: number; sign: number; t: number }> = ({ position, drop, sign, t }) => {
  const wob = drop >= 1 ? 0 : 0;
  void wob;
  return (
    <group position={[position[0], position[1] + (1 - drop) * 30, position[2]]}>
      {[0, 1, 2, 3].map((i) => {
        const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
        return <mesh key={i} material={mat("#8d99a6", 0.4, 0.7)} position={[Math.cos(a) * 2.6, 4.2, Math.sin(a) * 2.6]} rotation={[Math.sin(a) * 0.08, 0, -Math.cos(a) * 0.08]} scale={[0.28, 8.6, 0.28]} castShadow><cylinderGeometry args={[1, 1, 1, 12]} /></mesh>;
      })}
      {[2.6, 5.6].map((y) => <mesh key={y} material={mat("#8d99a6", 0.4, 0.7)} position={[0, y, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[2.75, 2.75, 1]}><torusGeometry args={[1, 0.05, 8, 4]} /></mesh>)}
      <mesh material={mat(PEE, 0.25, 0.2, { clearcoat: 1, clearcoatRoughness: 0.1 })} position={[0, 10.8, 0]} scale={[4.0, 4.6, 4.0]} castShadow receiveShadow><cylinderGeometry args={[1, 1, 1, 40]} /></mesh>
      <mesh material={mat(PEE, 0.25, 0.2, { clearcoat: 1 })} position={[0, 8.5, 0]} scale={[4.0, 1.2, 4.0]} castShadow><sphereGeometry args={[1, 40, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /></mesh>
      <mesh material={mat("#e0a800", 0.3, 0.3)} position={[0, 14.0, 0]} scale={[4.3, 1.9, 4.3]} castShadow><coneGeometry args={[1, 1, 40]} /></mesh>
      <mesh material={chromeMat()} position={[0, 15.2, 0]} scale={0.35}><sphereGeometry args={[1, 16, 12]} /></mesh>
      {[9.0, 12.6].map((y) => <mesh key={y} material={mat("#c98f00", 0.3, 0.4)} position={[0, y, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[4.03, 4.03, 1]}><torusGeometry args={[1, 0.06, 8, 48]} /></mesh>)}
      <Sign lines={["40,880 L"]} w={5.4} h={1.6} bg="#fff8e1" fg="#5a3200" border="#5a3200" position={[0, 11.4, 4.03]} />
      {sign > 0 ? (
        <group position={[0, 9.6 + (1 - Math.min(1, sign * 1.6)) * 8, 4.1]} rotation={[0, 0, Math.sin(clamp(sign * 1.6 - 1) * 9) * 0.12 * (1 - sign)]}>
          <Sign lines={["BOB WATER CO.", "MUNICIPAL SUPPLY"]} w={5.6} h={1.5} bg="#1565c0" fg="#ffffff" border="#ffffff" position={[0, -0.75, 0.02]} />
        </group>
      ) : null}
      <mesh material={mat("#ff1744", 0.3, 0, { emissive: "#ff1744", emissiveIntensity: 1 + Math.sin(t * 6) })} position={[0, 15.6, 0]} scale={0.18}><sphereGeometry args={[1, 10, 8]} /></mesh>
    </group>
  );
};

/** Solid-waste floor seen at the start (frozen on "wait"), with the liquid-division door. */
const SolidFloor: React.FC<{ t: number }> = ({ t }) => {
  const wait = B("wait"), dive = B("dive");
  const tw = Math.min(t, wait) * 1.6; // everything freezes on "But wait."
  const px = (i: number) => (((i * 2.0 + tw) % 14) + 14) % 14;
  const open = easeInOut(clamp((t - (dive - 0.35)) / 0.5));
  const keys: [number, Cam][] = [
    [0, { position: [-3.5, 3.2, 9.5], lookAt: [-2, 2.0, -3], fov: 44 }],
    [wait + 0.75, { position: [-3.2, 3.2, 9.0], lookAt: [-2, 2.0, -3], fov: 44 }],
    [dive - 0.25, { position: [2.5, 3.4, 5.5], lookAt: [6.5, 3.0, -11.5], fov: 44 }],
    [dive + 0.6, { position: [6.5, 3.0, -9.5], lookAt: [6.5, 3.0, -14], fov: 70 }],
  ];
  const cam = camPath(t, keys);
  return (
    <Stage cam={cam} shake={shakeAt(t, [wait], 0.12, 8)} background="#2a1418" fog={{ color: "#3a1e24", near: 14, far: 46 }}
      sun={{ position: [6, 14, 10], target: [0, 0, -3], intensity: 2.2, size: 16 }} hemi={{ sky: "#ffd6d0", ground: "#5a2a2a", intensity: 1.2 }} ambient={0.3} focus={null} bloom={0.22}>
      <Ground kind="concrete" rep={18} color="#b9a8a4" size={80} />
      <mesh position={[0, 8, -12]} receiveShadow><planeGeometry args={[60, 18]} /><meshStandardMaterial color="#d9827f" roughness={0.7} /></mesh>
      {[-16, -8, 0, 13, 20].map((x) => <mesh key={x} position={[x, 8, -11.6]} scale={[0.7, 18, 0.7]} castShadow><cylinderGeometry args={[1, 1, 1, 12]} /><meshStandardMaterial color="#c96c6a" roughness={0.6} /></mesh>)}
      <Sign lines={["SOLID WASTE", "DEPARTMENT"]} w={7} h={2} bg="#4e342e" fg="#ffd43b" border="#ffd43b" position={[-3, 8.2, -11.5]} emissive={0.2} />
      <Conveyor position={[-2, 0, -3]} length={14} t={tw} />
      <Instanced geometry={poopGeometry()} material={poopMat()} count={7} deps={[Math.round(Math.min(t, wait) * 60)]} at={(i, m) => compose(m, [px(i) - 9, 0.72, -3], [0, i * 1.3 + tw, 0], 0.62)} />
      <Toon look={WORKER(0)} t={t} seed={71} position={[-4.5 + Math.min(t, wait) * 0.9, 0, 0.6]} rotation={t > wait + 0.9 ? 0.9 : Math.PI / 2} scale={0.75}
        face={t > wait + 0.9 ? FACES.grin : FACES.happy} pose={{ walk: Math.min(t, wait) * 1.2, stride: t < wait ? 1 : 0, armR: t > wait + 0.9 ? [-1.6, -0.8, 0.1] : [-1.2, 0, 0.6], armL: [-1.2, 0, 0.6] }} />
      <Toon look={WORKER(2)} t={t} seed={72} position={[0.8, 0, -0.6]} rotation={t > wait + 1.1 ? 1.0 : -0.3} scale={0.75} face={FACES.shock} pose={{ armR: [-1.5, -0.7, 0.1], armL: [0.1, 0.1, 0.3] }} />
      {/* the liquid-division door: golden light behind sliding hazard doors */}
      <group position={[6.5, 0, -11.55]}>
        <mesh position={[0, 3, -0.05]}><planeGeometry args={[4, 6]} /><meshStandardMaterial color="#ffe27a" emissive="#ffc400" emissiveIntensity={1.4} /></mesh>
        {[-1, 1].map((s) => <mesh key={s} material={mat("#ffca28", 0.45, 0.4)} position={[s * (1 + open * 2), 3, 0.05]} scale={[2, 6, 0.15]} castShadow><boxGeometry /></mesh>)}
        {[-1, 1].map((s) => <mesh key={`f${s}`} material={mat("#263238", 0.5, 0.5)} position={[s * 2.2, 3.2, 0.1]} scale={[0.4, 6.4, 0.4]}><boxGeometry /></mesh>)}
        <Sign lines={["LIQUID", "DIVISION"]} w={4.4} h={1.6} bg="#f6c52e" fg="#3e2723" border="#3e2723" position={[0, 7.3, 0.12]} emissive={0.35} />
        <Beacon position={[2.7, 6.6, 0.4]} t={t} on={ramp(t, wait + 0.8, wait + 1.1)} />
        <Beacon position={[-2.7, 6.6, 0.4]} t={t + 0.4} on={ramp(t, wait + 0.8, wait + 1.1)} />
      </group>
    </Stage>
  );
};

export const Liquid: React.FC = () => {
  const t = useT();
  const dive = B("dive"), facility = B("facility"), button = B("button"), fillT = B("fill"), reveal = B("reveal"), shake = B("shake"), signT = B("sign");
  const outsideAt = C.line("l5").words[0].start - 0.55; // cut outside just before "You're not a person anymore"
  if (t < facility - 0.35) {
    return (
      <AbsoluteFill>
        <SolidFloor t={t} />
        <Flash t={t} at={dive + 0.25} dur={0.5} color="#ffe27a" peak={0.95} />
        <PopText t={t} at={B("wait")} until={dive} y={300} size={110} color="#fff" rot={-4}>WAIT.</PopText>
      </AbsoluteFill>
    );
  }
  if (t < outsideAt) {
    // ---- inside the golden facility ----
    const fill = easeInOut(clamp((t - fillT) / (reveal - fillT)));
    const wallDrop = easeInOut(clamp((t - reveal) / 0.8));
    const giant = easeInOut(clamp((t - reveal - 0.3) / (outsideAt - 0.65 - reveal - 0.3)));
    const managerTalk = C.mouth("manager", t);
    const raise = ramp(t, button - 0.45, button - 0.12), slam = ramp(t, button - 0.06, button);
    const armR: [number, number, number] = slam > 0 ? [-1.1 + (1 - slam) * -1.5, 0.15, 0.2] : [-0.6 - raise * 2.2, 0.15, 0.3 + raise * 0.4];
    const btnPress = t > button && t < button + 0.25 ? 0.5 : 1;
    const m0 = C.line("l3").words[0].start - 0.04, m1 = C.line("l3").end + 0.18; // manager close-up spans his line
    const keys: [number, Cam][] = [
      [facility - 0.35, { position: [0, 4.6, 14], lookAt: [0, 3.2, -8], fov: 62 }],
      [facility + 0.7, { position: [1.4, 3.6, 10.5], lookAt: [0, 2.6, -6], fov: 48 }],
      [m0 - 0.25, { position: [1.8, 3.2, 8.5], lookAt: [0, 2.4, -4], fov: 46 }],
      [m0, { position: [1.5, 3.5, 8.6], lookAt: [0, 1.6, 1.6], fov: 38 }],
      [m1 - 0.25, { position: [1.1, 3.4, 7.9], lookAt: [0, 1.55, 1.6], fov: 38 }],
      [m1, { position: [0, 3.0, 6.5], lookAt: [0, 2.8, -8], fov: 46 }],
      [reveal, { position: [0, 4.2, 0.5], lookAt: [0, 3.4, -14], fov: 48 }],
      [reveal + 1.6, { position: [0, 13, 22], lookAt: [0, 10.5, -26], fov: 54 }],
      [outsideAt, { position: [0, 14, 24], lookAt: [0, 11, -26], fov: 54 }],
    ];
    let cam = camPath(t, keys);
    if (t >= m0 - 0.25 && t < m0) cam = keys[2][1];
    if (t >= m1 - 0.25 && t < m1) cam = keys[4][1];
    const tanks: [number, number][] = [[-3.4, -3], [3.4, -3], [-3.4, -8], [3.4, -8], [-3.4, -13], [3.4, -13]];
    return (
      <AbsoluteFill>
        <Stage cam={cam} shake={shakeAt(t, [button], 0.2, 7) + (t > reveal + 0.8 ? 0.04 : 0)} background="#3a2a12" fog={{ color: "#5a4220", near: 26, far: 90 }}
          sun={{ position: [7, 20, 12], target: [0, 0, -8], intensity: 2.2, size: 24, color: "#fff4dc" }} hemi={{ sky: "#fff1c8", ground: "#6a5030", intensity: 0.9 }} ambient={0.18} exposure={0.88}
          focus={t >= m0 && t < m1 ? [0, 1.8, 1.6] : null} bloom={0.08}>
          <Ground kind="tiles" rep={26} color="#d8c7a4" size={120} rough={0.45} />
          {/* side walls with gold trim */}
          {[-1, 1].map((s) => (
            <group key={s} position={[s * 7.5, 0, -8]}>
              <mesh material={mat("#d9c39a", 0.7)} position={[0, 5, 0]} scale={[0.4, 10, 26]} receiveShadow><boxGeometry /></mesh>
              {[-10, -5, 0, 5, 10].map((z) => <mesh key={z} material={mat("#ffc83a", 0.2, 0.9)} position={[-s * 0.25, 5, z]} scale={[0.12, 10, 0.3]}><boxGeometry /></mesh>)}
            </group>
          ))}
          {/* back wall that drops into the floor on the reveal */}
          <group position={[0, -wallDrop * 10.5, -19]}>
            <mesh material={mat("#cdb48a", 0.7)} position={[0, 5, 0]} scale={[15.4, 10, 0.4]} receiveShadow castShadow><boxGeometry /></mesh>
            <Sign lines={["LIQUID PRODUCTION", "DEPARTMENT"]} w={9} h={2.2} bg="#3e2723" fg="#ffd43b" border="#ffd43b" position={[0, 7.4, 0.25]} emissive={0.25} />
            <Sign lines={["KIDNEY-FILTERED", "100% HOMEMADE"]} w={4.4} h={1.6} bg="#fff8e1" fg="#5a3200" border="#5a3200" position={[-4.2, 3.4, 0.25]} />
            <Sign lines={["STAY", "HYDRATED"]} w={3} h={1.5} bg="#1565c0" fg="#fff" position={[4.6, 3.4, 0.25]} />
          </group>
          {/* the colossal lifetime reservoir behind it */}
          {t > reveal - 0.1 ? (
            <group position={[0, 0, -32]}>
              <Tank level={giant} height={24} radius={9} t={t} bubbles={40} />
            </group>
          ) : null}
          {/* production tanks + glass pipework */}
          {tanks.map(([x, z], i) => <Tank key={i} position={[x, 0, z]} level={0.06 + fill * (0.86 - (i % 3) * 0.05)} height={4.6} radius={1.35} t={t + i} />)}
          {[-1, 1].map((s) => <Pipe key={s} points={[[s * 3.4, 4.7, -15], [s * 3.4, 6.2, -10], [s * 2.0, 6.6, -5.5], [s * 3.4, 4.7, -2.6]]} radius={0.26} glass flow={ramp(t, fillT - 0.2, fillT + 0.3)} t={t * 1.4} />)}
          <Pipe points={[[-3.4, 6.2, -10], [0, 7.6, -10], [3.4, 6.2, -10]]} radius={0.22} glass flow={ramp(t, fillT, fillT + 0.4)} t={t * 1.4} />
          {fill > 0 ? <Puffs t={t} origin={[0, 7.6, -10]} count={8} spread={1} rise={3} size={1.3} color="#fff6d0" opacity={0.45} /> : null}
          {/* control console + manager */}
          <group position={[0, 0, 2.3]}>
            <mesh material={mat("#37474f", 0.4, 0.6)} position={[0, 0.55, 0]} scale={[2.2, 1.1, 0.9]} castShadow receiveShadow><boxGeometry /></mesh>
            <mesh material={mat("#263238", 0.3, 0.6)} position={[0, 1.15, -0.05]} rotation={[-0.45, 0, 0]} scale={[2.2, 0.12, 1.0]} castShadow><boxGeometry /></mesh>
            <mesh material={mat("#cfd8dc", 0.3, 0.8)} position={[0, 1.22, 0.05]} rotation={[-0.45, 0, 0]} scale={[0.42, 0.06, 0.42]}><cylinderGeometry args={[1, 1, 1, 24]} /></mesh>
            <mesh material={mat("#e53935", 0.25, 0, { clearcoat: 1, emissive: "#ff1744", emissiveIntensity: t > button ? 0.8 : 0.25 })} position={[0, 1.32 * btnPress + 1.22 * (1 - btnPress), 0.0]} rotation={[-0.45, 0, 0]} scale={[0.32, 0.18 * btnPress, 0.32]}><sphereGeometry args={[1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>
            {[-0.75, -0.5, 0.5, 0.75].map((x, i) => <mesh key={x} material={mat(["#43a047", "#fdd835", "#1e88e5", "#43a047"][i], 0.3, 0, { emissive: ["#43a047", "#fdd835", "#1e88e5", "#43a047"][i], emissiveIntensity: 0.6 + Math.sin(t * 5 + i) * 0.4 })} position={[x, 1.2, 0.05]} scale={0.07}><sphereGeometry args={[1, 10, 8]} /></mesh>)}
            <Sign lines={["DO NOT PRESS"]} w={1.2} h={0.32} bg="#fff" fg="#c62828" position={[0, 0.85, 0.46]} />
          </group>
          <Toon look={MANAGER} t={t} seed={73} position={[0, 0, 1.4]} rotation={0}
            face={{ ...(t > button ? FACES.grin : FACES.stern), open: managerTalk * 0.95 }}
            pose={{ armR, armL: t < button ? [-0.9, 0.3, 1.3] : [-2.6, 0.4, 0.3], lean: slam * 0.15, head: [0, 0.08, 0] }} />
          {[0, 1].map((i) => <Toon key={i} look={WORKER(i + 1)} t={t} seed={74 + i} position={[i ? 5.2 : -5.2, 0, -5.5]} rotation={i ? -0.9 : 0.9} scale={0.75}
            face={t > fillT ? FACES.grin : FACES.neutral} pose={{ armR: t > fillT ? [-2.7 + Math.sin(t * 8 + i) * 0.3, 0.3, 0.2] : [0, 0.1, 0.3], armL: [-0.2, 0.1, 0.5], hop: t > fillT && t < reveal ? Math.abs(Math.sin(t * 6 + i)) * 0.15 : 0 }} />)}
        </Stage>
        <Flash t={t} at={button} dur={0.3} color="#ff1744" peak={0.3} />
        <Flash t={t} at={facility - 0.35} dur={0.4} color="#ffe27a" peak={0.8} />
        <Equation t={t} y={190} until={outsideAt + 0.3} size={58} rows={[
          { at: C.word("l4", "1.4"), text: <><Y>1.4 L</Y> × 365 days × <Y>80</Y> years</> },
          { at: C.word("l4", "40,880"), text: <>= <Y>40,880 L</Y> of urine</>, big: true },
        ]} />
        <Counter t={t} from={0} to={FACTS.urineL} a={fillT} b={reveal + 1.8} y={1180} size={92} at={fillT} until={outsideAt + 0.2} suffix=" L" />
        <Footnote t={t} at={fillT + 0.6} until={outsideAt} y={1245}>Assumed 1.4 L/day (median ≈ 1.42 L/day, Rose et al. 2015)</Footnote>
      </AbsoluteFill>
    );
  }
  // ---- outside: the water tower lands next to Bob ----
  const drop = (() => { const k = clamp((t - (shake - 0.3)) / 0.3); return k * k; })();
  const sign = clamp((t - signT) / 0.5);
  const promoted = t > signT;
  const k = clamp((t - outsideAt) / (C.duration - outsideAt));
  const cam: Cam = { position: [3.3 - k * 0.5, 1.8 + k * 0.5, 12.6 + k * 1.2], lookAt: [0.3, 6.6, -2], fov: 58 };
  const flow = ramp(t, signT + 0.2, signT + 0.6);
  return (
    <AbsoluteFill>
      <Stage cam={cam} shake={shakeAt(t, [shake], 0.55, 4)} sky={{ top: "#3b82e6", mid: "#bfe3ff", bot: "#e9f3d8" }} fog={{ color: "#d8ecff", near: 40, far: 120 }}
        sun={{ position: [10, 20, 14], target: [0, 0, -3], intensity: 2.6, size: 18 }} hemi={{ sky: "#d6ebff", ground: "#6f8f50", intensity: 1.0 }} focus={null} bloom={0.12}>
        <Ground kind="grass" rep={40} />
        <WaterTower position={[-1.6, 0, -4]} drop={drop} sign={sign} t={t} />
        <House position={[9, 0, -12]} rotation={[0, -0.5, 0]} lit={0.2 + flow * 0.8} />
        <House position={[-11, 0, -14]} rotation={[0, 0.5, 0]} wall="#c5e1a5" roof="#1565c0" lit={0.2 + flow * 0.8} />
        <House position={[2, 0, -24]} wall="#ffccbc" roof="#6d4c41" lit={0.2 + flow * 0.8} />
        <Tree position={[6, 0, 2]} scale={1.1} />
        <Tree position={[-7.5, 0, 3]} scale={1.3} color="#388e3c" />
        <Pipe points={[[-1.6, 0.3, -4], [3, 0.3, -7], [7, 0.3, -10.5]]} radius={0.22} glass flow={flow} t={t * 1.5} />
        <Pipe points={[[-1.6, 0.3, -4], [-6, 0.3, -9], [-9.5, 0.3, -12.5]]} radius={0.22} glass flow={flow} t={t * 1.5} />
        <Pipe points={[[-1.6, 0.3, -4], [0.5, 0.3, -14], [2, 0.3, -21.5]]} radius={0.22} glass flow={flow} t={t * 1.5} />
        {t > shake ? <Puffs t={t} t0={shake} origin={[-1.6, 0.4, -4]} count={12} spread={7} rise={1.6} size={3} life={1.4} color="#e8e0d0" opacity={0.8} /> : null}
        {promoted ? <Puffs t={t} t0={signT} origin={[2.4, 2.2, 5.5]} count={8} spread={1.2} rise={1} size={1.2} life={0.7} opacity={0.75} /> : null}
        <Toon look={{ ...BOB("adult"), hardhat: promoted ? "#1565c0" : null }} t={t} seed={75} position={[2.4, 0, 5.5]} rotation={-0.35}
          face={promoted ? FACES.proud : t > shake ? FACES.shock : FACES.meh}
          pose={{ hop: t > shake && t < shake + 0.35 ? Math.sin(((t - shake) / 0.35) * Math.PI) * 0.5 : 0, armL: promoted ? [0.1, 0.1, 0.4] : t > shake ? [-0.4, 0.9, 0.6] : [0.1, 0.1, 0.3], armR: promoted ? [-2.4, -0.5, 1.9] : t > shake ? [-0.4, 0.9, 0.6] : [0.1, 0.1, 0.3], head: [0.25, t > shake && !promoted ? -0.25 : 0, 0] }} />
      </Stage>
      <Flash t={t} at={outsideAt} dur={0.25} color="#fff" peak={0.6} />
    </AbsoluteFill>
  );
};
