// SCENE 11 — Sanitation saves the day. A flush, a dive down the drain, a cut-away street with
// the sewer underneath (the neighbour is fine), then a tour of a treatment plant: screens
// catch the junk, microbes eat the organic waste, UV disinfects, digesters turn sludge into
// biogas and the town lights come on. Prof. Poopstein and Bob discuss Bob's energy potential.
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, camPath } from "../components/three/Stage";
import { Toon, BOB, PROF, NEIGHBOUR, FACES, mat } from "../components/three/Toon";
import { Toilet, Ground, House, Pipe, Sign, Duck, Tree, Puffs, LiveSign, chromeMat, blob, poopGeometry, poopMat, Instanced, compose } from "../components/three/props";
import { Bacterium } from "./S10Science";
import { cues, useT } from "../lib/timeline";
import { clamp, easeInOut, mulberry32 } from "../lib/math";
import { Flash, PopText, Pin, Footnote } from "../components/overlay";
import { makeProjector } from "../lib/projection";

const C = cues("sewer");
const B = C.beat;
type V3 = [number, number, number];

const Water: React.FC<{ pos: V3; size: [number, number]; color: string; t: number; emissive?: number }> = ({ pos, size, color, t, emissive = 0 }) => (
  <mesh position={pos} rotation={[-Math.PI / 2, 0, 0]}>
    <planeGeometry args={size} />
    <meshPhysicalMaterial color={color} roughness={0.12} clearcoat={1} emissive={color} emissiveIntensity={emissive + 0.04 * Math.sin(t * 3)} />
  </mesh>
);

/** Concrete basin (open box) with walls; inner water surface at `level`. */
const Basin: React.FC<{ pos: V3; w: number; d: number; h?: number; water: string; t: number; emissive?: number }> = ({ pos, w, d, h = 1.2, water, t, emissive }) => (
  <group position={pos}>
    {[[0, -d / 2, w + 0.4, 0.2], [0, d / 2, w + 0.4, 0.2]].map(([x, z, sx, sz], i) => <mesh key={i} material={mat("#b9b4aa", 0.85)} position={[x, h / 2, z]} scale={[sx, h, sz]} castShadow receiveShadow><boxGeometry /></mesh>)}
    {[[-w / 2, 0], [w / 2, 0]].map(([x, z], i) => <mesh key={`s${i}`} material={mat("#b9b4aa", 0.85)} position={[x, h / 2, z]} scale={[0.2, h, d]} castShadow receiveShadow><boxGeometry /></mesh>)}
    <Water pos={[0, h * 0.8, 0]} size={[w - 0.1, d - 0.1]} color={water} t={t} emissive={emissive} />
  </group>
);

