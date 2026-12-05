import React from "react";
import { AbsoluteFill } from "remotion";
import { Space, Layer3D } from "../../../engine/camera/Space";
import { Camera, project, Vec3 } from "../../../engine/camera/camera25d";
import { Grain, NightField, Vignette } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { keys, lerp, tween } from "../../../engine/motion/interp";
import { drift } from "../../../engine/motion/noise";
import { Avatar, Icon } from "../../../engine/product/kit";
import { useScene } from "../../../engine/scene/SceneContext";
import { useFormat } from "../../../engine/scene/format";
import { FONTS } from "../../../engine/typography/fonts";
import { NexusSymbol } from "../brand/NexusSymbol";
import { C } from "../brand/tokens";

/**
 * S07 — "Everything connected. Everything in sync."
 * The workspace dissolves into its parts: six live modules orbit the Nexus mark in real 3D space.
 * "Everything" lights them; "connected" draws the threads (projected through the same camera as the
 * cards, so lines and cards always agree); the second "Everything" sends data along every thread at
 * once; on "sync" every module confirms simultaneously while a ring of light leaves the core.
 */
type Mod = { icon: string; title: string; a: string; b: string; viz: "bar" | "time" | "doc" | "chat" | "spark" | "flow" };
const MODS: Mod[] = [
  { icon: "task", title: "Tasks", a: "12 open · 3 due today", b: "11 open · 3 due today", viz: "bar" },
  { icon: "calendar", title: "Calendar", a: "Beta go / no-go · 14:00", b: "Beta go / no-go · 14:00", viz: "time" },
  { icon: "doc", title: "Docs", a: "Launch plan v4", b: "Launch plan v5 · just now", viz: "doc" },
  { icon: "message", title: "Chat", a: "#atlas-launch · 8 new", b: "#atlas-launch · up to date", viz: "chat" },
  { icon: "chart", title: "Insights", a: "Activation +24%", b: "Activation +24%", viz: "spark" },
  { icon: "bolt", title: "Automations", a: "4 flows running", b: "5 flows running", viz: "flow" },
];
const CW = 380, CH = 210;

const ui = (size: number, weight = 450, color: string = C.appText): React.CSSProperties => ({
  fontFamily: FONTS.ui,
  fontSize: size,
  fontWeight: weight,
  color,
  letterSpacing: "-0.01em",
  whiteSpace: "nowrap",
});

const Viz: React.FC<{ kind: Mod["viz"]; p: number }> = ({ kind, p }) => {
  if (kind === "bar")
    return (
      <div style={{ height: 8, borderRadius: 8, background: "rgba(238,229,255,0.08)", overflow: "hidden" }}>
        <div style={{ width: `${lerp(62, 68, p)}%`, height: "100%", borderRadius: 8, background: `linear-gradient(90deg, ${C.primary}, ${C.soft})` }} />
      </div>
    );
  if (kind === "spark")
    return (
      <svg width={180} height={34} style={{ display: "block" }}>
        <path d="M2 30 C 30 26, 44 28, 62 22 S 100 18, 118 14 S 150 8, 178 4" fill="none" stroke={C.soft} strokeWidth={2.5} strokeLinecap="round" />
      </svg>
    );
  if (kind === "chat")
    return (
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        {["Maya Chen", "Leo Park", "Ava Romero"].map((n, i) => (
          <Avatar key={n} name={n} size={26} ring={C.appSurface} style={{ marginLeft: i ? -12 : 0 }} />
        ))}
        <span style={ui(14, 500, C.appMuted)}>typing…</span>
      </div>
    );
  if (kind === "time")
    return (
      <div style={{ display: "flex", gap: 5 }}>
        {[0.5, 0.2, 0.8, 0.35, 0.6, 0.25, 0.7].map((v, i) => (
          <div key={i} style={{ width: 20, height: 26, borderRadius: 5, background: i === 2 ? C.primary : `rgba(172,116,255,${0.1 + v * 0.2})` }} />
        ))}
      </div>
    );
  if (kind === "doc")
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
        {[1, 0.8, 0.55].map((w, i) => (
          <div key={i} style={{ width: `${w * 100}%`, height: 6, borderRadius: 6, background: i === 2 ? `rgba(172,116,255,${0.25 + p * 0.5})` : "rgba(238,229,255,0.1)" }} />
        ))}
      </div>
    );
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
      {[0, 1, 2, 3].map((i) => (
        <React.Fragment key={i}>
          <div style={{ width: 22, height: 22, borderRadius: 7, background: i === 0 ? C.primary : "rgba(172,116,255,0.18)", border: "1px solid rgba(172,116,255,0.35)" }} />
          {i < 3 && <div style={{ width: 18, height: 2, background: "rgba(172,116,255,0.45)" }} />}
        </React.Fragment>
      ))}
    </div>
  );
};

