/**
 * SCENE 4 — WHAT YOU WILL BUILD (0:14–0:20, frames 840–1199)
 * A workflow of 3D glass panels — INPUT → PROCESS → AUTOMATE → OUTPUT — with abstract diagrams and data packets
 * travelling between them. SOLVE. / BUILD. / AUTOMATE. arrive on the narration, each with one supporting line;
 * the active stage lights its part of the workflow. Exit: a gold light sweep.
 */
import { RoundedBox } from "@react-three/drei";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../animations/easing";
import { clamp, inv, lerp, tween } from "../animations/interp";
import { Glow, Particles, TrailTube, useCurve, V3 } from "../components/fx3d";
import { gradText, MotionBlur } from "../components/Kinetic";
import { Flare, Grain, LightSweep } from "../components/Overlays";
import { CamKey, Stage3D, useCanvasTexture } from "../components/Stage3D";
import { SCENES, wordAt } from "../config/timeline";
import { COLORS, FONTS } from "../config/theme";

const D = SCENES.challenge.dur; // 360
const T = { solve: wordAt("challenge", "solve") - 4, build: wordAt("challenge", "build") - 4, auto: wordAt("challenge", "compete") - 8, out: D - 32 };

type Kind = "input" | "process" | "automate" | "output";
const PANELS: { kind: Kind; label: string; pos: V3; rot: number }[] = [
  { kind: "input", label: "01  INPUT", pos: [-1.25, 0.0, 0.6], rot: 0.32 },
  { kind: "process", label: "02  PROCESS", pos: [0.95, 0.35, -0.7], rot: -0.28 },
  { kind: "automate", label: "03  AUTOMATE", pos: [-0.85, 0.7, -2.1], rot: 0.26 },
  { kind: "output", label: "04  OUTPUT", pos: [1.05, 1.05, -3.5], rot: -0.24 },
];

function drawDiagram(g: CanvasRenderingContext2D, w: number, h: number, kind: Kind, label: string, on: number) {
  const a = 0.35 + 0.65 * on;
  // glass face + rim
  const grd = g.createLinearGradient(0, 0, w, h);
  grd.addColorStop(0, `rgba(160,120,255,${0.16 + 0.1 * on})`);
  grd.addColorStop(1, `rgba(40,16,100,${0.2 + 0.1 * on})`);
  g.fillStyle = grd;
  g.beginPath();
  g.roundRect(6, 6, w - 12, h - 12, 28);
  g.fill();
  g.lineWidth = 4;
  g.strokeStyle = on > 0.5 ? `rgba(255,190,140,${0.5 + 0.5 * on})` : `rgba(180,150,255,0.55)`;
  g.stroke();
  g.font = "700 30px 'JetBrains Mono'";
  g.fillStyle = `rgba(255,232,190,${a})`;
  g.fillText(label, 34, 58);
  const C = on > 0.5 ? "255,160,100" : "170,140,255";
  g.strokeStyle = `rgba(${C},${a})`;
  g.fillStyle = `rgba(${C},${a})`;
  g.lineWidth = 5;
  g.lineCap = "round";
  const cx = w / 2, cy = h / 2 + 24;
  if (kind === "input") {
    for (let i = 0; i < 3; i++) {
      g.globalAlpha = 1 - i * 0.22;
      g.beginPath();
      g.roundRect(70, cy - 70 + i * 52, w - 140, 36, 12);
      g.stroke();
      g.beginPath();
      g.arc(98, cy - 52 + i * 52, 7, 0, Math.PI * 2);
      g.fill();
      g.fillRect(124, cy - 56 + i * 52, 120 + ((i * 70) % 130), 8);
    }
    g.globalAlpha = 1;
  } else if (kind === "process") {
    const cols = [[-1, 0, 1], [-1.5, -0.5, 0.5, 1.5], [-0.5, 0.5]];
    const pts = cols.map((c, ci) => c.map((v) => [cx - 150 + ci * 150, cy + v * 46] as [number, number]));
    g.lineWidth = 2.5;
    for (let ci = 0; ci < 2; ci++) for (const p of pts[ci]) for (const q of pts[ci + 1]) { g.beginPath(); g.moveTo(...p); g.lineTo(...q); g.stroke(); }
    for (const col of pts) for (const p of col) { g.beginPath(); g.arc(p[0], p[1], 13, 0, Math.PI * 2); g.fill(); }
  } else if (kind === "automate") {
    g.beginPath(); g.roundRect(cx - 190, cy - 28, 100, 56, 14); g.stroke();
    g.beginPath(); g.moveTo(cx, cy - 46); g.lineTo(cx + 46, cy); g.lineTo(cx, cy + 46); g.lineTo(cx - 46, cy); g.closePath(); g.stroke();
    g.beginPath(); g.roundRect(cx + 100, cy - 92, 100, 52, 14); g.stroke();
    g.beginPath(); g.roundRect(cx + 100, cy + 40, 100, 52, 14); g.stroke();
    g.beginPath(); g.moveTo(cx - 90, cy); g.lineTo(cx - 46, cy); g.moveTo(cx + 46, cy); g.lineTo(cx + 70, cy); g.lineTo(cx + 70, cy - 66); g.lineTo(cx + 100, cy - 66);
    g.moveTo(cx + 70, cy); g.lineTo(cx + 70, cy + 66); g.lineTo(cx + 100, cy + 66); g.stroke();
    g.beginPath(); g.arc(cx - 140, cy + 64, 30, 0.2, Math.PI * 1.6); g.stroke();
  } else {
    g.beginPath(); g.arc(cx - 120, cy, 56, 0, Math.PI * 2); g.stroke();
    g.lineWidth = 8; g.beginPath(); g.moveTo(cx - 146, cy + 2); g.lineTo(cx - 126, cy + 24); g.lineTo(cx - 90, cy - 22); g.stroke();
    for (let i = 0; i < 4; i++) g.fillRect(cx + 10 + i * 48, cy + 56 - (40 + i * 30), 30, 40 + i * 30);
  }
}

