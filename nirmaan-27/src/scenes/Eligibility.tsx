/**
 * SCENE 7 — WHO CAN JOIN (0:33–0:38, frames 1980–2279)
 * Three luminous hexagonal glass modules (no people): one lights alone on "solo", two more glide in and lock into a
 * honeycomb on "team up", and the cluster pulses as eligibility widens to every college and every skill level.
 * YOUR IDEAS. / YOUR TEAM. and the five eligibility rules with line icons. Exit: an energy wave into the finale.
 */
import { GraduationCap, MapPin, Shuffle, User, Users } from "lucide-react";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../animations/easing";
import { inv, lerp, tween } from "../animations/interp";
import { Glow, Particles, V3 } from "../components/fx3d";
import { gradText, RevealLine } from "../components/Kinetic";
import { EnergyWave, Grain } from "../components/Overlays";
import { CamKey, Stage3D } from "../components/Stage3D";
import { BackdropQuad } from "../components/FlowBackdrop";
import { EVENT } from "../config/event";
import { SCENES, wordAt } from "../config/timeline";
import { COLORS, FONTS } from "../config/theme";

const D = SCENES.eligibility.dur; // 300
const T = {
  solo: wordAt("eligibility", "solo") - 4,
  team: wordAt("eligibility", "team") - 4,
  colleges: wordAt("eligibility", "colleges") - 6,
  skill: wordAt("eligibility", "skill") - 6,
  wave: D - 34,
};

const R = 0.62; // hex circumradius
const W3 = Math.sqrt(3) * R; // flat-to-flat distance for a pointy-top honeycomb
const HOME: V3[] = [
  [0, 0, 0],
  [-W3 / 2, -1.5 * R, 0],
  [W3 / 2, -1.5 * R, 0],
];
const FROM: V3[] = [
  [0, 0, 0],
  [-3.2, -2.4, -2.5],
  [3.2, -2.0, -2.2],
];

const HexModule: React.FC<{ pos: V3; on: number; pulse: number; spin: number; tint: string }> = ({ pos, on, pulse, spin, tint }) => {
  const edges = useMemo(() => new THREE.EdgesGeometry(new THREE.CylinderGeometry(R * 0.97, R * 0.97, 0.34, 6, 1)), []);
  return (
    <group position={pos} rotation={[Math.PI / 2, spin, 0]}>
      <mesh>
        <cylinderGeometry args={[R * 0.97, R * 0.97, 0.34, 6, 1]} />
        <meshPhysicalMaterial color="#B9A2FF" transparent opacity={0.22 + 0.12 * on} roughness={0.1} clearcoat={1} clearcoatRoughness={0.05} metalness={0.1} envMapIntensity={1.5} depthWrite={false} />
      </mesh>
      <lineSegments geometry={edges}>
        <lineBasicMaterial color={new THREE.Color(tint).multiplyScalar(0.5 + 1.1 * on + 0.8 * pulse)} transparent opacity={0.5 + 0.5 * on} toneMapped={false} />
      </lineSegments>
      {/* luminous core */}
      <mesh position={[0, 0, 0]}>
        <cylinderGeometry args={[R * 0.42, R * 0.42, 0.2, 6, 1]} />
        <meshBasicMaterial color={new THREE.Color(tint).multiplyScalar(0.18 + 0.62 * on + 0.45 * pulse)} toneMapped={false} />
      </mesh>
    </group>
  );
};

const ROWS = [
  { t: EVENT.team.size, icon: Users, at: "team" as const },
  { t: EVENT.team.solo, icon: User, at: "solo" as const },
  { t: EVENT.team.crossCollege, icon: Shuffle, at: "team2" as const },
  { t: EVENT.team.eligibility, icon: MapPin, at: "colleges" as const },
  { t: EVENT.team.skill, icon: GraduationCap, at: "skill" as const },
];

