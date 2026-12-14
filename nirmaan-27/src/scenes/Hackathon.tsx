/**
 * SCENE 3 — THE HACKATHON (0:09–0:14, frames 540–839)
 * A bevelled AI microprocessor floats above an abstract motherboard; energy leaves its pins and propagates along
 * the traces into an organised grid of workflow nodes. NATIONAL-LEVEL HACKATHON / AI × WORKFLOW AUTOMATION,
 * with INNOVATORS FROM ACROSS INDIA as a quiet second line. Exit: the camera dives into a glowing node.
 */
import { RoundedBox } from "@react-three/drei";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../animations/easing";
import { clamp, inv, lerp, tween } from "../animations/interp";
import { Board, Chip, FrontStrips, polyLen, routeTraces } from "../components/Chip";
import { Glow, Particles, V3 } from "../components/fx3d";
import { gradText, Label, RevealLine } from "../components/Kinetic";
import { Flare, Grain } from "../components/Overlays";
import { CamKey, Stage3D } from "../components/Stage3D";
import { SCENES, wordAt } from "../config/timeline";
import { COLORS, FONTS } from "../config/theme";

const D = SCENES.hackathon.dur; // 300
const T = {
  national: wordAt("hackathon", "national"),
  ai: wordAt("hackathon", "ai"),
  and: wordAt("hackathon", "and"),
  workflow: wordAt("hackathon", "workflow"),
  automation: wordAt("hackathon", "automation"),
  hack: wordAt("hackathon", "hackathon"),
  dive: 236,
};

// workflow nodes: an organised grid on the board, in four lanes leaving the chip
const NODES: [number, number][] = [];
for (const z of [-2.6, -4.0, -5.4, -6.8]) for (const x of [-2.4, -0.8, 0.8, 2.4]) NODES.push([x, z]);
for (const z of [2.4, 3.6]) for (const x of [-2.4, 2.4]) NODES.push([x, z]);
for (const x of [-3.8, 3.8]) for (const z of [-0.8, 0.8]) NODES.push([x, z]);
const TARGET = 6; // the node the camera dives into ([0.8, -4.0])