const Panel: React.FC<{ kind: Kind; label: string; pos: V3; rot: number; on: number }> = ({ kind, label, pos, rot, on }) => {
  const q = Math.round(on * 10) / 10; // redraw the texture only when the light level changes noticeably
  const tex = useCanvasTexture(640, 420, `${kind}-${q}`, (g, w, h) => drawDiagram(g, w, h, kind, label, q));
  return (
    <group position={pos} rotation={[-0.08, rot, 0]}>
      <RoundedBox args={[1.5, 0.98, 0.05]} radius={0.06} smoothness={4}>
        <meshPhysicalMaterial color="#C6B4FF" transparent opacity={0.16 + 0.06 * on} roughness={0.12} metalness={0} clearcoat={1} clearcoatRoughness={0.08} envMapIntensity={1.4} depthWrite={false} />
      </RoundedBox>
      <mesh position={[0, 0, 0.031]}>
        <planeGeometry args={[1.5, 0.98]} />
        <meshBasicMaterial map={tex} transparent toneMapped={false} depthWrite={false} color={new THREE.Color(1, 1, 1).multiplyScalar(0.85 + 0.9 * on)} />
      </mesh>
      {on > 0.05 && <Glow pos={[0, 0, -0.1]} size={2.4} color={on > 0.5 ? COLORS.orange : COLORS.violet} opacity={0.22 * on} />}
    </group>
  );
};

const Link: React.FC<{ a: V3; b: V3; f: number; on: number; k: number }> = ({ a, b, f, on, k }) => {
  const mid: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.35, (a[2] + b[2]) / 2 + 0.2];
  const curve = useCurve([a, mid, b]);
  const pk = (n: number) => ((f * 0.011 + n / 3 + k * 0.17) % 1 + 1) % 1;
  return (
    <group>
      <TrailTube curve={curve} u0={0} u1={1} r={0.012} color={on > 0.5 ? COLORS.orange : "#8C5CFF"} intensity={1.2 + 1.2 * on} />
      {[0, 1, 2].map((n) => {
        const p = curve.getPointAt(pk(n));
        return <Glow key={n} pos={[p.x, p.y, p.z]} size={0.22 + 0.12 * on} color={n % 2 ? COLORS.gold : COLORS.orange} opacity={0.9} />;
      })}
    </group>
  );
};