export const Eligibility: React.FC = () => {
  const f = useCurrentFrame();
  const join = ease.inOut(inv(T.team, T.team + 50, f));
  const lockFlash = Math.exp(-Math.max(0, f - (T.team + 50)) / 10) * (f >= T.team + 50 ? 1 : 0);
  const widen = Math.exp(-Math.max(0, f - T.colleges) / 16) * (f >= T.colleges ? 1 : 0) + Math.exp(-Math.max(0, f - T.skill) / 16) * (f >= T.skill ? 1 : 0);
  const on0 = tween(f, T.solo, T.solo + 14);
  const on12 = tween(f, T.team + 30, T.team + 54);
  const cam: CamKey[] = [
    { f: 0, pos: [0.6, -0.9, 13.6], at: [0, -1.32, 0], fov: 32 },
    { f: D, pos: [-0.6, -0.7, 12.4], at: [0, -1.3, 0], fov: 32 },
  ];
  const spin = (i: number) => (1 - join) * (i === 0 ? 0 : i === 1 ? 1.4 : -1.2) + Math.sin(f * 0.02 + i) * 0.03;
  const rowAt = { team: T.team + 8, solo: T.solo + 8, team2: T.team + 38, colleges: T.colleges, skill: T.skill };
  const sceneY = 0; // cluster sits in the upper-middle band of the frame
  return (
    <AbsoluteFill style={{ background: COLORS.ink }}>
      <Stage3D cam={cam} bg="#0C0620" fx={{ bloom: 0.85, threshold: 0.6, radius: 0.55, vignette: 0.55 }}>
        <BackdropQuad dim={0.55} warm={0.35} cool={1} zoom={1.3} shift={[0.6, 0.2]} />
        <ambientLight intensity={0.3} />
        <pointLight position={[2, 2, 3]} intensity={10} color={COLORS.gold} />
        <pointLight position={[-2, -1, 2]} intensity={10} color={COLORS.violet} />
        <group position={[0, sceneY, 0]} rotation={[0.18, -0.25 + f * 0.0012, 0]}>
          {HOME.map((h, i) => {
            const p: V3 = i === 0 ? h : [lerp(FROM[i][0], h[0], join), lerp(FROM[i][1], h[1], join), lerp(FROM[i][2], h[2], join)];
            const on = i === 0 ? on0 : on12;
            return <HexModule key={i} pos={p} on={on} pulse={lockFlash * 0.8 + widen * 0.5} spin={spin(i)} tint={i === 0 ? COLORS.orange : i === 1 ? "#9B6BFF" : COLORS.gold} />;
          })}
          <Glow pos={[0, -0.62, -0.4]} size={3.6 + 1.5 * lockFlash} color={COLORS.orange} opacity={0.12 + 0.3 * lockFlash + 0.15 * widen} />
        </group>
        <Particles count={260} box={[8, 8, 6]} center={[0, 0, -1]} size={1.2} opacity={0.6} color="#E2CCFF" color2={COLORS.violet} seed={41} />
      </Stage3D>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(12,6,32,0.6) 0%, rgba(12,6,32,0) 22%, rgba(12,6,32,0) 46%, rgba(12,6,32,0.86) 56%, rgba(12,6,32,0.92) 100%)" }} />

      <div style={{ position: "absolute", top: 262, width: 1080, display: "flex", justifyContent: "center", gap: 28 }}>
        <RevealLine at={2} style={{ fontFamily: FONTS.sans, fontWeight: 900, fontSize: 86, letterSpacing: "-0.03em", color: COLORS.white }}>YOUR IDEAS.</RevealLine>
      </div>
      <div style={{ position: "absolute", top: 362, width: 1080, display: "flex", justifyContent: "center" }}>
        <RevealLine at={T.team - 6} style={{ fontFamily: FONTS.sans, fontWeight: 900, fontSize: 86, letterSpacing: "-0.03em", ...gradText("energy") }}>YOUR TEAM.</RevealLine>
      </div>

      <div style={{ position: "absolute", top: 1062, left: 150, width: 770, display: "flex", flexDirection: "column", gap: 18 }}>
        {ROWS.map((r, i) => {
          const at = rowAt[r.at];
          const p = ease.out(inv(at, at + 22, f));
          const g = Math.exp(-Math.max(0, f - at) / 14) * (f >= at ? 1 : 0);
          const Icon = r.icon;
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 24, height: 76, opacity: p, transform: `translateX(${(1 - p) * -50}px)` }}>
              <div style={{ width: 76, height: 76, flex: "0 0 76px", borderRadius: 20, display: "flex", alignItems: "center", justifyContent: "center",
                background: "linear-gradient(150deg, rgba(119,58,255,0.3), rgba(50,18,115,0.5))", border: `1.5px solid rgba(255,224,163,${0.35 + 0.6 * g})`, boxShadow: `0 0 ${8 + 28 * g}px rgba(255,150,90,${0.15 + 0.4 * g})` }}>
                <Icon size={38} color={COLORS.gold} strokeWidth={1.7} />
              </div>
              <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 36, letterSpacing: "0.02em", color: COLORS.white, whiteSpace: "nowrap" }}>{r.t}</div>
            </div>
          );
        })}
      </div>

      <EnergyWave at={T.wave} dur={34} cx={540} cy={700} color={COLORS.orange} />
      <Grain opacity={0.04} />
    </AbsoluteFill>
  );
};