const ModCard: React.FC<{ m: Mod; lit: number; sync: number; flash: number }> = ({ m, lit, sync, flash }) => (
  <div
    style={{
      width: CW,
      height: CH,
      borderRadius: 18,
      boxSizing: "border-box",
      padding: "22px 24px",
      background: "linear-gradient(180deg, #1E182C, #12101B)",
      border: `1px solid ${flash > 0.01 ? `rgba(172,116,255,${0.25 + flash * 0.6})` : C.appLine2}`,
      boxShadow: `0 30px 80px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.06), 0 0 ${40 * flash}px rgba(118,56,232,${0.5 * flash})`,
      display: "flex",
      flexDirection: "column",
      gap: 14,
      filter: `brightness(${lerp(0.55, 1, lit)}) saturate(${lerp(0.6, 1, lit)})`,
    }}
  >
    <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
      <div style={{ width: 38, height: 38, borderRadius: 11, background: "rgba(118,56,232,0.18)", display: "flex", alignItems: "center", justifyContent: "center" }}>
        <Icon name={m.icon} size={20} color={C.soft} stroke={1.8} />
      </div>
      <span style={ui(21, 620)}>{m.title}</span>
      <div
        style={{
          marginLeft: "auto",
          display: "flex",
          alignItems: "center",
          gap: 6,
          padding: "5px 10px",
          borderRadius: 20,
          background: `rgba(63,185,132,${0.14 * sync})`,
          opacity: sync,
          transform: `scale(${lerp(0.8, 1, sync)})`,
        }}
      >
        <Icon name="check" size={13} color={C.green} stroke={2.6} />
        <span style={ui(13, 600, C.green)}>Synced</span>
      </div>
    </div>
    <span style={ui(16, 470, C.appMuted)}>{sync > 0.5 ? m.b : m.a}</span>
    <div style={{ marginTop: "auto" }}>
      <Viz kind={m.viz} p={sync} />
    </div>
  </div>
);