export const Challenge: React.FC = () => {
  const f = useCurrentFrame();
  const stage = f >= T.auto ? 2 : f >= T.build ? 1 : f >= T.solve ? 0 : -1;
  // which panels light for each stage: SOLVE -> input+process, BUILD -> process+automate, AUTOMATE -> automate+output
  const litFor = (i: number) => {
    const sets = [[0, 1], [1, 2], [2, 3]];
    let v = 0;
    sets.forEach((s, si) => {
      const t0 = [T.solve, T.build, T.auto][si];
      const t1 = si < 2 ? [T.build, T.auto][si] : 9999;
      if (s.includes(i)) v = Math.max(v, Math.min(tween(f, t0, t0 + 18), 1 - tween(f, t1, t1 + 18)));
    });
    return v;
  };
  const anchors: V3[] = PANELS.map((p) => [p.pos[0] + (p.pos[0] > 0 ? -0.55 : 0.55), p.pos[1] - 0.1, p.pos[2]]);
  const cam: CamKey[] = [
    { f: 0, pos: [-1.0, 1.0, 2.2], at: [-1.1, 1.0, 0.4], fov: 34 },
    { f: 70, pos: [-1.6, 2.2, 4.7], at: [-0.2, 1.45, -1.2], fov: 36 },
    { f: D, pos: [1.0, 2.6, 4.4], at: [0.2, 1.75, -1.6], fov: 36 },
  ];
  const flareIn = 1 - ease.out(inv(0, 24, f));
  const sweep = inv(T.out, D, f);

  const STAGES = [
    { w: "SOLVE.", line: "Real-world AI and automation challenges.", at: T.solve },
    { w: "BUILD.", line: "Create a working prototype.", at: T.build },
    { w: "AUTOMATE.", line: "Showcase your solution at the grand finale.", at: T.auto },
  ];
  return (
    <AbsoluteFill style={{ background: COLORS.ink }}>
      <Stage3D cam={cam} bg="#0C0620" fog={["#0C0620", 6, 14]} fx={{ bloom: 0.7, threshold: 0.7, radius: 0.5, vignette: 0.55 }}>
        <ambientLight intensity={0.3} />
        <pointLight position={[2, 3, 3]} intensity={10} color={COLORS.gold} />
        <pointLight position={[-3, 1, -2]} intensity={8} color={COLORS.violet} />
        {PANELS.map((p, i) => (
          <Panel key={p.kind} {...p} on={litFor(i)} />
        ))}
        {PANELS.slice(0, 3).map((p, i) => (
          <Link key={i} a={anchors[i]} b={anchors[i + 1]} f={f} on={Math.min(litFor(i), litFor(i + 1))} k={i} />
        ))}
        <Particles count={240} box={[9, 6, 10]} center={[0, 1, -2]} size={1.2} opacity={0.55} color="#E2CCFF" color2={COLORS.violet} seed={21} />
      </Stage3D>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(12,6,32,0.9) 0%, rgba(12,6,32,0.7) 30%, rgba(12,6,32,0) 46%)" }} />

      {/* stepper */}
      <div style={{ position: "absolute", top: 318, left: 150, width: 770 }}>
        {STAGES.map((s, i) => {
          const p = ease.outExpo(inv(s.at, s.at + 26, f));
          const active = stage === i;
          const dim = stage > i ? 0.5 : 1;
          const v = Math.abs(ease.outExpo(inv(s.at, s.at + 26, f + 1)) - p) * 120;
          if (p <= 0) return <div key={i} style={{ height: 176 }} />;
          return (
            <div key={i} style={{ height: 176, opacity: p * dim, transform: `translateX(${(1 - p) * 80}px)` }}>
              <div style={{ display: "flex", alignItems: "baseline", gap: 20 }}>
                <span style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 26, color: COLORS.gold, opacity: 0.85 }}>0{i + 1}</span>
                <MotionBlur bx={v}>
                  <span style={{ fontFamily: FONTS.sans, fontWeight: 900, fontSize: 104, letterSpacing: "-0.03em", lineHeight: 1, ...(active ? gradText(i === 2 ? "energy" : "white") : { color: COLORS.white }) }}>{s.w}</span>
                </MotionBlur>
              </div>
              <div style={{ fontFamily: FONTS.sans, fontWeight: 500, fontSize: 33, color: "rgba(248,245,255,0.86)", marginTop: 12, marginLeft: 56, opacity: tween(f, s.at + 10, s.at + 30) }}>{s.line}</div>
            </div>
          );
        })}
      </div>

      <Flare level={flareIn * 0.9} color="#E9D8FF" />
      <LightSweep p={sweep} />
      <Grain opacity={0.04} />
    </AbsoluteFill>
  );
};