const Digester: React.FC<{ pos: V3; glow: number }> = ({ pos, glow }) => (
  <group position={pos}>
    <mesh material={mat("#cfd8dc", 0.25, 0.85)} position={[0, 3.6, 0]} scale={[2.2, 3.4, 2.2]} castShadow receiveShadow><sphereGeometry args={[1, 40, 28]} /></mesh>
    {[0, 1, 2, 3].map((i) => <mesh key={i} material={mat("#78909c", 0.4, 0.6)} position={[Math.cos(i * 1.57 + 0.78) * 1.5, 0.6, Math.sin(i * 1.57 + 0.78) * 1.5]} scale={[0.2, 1.2, 0.2]}><cylinderGeometry args={[1, 1, 1, 10]} /></mesh>)}
    <mesh material={mat("#ffca28", 0.4, 0.3, { emissive: "#ffca28", emissiveIntensity: glow * 0.6 })} position={[0, 3.6, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[2.22, 2.22, 1]}><torusGeometry args={[1, 0.04, 8, 48]} /></mesh>
  </group>
);

export const Sewer: React.FC = () => {
  const t = useT();
  const flush = B("flush"), pipeT = B("pipe"), plant = B("plant"), screen = B("screen"), microbes = B("microbes"), uv = B("uv"), dig = B("digester"), power = B("power");
  const w4 = C.line("w4"), w5 = C.line("w5"), w6 = C.line("w6");
  const phase = t < pipeT ? "bath" : t < plant ? "cutaway" : "plant";
  const tex = useMemo(() => blob(), []);
  const bubbles = useMemo(() => { const r = mulberry32(17); return Array.from({ length: 40 }, () => [r() * 5.6 - 2.8, r() * 3.6 - 1.8, r(), r()]); }, []);
  let cam: Cam;
  let content: React.ReactNode;
  let overlay: React.ReactNode = null;
  let env: "in" | "out" = "out";
  if (phase === "bath") {
    env = "in";
    const k = easeInOut(clamp((t - (pipeT - 0.45)) / 0.45));
    cam = { position: [0, 2.3 - k * 1.5, 1.2 - k * 1.1], lookAt: [0, 0.55, -0.05], fov: 52 + k * 25 };
    const sw = Math.max(0, t - flush);
    content = (
      <>
        <Ground kind="tiles" rep={10} size={20} color="#e3f2fd" rough={0.4} />
        <mesh position={[0, 3, -1.4]} receiveShadow><planeGeometry args={[8, 6]} /><meshStandardMaterial map={null} color="#b3e5fc" roughness={0.4} /></mesh>
        <Toilet position={[0, 0, 0]} lid={1} />
        {/* the swirl: water disc rotating with debris spiralling inward */}
        <mesh position={[0, 0.63, 0.02]} rotation={[-Math.PI / 2, 0, -sw * 9]} scale={[1, 1.2, 1]}>
          <ringGeometry args={[0.05, 0.3, 32, 1, 0, Math.PI * 1.4]} />
          <meshStandardMaterial color="#e1f5fe" transparent opacity={0.6} />
        </mesh>
        {[0, 1, 2].map((i) => {
          const r = Math.max(0.02, 0.26 - sw * 0.2 - i * 0.03), a = sw * (8 + i * 2) + i * 2.1;
          return <mesh key={i} geometry={poopGeometry()} material={poopMat()} position={[Math.cos(a) * r, 0.62 - Math.max(0, sw - 0.8) * 0.3, Math.sin(a) * r * 1.2]} scale={0.07} />;
        })}
        <mesh material={chromeMat()} position={[0.32, 1.45, -0.42]} rotation={[0, 0, t > flush && t < flush + 0.4 ? -0.5 : 0]} scale={[0.16, 0.05, 0.05]}><boxGeometry /></mesh>
      </>
    );
  } else if (phase === "cutaway") {
    const k = clamp((t - pipeT) / (plant - pipeT));
    cam = { position: [-5 + k * 8, -0.4, 15], lookAt: [-4 + k * 8, -1.0, 0], fov: 52 };
    const neighbourHappy = t > C.word("w1", "neighbour's") - 0.2;
    content = (
      <>
        <mesh material={mat("#8d6e4f", 0.95)} position={[0, -4, -14]} scale={[90, 8, 30]} receiveShadow><boxGeometry /></mesh>
        <mesh material={mat("#6d4c33", 0.95)} position={[0, -6.5, 1.05]} scale={[90, 3, 0.1]}><boxGeometry /></mesh>
        <mesh material={mat("#5daa46", 0.9)} position={[0, -0.1, -14]} scale={[90, 0.2, 30.2]} receiveShadow><boxGeometry /></mesh>
        <House position={[-6, 0, -3.5]} wall="#ffe0b2" roof="#c62828" sign="BOB" />
        <House position={[6, 0, -3.5]} wall="#c5e1a5" roof="#1565c0" />
        <Tree position={[0, 0, -2]} scale={1.1} />
        <Pipe points={[[-6, 0.3, 1.3], [-6, -1.8, 1.3], [-5, -3.4, 1.3], [-2, -3.6, 1.3]]} radius={0.28} glass t={t * 1.5} />
        <Pipe points={[[6, 0.3, 1.3], [6, -1.8, 1.3], [5, -3.4, 1.3], [3, -3.6, 1.3]]} radius={0.28} glass t={t * 1.5} />
        <Pipe points={[[-16, -3.6, 1.3], [0, -3.7, 1.3], [16, -3.8, 1.3], [40, -4.0, 1.3]]} radius={0.55} glass t={t * 1.2} />
        <Sign lines={["MAIN SEWER →"]} w={3.2} h={0.7} bg="#263238" fg="#ffd43b" position={[1.5, -2.5, 1.4]} />
        <Toon look={NEIGHBOUR} t={t} seed={111} position={[4.2, 0, 0.2]} rotation={-0.3} face={neighbourHappy ? FACES.happy : FACES.neutral}
          pose={{ armR: neighbourHappy ? [-1.4, -0.4, 0.6] : [-0.6, 0.2, 0.8], armL: [0.1, 0.1, 0.3] }}
          holdL={<mesh material={mat("#43a047", 0.5)} position={[0, -0.1, 0.15]} scale={[0.22, 0.2, 0.3]}><boxGeometry /></mesh>} />
      </>
    );
  } else {
    // ---- the treatment plant ----
    const keys: [number, Cam][] = [
      [plant, { position: [-26, 17, 9], lookAt: [3, 0, -2], fov: 50 }],
      [screen - 0.25, { position: [-21, 11, 7], lookAt: [-3, 0.5, -1], fov: 50 }],
    ];
    if (t < screen) cam = camPath(t, keys);
    else if (t < microbes) cam = { position: [-7.6 + (t - screen) * 0.3, 2.6, 5.2], lookAt: [-10, 0.7, 0], fov: 42 };
    else if (t < uv) cam = { position: [-1.4 - (t - microbes) * 0.2, 2.8, 5.0], lookAt: [-3, 0.6, -0.4], fov: 42 };
    else if (t < dig) cam = { position: [5.8, 2.3, 4.6], lookAt: [4, 0.6, -0.5], fov: 42 };
    else if (t < w4.start - 0.25) { const q = easeInOut(clamp((t - power) / 1.0)); cam = { position: [8 - q, 3 + q * 4, 13 + q * 5], lookAt: [12, 3.5 + q * 0.5, -5 - q * 6], fov: 48 }; }
    else if (t < w5.start - 0.15) cam = { position: [9.2, 2.1, 10.8], lookAt: [9.2, 1.8, 3.6], fov: 40 };
    else if (t < w6.start - 0.15) cam = { position: [10.5, 2.0, 8.2], lookAt: [10.0, 1.9, 4.4], fov: 36 };
    else cam = { position: [9.3, 2.2, 11.2], lookAt: [9.2, 1.8, 3.6], fov: 42 };
    const lights = clamp((t - power) / 0.4);
    const renewable = t > w5.start && t < w6.start + 0.2;
    const profTalk = C.mouth("prof", t), bobTalk = C.mouth("bob", t);
    content = (
      <>
        <Ground kind="grass" rep={40} />
        <mesh material={mat("#c9c3b8", 0.9)} position={[2, 0.02, -2]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[34, 20]} /></mesh>
        {/* 1 screens */}
        <Basin pos={[-10, 0, 0]} w={2} d={9} water="#7a6a4a" t={t} />
        {Array.from({ length: 12 }, (_, i) => <mesh key={i} material={chromeMat()} position={[-10.85 + i * 0.155, 1.1, 0.6]} rotation={[0.35, 0, 0]} scale={[0.04, 1.8, 0.04]}><cylinderGeometry args={[1, 1, 1, 6]} /></mesh>)}
        <Duck position={[-10.3, 1.05, 0.95]} scale={0.32} rotation={[0.3, 0.5, 0]} />
        <mesh material={mat("#e53935", 0.8)} position={[-9.6, 1.15, 0.95]} rotation={[0.4, 0, 1.2]} scale={[0.1, 0.32, 0.1]}><capsuleGeometry args={[1, 1, 4, 8]} /></mesh>
        <mesh material={mat("#fafafa", 0.8)} position={[-10.0, 1.2, 0.9]} rotation={[0.4, 0.3, 0]} scale={[0.25, 0.02, 0.18]}><boxGeometry /></mesh>
        {/* 2 aeration tanks with microbes */}
        <Basin pos={[-3, 0, 0]} w={6} d={4} water="#8a7d4f" t={t} />
        <Basin pos={[-3, 0, -5.5]} w={6} d={4} water="#8a7d4f" t={t + 1} />
        {bubbles.map(([x, z, ph, s], i) => {
          const u = (t * (0.6 + s * 0.6) + ph) % 1;
          return <mesh key={i} material={mat("#ffffff", 0.1, 0, { transparent: true, opacity: 0.7 * (1 - u) })} position={[-3 + x, 0.97 + u * 0.18, z]} scale={0.05 + u * 0.06}><sphereGeometry args={[1, 8, 6]} /></mesh>;
        })}
        {t > microbes - 1 ? Array.from({ length: 7 }, (_, i) => <Bacterium key={i} p={[-5.2 + i * 0.75, 1.15 + Math.sin(t * 3 + i) * 0.06, 0.6 + Math.cos(i * 1.7) * 0.6]} rot={Math.sin(t * 4 + i) * 0.4} c={["#81c784", "#4db6ac", "#9575cd", "#aed581"][i % 4]} />) : null}
        <Instanced geometry={poopGeometry()} material={poopMat()} count={6} deps={[Math.round(t * 30)]} at={(i, m) => {
          const s = Math.max(0.0001, 0.18 * (1 - clamp((t - microbes - i * 0.3) / 1.2)));
          compose(m, [-4.9 + i * 0.75, 0.98, 0.1 + Math.cos(i * 1.7) * 0.6], [0, i, 0], s);
        }} />
        {/* 3 UV channel */}
        <Basin pos={[4, 0, 0]} w={1.6} d={8} water="#4fc3f7" t={t} emissive={t > uv - 0.3 ? 0.25 : 0} />
        {Array.from({ length: 5 }, (_, i) => <mesh key={i} position={[4, 1.35, -2.5 + i * 1.2]} rotation={[0, 0, Math.PI / 2]} scale={[0.07, 1.3, 0.07]}><cylinderGeometry args={[1, 1, 1, 10]} /><meshStandardMaterial color="#d1c4e9" emissive="#b388ff" emissiveIntensity={t > uv - 0.3 ? 2.2 : 0.2} /></mesh>)}
        {t > uv - 0.3 ? <pointLight position={[4, 1.8, 0]} color="#b388ff" intensity={18} distance={7} /> : null}
        {/* 4 digesters -> biogas -> generator -> power */}
        <Digester pos={[11, 0, -4]} glow={lights} />
        <Digester pos={[15.2, 0, -4]} glow={lights} />
        <Pipe points={[[11, 6.9, -4], [13, 7.8, -4], [15.2, 6.9, -4]]} radius={0.16} color="#90a4ae" />
        <Pipe points={[[13, 7.8, -4], [13.4, 6, -1], [13.4, 1.2, 1.2]]} radius={0.16} color="#90a4ae" />
        <group position={[13.6, 0, 2]}>
          <mesh material={mat("#546e7a", 0.5, 0.5)} position={[0, 1.0, 0]} scale={[2.6, 2, 2]} castShadow><boxGeometry /></mesh>
          <LiveSign text={[t > power ? "POWER: ON" : "BIOGAS"]} w={2.2} h={0.7} position={[0, 2.5, 1.02]} fg={t > power ? "#7CFC9A" : "#ffd43b"} emissive={0.7} />
        </group>
        <mesh material={mat("#78909c", 0.5, 0.6)} position={[17.5, 3, -1]} scale={[0.15, 6, 0.15]}><cylinderGeometry args={[1, 1, 1, 8]} /></mesh>
        {t > dig ? <Puffs t={t} origin={[17.5, 6.3, -1]} count={10} rate={1.4} spread={0.3} rise={1.6} size={0.7} color="#ffb74d" opacity={0.85} life={0.8} /> : null}
        {/* power line to the town */}
        {[0, 1, 2, 3].map((i) => <mesh key={i} material={mat("#6d4c41", 0.8)} position={[16 + i * 3, 2.5, -10 - i * 4]} scale={[0.12, 5, 0.12]}><cylinderGeometry args={[1, 1, 1, 8]} /></mesh>)}
        <House position={[22, 0, -24]} lit={0.15 + lights * 1.6} />
        <House position={[12, 0, -28]} wall="#c5e1a5" roof="#1565c0" lit={0.15 + lights * 1.6} />
        <House position={[2, 0, -30]} wall="#ffccbc" roof="#6d4c41" lit={0.15 + lights * 1.6} />
        <Tree position={[-14, 0, -8]} scale={1.6} />
        <Tree position={[7, 0, 7.5]} scale={1.2} color="#388e3c" />
        <Sign lines={["WASTEWATER", "TREATMENT PLANT"]} w={5} h={1.6} bg="#0d47a1" fg="#ffffff" border="#ffffff" position={[-1, 3.2, -9]} />
        <mesh material={mat("#8d6e63", 0.8)} position={[-1, 1.2, -9.05]} scale={[0.15, 2.4, 0.15]}><boxGeometry /></mesh>
        {/* Prof & Bob */}
        {t > w4.start - 0.6 ? (
          <>
            <Toon look={PROF} t={t} seed={112} position={[8.3, 0, 3.8]} rotation={0.45}
              face={{ ...(t > w6.start - 0.1 ? FACES.stern : FACES.proud), open: profTalk }}
              pose={{ armR: t < w5.start ? [-1.8, -0.3, 0.4] : t > w6.start ? [-0.9, -0.2, 1.4] : [0.1, 0.1, 0.3], armL: [-0.6, 0.2, 1.3] }} />
            <Toon look={BOB("adult")} t={t} seed={113} position={[10.1, 0, 4.2]} rotation={-0.45}
              face={{ ...(t > w6.end ? FACES.sad : renewable ? FACES.grin : FACES.happy), open: bobTalk }}
              pose={{ armL: renewable ? [-2.8, 0.5, 0.2] : [0.1, 0.1, 0.3], armR: renewable ? [-2.8, 0.5, 0.2] : [0.1, 0.1, 0.3], hop: renewable && t < w6.start ? Math.abs(Math.sin((t - w5.start) * 6)) * 0.15 : 0, squash: t > w6.end ? 0.95 : 1 }} />
            {renewable && t < w6.start + 0.1 ? (
              <>
                <pointLight position={[10.1, 2.4, 5.4]} color="#ffd43b" intensity={6} distance={5} />
                {Array.from({ length: 10 }, (_, i) => {
                  const a = i * 0.63 + t * 2, r = 0.8 + (i % 3) * 0.2;
                  return <sprite key={i} position={[10.1 + Math.cos(a) * r, 1.2 + ((t * 0.8 + i / 10) % 1) * 1.6, 4.2 + Math.sin(a) * r]} scale={0.22}><spriteMaterial map={tex} color="#ffd43b" transparent opacity={0.85} depthWrite={false} /></sprite>;
                })}
              </>
            ) : null}
          </>
        ) : null}
      </>
    );
    const P = makeProjector(cam);
    const sc = P([-10, 1.3, 0.6]), mb = P([-3.5, 1.3, 0.6]), uvp = P([4, 1.4, 0]), dg = P([11, 6.6, -4]);
    overlay = (
      <>
        <Pin t={t} at={screen + 0.1} until={microbes} x={sc.x} y={sc.y} dx={140} dy={-300} size={34} color="#ffd43b">1 · SCREENS CATCH JUNK</Pin>
        <Pin t={t} at={microbes + 0.1} until={uv} x={mb.x} y={mb.y} dx={60} dy={-300} size={34} color="#81c784">2 · MICROBES EAT ORGANIC WASTE</Pin>
        <Pin t={t} at={uv + 0.1} until={dig} x={uvp.x} y={uvp.y} dx={-60} dy={-300} size={34} color="#b388ff">3 · UV DISINFECTION</Pin>
        <Pin t={t} at={dig + 0.1} until={w4.start - 0.3} x={dg.x} y={dg.y} dx={-120} dy={-170} size={32} color="#ffd43b">4 · SLUDGE → BIOGAS → POWER</Pin>
        <Footnote t={t} at={dig + 0.3} until={w4.start - 0.3} y={1240}>Anaerobic digesters turn sewage sludge into methane-rich biogas</Footnote>
        <PopText t={t} at={w5.start + 0.9} until={w6.start} y={330} size={84} color="#7CFC9A" rot={-4}>100% RENEWABLE?</PopText>
        <PopText t={t} at={B("rimshot")} y={430} size={70} color="#fff" rot={-6}>*BA-DUM-TSS*</PopText>
      </>
    );
  }
  return (
    <AbsoluteFill>
      <Stage cam={cam} sky={env === "in" ? null : { top: "#3b82e6", mid: "#bfe3ff", bot: "#e9f3d8" }} background="#cfe8f5" fog={env === "in" ? null : { color: "#d8ecff", near: 50, far: 140 }}
        sun={{ position: [10, 20, 14], target: [2, 0, -3], intensity: 2.6, size: phase === "plant" ? 26 : 20 }} hemi={{ sky: "#d6ebff", ground: "#8a8060", intensity: 1.0 }}
        focus={phase === "plant" && t > w4.start - 0.25 ? [9.2, 1.8, 4] : null} bloom={0.1}>
        {content}
      </Stage>
      {overlay}
      <Flash t={t} at={pipeT - 0.05} dur={0.3} color="#0d1b2a" peak={0.9} />
      <Flash t={t} at={plant} dur={0.3} color="#ffffff" peak={0.6} />
      <Flash t={t} at={screen} dur={0.15} peak={0.3} />
      <Flash t={t} at={microbes} dur={0.15} peak={0.3} />
      <Flash t={t} at={uv} dur={0.25} color="#b388ff" peak={0.45} />
      <Flash t={t} at={dig} dur={0.15} peak={0.3} />
      <Flash t={t} at={power} dur={0.3} color="#fff59d" peak={0.5} />
    </AbsoluteFill>
  );
};