export const S07Connected: React.FC = () => {
  const { f, w, dur } = useScene();
  const { portrait: P, W, H } = useFormat();
  const ev1 = w("s07_connected", "everything");
  const con = w("s07_connected", "connected");
  const ev2 = w("s07_sync", "everything");
  const sync = w("s07_sync", "sync");

  // orbiting camera, slightly above the ring
  const phi = lerp(-16, 10, tween(f, 0, dur, 0, 1, ease.linear)) * (Math.PI / 180);
  const push = tween(f, dur - 34, dur, 0, 1, ease.expoIn);
  // portrait: the ring stands up (x–y plane, a tall ellipse facing the camera) instead of lying flat
  const D = P
    ? keys(f, [[0, 1760], [con + 20, 1630, ease.cubicOut], [dur - 34, 1590], [dur, 800, ease.expoIn]])
    : keys(f, [
        [0, 1640],
        [con + 20, 1480, ease.cubicOut],
        [dur - 34, 1420],
        [dur, 700, ease.expoIn],
      ]);
  const camY = P ? lerp(-230, -120, tween(f, 0, dur, 0, 1, ease.quadInOut)) : lerp(-860, -700, tween(f, 0, dur, 0, 1, ease.quadInOut));
  const cam: Camera = {
    pos: [Math.sin(phi) * D * (P ? 0.7 : 1) + drift(f, 71, 0.01) * 10, camY + drift(f, 72, 0.01) * 8, -Math.cos(phi) * D],
    target: P ? [0, 95, 0] : [0, 60, 0],
    fov: P ? 70 : 50,
    roll: drift(f, 73, 0.004) * 0.006,
  };

  // module positions on a slightly irregular ring (not a perfect diagram)
  const ring = MODS.map((_, i): Vec3 => {
    if (P) {
      const a = ((30 + i * 60) * Math.PI) / 180;
      return [Math.cos(a) * 345, Math.sin(a) * 650 + drift(f, 80 + i, 0.012) * 12, i % 2 ? 70 : -50];
    }
    const a = ((i * 60 - 90 + 30) * Math.PI) / 180;
    const r = 760 + (i % 2 ? 50 : -30);
    return [Math.cos(a) * r, (i % 3 === 0 ? -60 : i % 3 === 1 ? 50 : -10) + drift(f, 80 + i, 0.012) * 12, Math.sin(a) * r * 0.8];
  });
  const core: Vec3 = [0, 0, 0];
  const pc = project(cam, core, W, H);

  const syncP = (i: number) => tween(f, sync + 1, sync + 9, 0, 1, ease.expoOut);
  const flash = tween(f, sync, sync + 3, 0, 1) * (1 - tween(f, sync + 4, sync + 28, 0, 1, ease.cubicOut));
  const ringP = tween(f, sync, sync + 34, 0, 1, ease.cubicOut);

  const inP = tween(f, 0, 14, 0, 1, ease.cubicOut);
  const coreGlow = 0.5 + 0.5 * tween(f, ev1, ev1 + 20, 0, 1) + flash * 0.8;

  return (
    <AbsoluteFill style={{ opacity: inP }}>
      <NightField intensity={0.75 + flash * 0.3} ember={0.55} bloomX={0.5} emberX={0.86} seed={17} height={0.9} />
      <AbsoluteFill style={{ filter: push > 0.05 ? `blur(${(push * 26).toFixed(2)}px)` : inP < 1 ? `blur(${((1 - inP) * 18).toFixed(2)}px)` : undefined, opacity: 1 - push * 0.6 }}>
        {/* core glow */}
        <div
          style={{
            position: "absolute",
            left: pc.x - 420 * pc.scale,
            top: pc.y - 420 * pc.scale,
            width: 840 * pc.scale,
            height: 840 * pc.scale,
            borderRadius: "50%",
            background: `radial-gradient(circle, rgba(118,56,232,${0.42 * coreGlow}) 0%, rgba(118,56,232,${0.12 * coreGlow}) 38%, rgba(118,56,232,0) 70%)`,
          }}
        />
        {/* sync ring: a light wave on the ring's plane (projected ellipse) */}
        {ringP > 0 && ringP < 1 && (
          <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
            {(() => {
              const pts = Array.from({ length: 64 }, (_, k) => {
                const a = (k / 64) * Math.PI * 2;
                const r = lerp(80, P ? 1000 : 1100, ringP);
                const p = project(cam, P ? [Math.cos(a) * r * 0.55, Math.sin(a) * r, 0] : [Math.cos(a) * r, 0, Math.sin(a) * r * 0.8], W, H);
                return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
              });
              return <polygon points={pts.join(" ")} fill="none" stroke={C.soft} strokeWidth={lerp(5, 1, ringP)} opacity={(1 - ringP) * 0.9} />;
            })()}
          </svg>
        )}
        {/* threads */}
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          <defs>
            <linearGradient id="s07thread" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0" stopColor={C.soft} stopOpacity={0.9} />
              <stop offset="1" stopColor={C.soft} stopOpacity={0.35} />
            </linearGradient>
          </defs>
          {ring.map((pos, i) => {
            const pe = project(cam, pos, W, H);
            // control point off the ring plane: threads arc instead of running straight
            const mid = project(cam, P ? [pos[0] * 0.5, pos[1] * 0.5, -260] : [pos[0] * 0.5, -220, pos[2] * 0.5], W, H);
            const dp = tween(f, con - 2 + i * 3, con + 18 + i * 3, 0, 1, ease.cubicOut);
            const d = `M ${pc.x} ${pc.y} Q ${mid.x} ${mid.y} ${pe.x} ${pe.y}`;
            const at = (t: number) => {
              const u = 1 - t;
              return [u * u * pc.x + 2 * u * t * mid.x + t * t * pe.x, u * u * pc.y + 2 * u * t * mid.y + t * t * pe.y];
            };
            const depthFade = lerp(1, 0.55, Math.min(1, Math.max(0, (pe.depth - 1300) / 900)));
            const pulses = [0, 1].map((k) => {
              const s = ev2 - 4 + k * 10 + i * 1.5;
              const t = tween(f, s, s + 18, 0, 1, ease.quadInOut);
              if (t <= 0 || t >= 1) return null;
              const [x, y] = at(t);
              return (
                <g key={k}>
                  <circle cx={x} cy={y} r={14} fill={C.soft} opacity={0.22} />
                  <circle cx={x} cy={y} r={5} fill="#fff" />
                </g>
              );
            });
            return (
              <g key={i} opacity={depthFade}>
                <path d={d} fill="none" stroke={C.primary} strokeOpacity={0.25 + flash * 0.4} strokeWidth={8} pathLength={1} strokeDasharray={`${Math.max(0.0001, dp)} 1`} style={{ filter: "blur(4px)" }} />
                <path d={d} fill="none" stroke="url(#s07thread)" strokeWidth={1.8 + flash * 1.2} pathLength={1} strokeDasharray={`${Math.max(0.0001, dp)} 1`} strokeLinecap="round" />
                {dp > 0.98 && <circle cx={pe.x} cy={pe.y} r={4.5} fill={C.soft} />}
                {pulses}
              </g>
            );
          })}
        </svg>
        <Space camera={cam} focus={Math.hypot(D, camY)} aperture={0.0032} maxBlur={4}>
          {ring.map((pos, i) => {
            const lit = tween(f, ev1 - 2 + i * 2, ev1 + 12 + i * 2, 0, 1, ease.cubicOut);
            const enter = tween(f, i * 1.5, 16 + i * 1.5, 0, 1, ease.expoOut);
            return (
              <Layer3D key={i} at={[pos[0], pos[1] + (1 - enter) * 60, pos[2]]} w={CW} h={CH} yaw={(-Math.atan2(pos[0], 1600) * 180) / Math.PI * 0.4} opacity={enter}>
                <ModCard m={MODS[i]} lit={lit} sync={syncP(i)} flash={flash} />
              </Layer3D>
            );
          })}
          <Layer3D at={core} w={260} h={260} noDof>
            <div
              style={{
                width: 260,
                height: 260,
                borderRadius: 64,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                background: "linear-gradient(160deg, #1D1530, #110C1C)",
                border: `1.5px solid rgba(172,116,255,${0.3 + flash * 0.5})`,
                boxShadow: `0 0 ${60 + flash * 80}px rgba(118,56,232,${0.45 + flash * 0.4}), inset 0 1px 0 rgba(255,255,255,0.08)`,
              }}
            >
              <NexusSymbol size={150} bg="#17112A" idSuffix="s07" />
            </div>
          </Layer3D>
        </Space>
      </AbsoluteFill>
      <Vignette strength={0.55} />
      <Grain opacity={0.065} />
    </AbsoluteFill>
  );
};