const WorkflowNode: React.FC<{ pos: [number, number]; lit: number; hot: number }> = ({ pos, lit, hot }) => (
  <group position={[pos[0], 0.06, pos[1]]}>
    <RoundedBox args={[0.62, 0.1, 0.38]} radius={0.04} smoothness={3}>
      <meshPhysicalMaterial color="#1B1038" roughness={0.3} metalness={0.4} clearcoat={0.8} emissive={new THREE.Color(COLORS.violet)} emissiveIntensity={0.15 + 1.6 * lit + 2.5 * hot} />
    </RoundedBox>
    <mesh position={[0, 0.056, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[0.4, 0.06]} />
      <meshBasicMaterial color={new THREE.Color(COLORS.gold).multiplyScalar(0.3 + 2.2 * lit)} toneMapped={false} />
    </mesh>
    {lit > 0.01 && <Glow pos={[0, 0.12, 0]} size={0.5 + 1.2 * hot} color={hot > 0.3 ? COLORS.orange : COLORS.violet} opacity={0.3 + 0.5 * hot} />}
  </group>
);

export const Hackathon: React.FC = () => {
  const f = useCurrentFrame();
  const traces = useMemo(() => routeTraces(NODES, 3), []);
  // extra decorative traces that run off into the distance
  const deco = useMemo(() => routeTraces(Array.from({ length: 22 }, (_, i) => [Math.cos(i * 2.39) * (8 + (i % 5)), Math.sin(i * 2.39) * (8 + (i % 4))] as [number, number]), 7), []);
  const ends = useMemo(() => traces.map(polyLen), [traces]);
  const front = Math.max(0, f - T.national + 6) * 0.055;

  const target: V3 = [NODES[TARGET][0], 0.06, NODES[TARGET][1]];
  const cam: CamKey[] = [
    { f: 0, pos: [2.6, 2.6, 3.9], at: [0, 1.15, 0], fov: 30 },
    { f: 110, pos: [1.0, 3.8, 5.2], at: [0, 1.45, -0.7], fov: 32 },
    { f: T.dive, pos: [0.1, 5.8, 5.4], at: [0.1, 2.0, -2.0], fov: 34 },
    { f: D, pos: [target[0], 0.55, target[2] + 0.75], at: target, fov: 38, e: ease.in },
  ];
  const sweep = tween(f, 0, 120, ease.inOut);
  const coreGlow = 0.35 + 0.65 * tween(f, T.national - 10, T.national + 30);
  const dive = ease.in(inv(T.dive, D, f));
  const flareIn = 1 - ease.out(inv(0, 20, f));
  const textOut = ease.in(inv(T.dive - 4, T.dive + 22, f));

  const big: React.CSSProperties = { fontFamily: FONTS.sans, fontWeight: 800, letterSpacing: "-0.025em", lineHeight: 1, color: COLORS.white, textAlign: "center" };
  return (
    <AbsoluteFill style={{ background: COLORS.inkDeep }}>
      <Stage3D cam={cam} bg="#0A0518" fog={["#0A0518", 5, 13]} exposure={1.05} fx={{ bloom: 0.85, threshold: 0.62, radius: 0.55, vignette: 0.6 }}>
        <ambientLight intensity={0.15} />
        <spotLight position={[1.5, 6, 2.5]} angle={0.32} penumbra={0.9} intensity={34} color="#F2E6FF" />
        <pointLight position={[lerp(-3, 3, sweep), 1.4, 1.6]} intensity={14} color={COLORS.gold} distance={6} />
        <pointLight position={[-2.5, 0.8, -1.5]} intensity={8} color={COLORS.violet} distance={7} />
        <Board />
        <FrontStrips polys={deco} front={front * 0.8} width={0.025} baseA={0.25} />
        <FrontStrips polys={traces} front={front} width={0.04} />
        {NODES.map((n, i) => {
          const lit = clamp((front - ends[i]) / 0.5);
          const hot = Math.exp(-Math.max(0, front - ends[i]) / 0.8) * (front > ends[i] ? 1 : 0) + (i === TARGET ? dive * 2 : 0);
          return <WorkflowNode key={i} pos={n} lit={lit} hot={hot} />;
        })}
        <group position={[0, 0.5 + 0.05 * Math.sin(f / 30), 0]} rotation={[0, 0.25 - f * 0.0006, 0]} scale={0.72}>
          <Chip glow={coreGlow} core={coreGlow} />
        </group>
        <Glow pos={[0, 0.05, 0]} size={4.2} color={COLORS.violet} opacity={0.25 * coreGlow} />
        <Particles count={220} box={[12, 4, 14]} center={[0, 1.6, -2]} size={1.2} opacity={0.5} color="#D9C2FF" color2={COLORS.violet} seed={11} />
      </Stage3D>

      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(8,4,18,0.82) 0%, rgba(8,4,18,0.55) 38%, rgba(8,4,18,0) 56%, rgba(8,4,18,0) 70%, rgba(8,4,18,0.7) 86%)", opacity: 1 - textOut }} />
      <div style={{ position: "absolute", top: 300, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", opacity: 1 - textOut, transform: `translateY(${-60 * textOut}px)` }}>
        <Label text="NATIONAL-LEVEL HACKATHON" at={T.national - 4} size={32} track={0.3} weight={700} color={COLORS.gold} />
        <div style={{ height: 34 }} />
        <RevealLine at={T.ai - 4} dur={24} style={{ ...big, fontSize: 230, fontWeight: 900 }}>
          <span style={{ ...gradText("white"), filter: "drop-shadow(0 0 36px rgba(119,58,255,0.65))" }}>AI</span>
        </RevealLine>
        <div style={{ fontFamily: FONTS.display, fontSize: 84, color: COLORS.gold, lineHeight: 1, margin: "4px 0 10px", opacity: tween(f, T.and - 2, T.and + 16), transform: `scale(${lerp(0.6, 1, tween(f, T.and - 2, T.and + 20, ease.backOut))}) rotate(${lerp(-90, 0, tween(f, T.and - 2, T.and + 20))}deg)` }}>×</div>
        <RevealLine at={T.workflow - 4} style={{ ...big, fontSize: 100 }}>WORKFLOW</RevealLine>
        <RevealLine at={T.automation - 4} style={{ ...big, fontSize: 100 }}>
          <span style={gradText("energy")}>AUTOMATION</span>
        </RevealLine>
      </div>
      <div style={{ position: "absolute", top: 1500, width: 1080, display: "flex", justifyContent: "center", opacity: 1 - textOut }}>
        <Label text="INNOVATORS FROM ACROSS INDIA" at={T.hack - 6} size={28} track={0.3} weight={600} color="rgba(248,245,255,0.82)" />
      </div>

      <Flare level={Math.max(flareIn * 0.85, ease.in(inv(D - 22, D, f)))} color="#E9D8FF" />
      <Grain opacity={0.04} />
    </AbsoluteFill>
  );
};
