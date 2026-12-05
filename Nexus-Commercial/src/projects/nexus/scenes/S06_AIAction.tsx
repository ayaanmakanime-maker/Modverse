import React from "react";
import { AbsoluteFill } from "remotion";
import { BarChart, DrawPath, LineChart } from "../../../engine/charts";
import { DayField, Grain } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { keys, lerp, tween } from "../../../engine/motion/interp";
import { drift } from "../../../engine/motion/noise";
import { Avatar, Checkbox, Chip, CropMarks, Cursor, Icon, Toggle } from "../../../engine/product/kit";
import { useScene } from "../../../engine/scene/SceneContext";
import { useFormat } from "../../../engine/scene/format";
import { MotionBlur } from "../../../engine/transitions";
import { CountUp } from "../../../engine/typography/Words";
import { FONTS } from "../../../engine/typography/fonts";
import { NexusSymbol } from "../brand/NexusSymbol";
import { C } from "../brand/tokens";
import { ACTIONS, RAW_HEAD, RAW_ROWS, TRANSCRIPT } from "../ui/data";

/**
 * S06 — AI in action. The "day" world of the reference (lavender lab + blueprint grid + crop marks).
 * One continuous horizontal canvas with three bays; the camera trucks between them with true
 * directional motion blur. Each capability is shown as a transformation you can read without text:
 *   1. conversation → highlighted commitments → assigned tasks
 *   2. raw rows → data points → a chart with a stated insight
 *   3. manual clicks → one toggle → a running automated flow
 */
const ui = (size: number, weight = 450, color: string = C.lText): React.CSSProperties => ({
  fontFamily: FONTS.ui,
  fontSize: size,
  fontWeight: weight,
  color,
  letterSpacing: size > 22 ? "-0.025em" : "-0.01em",
  whiteSpace: "nowrap",
});

const Card: React.FC<{ x: number; y: number; w: number; h: number; children: React.ReactNode; style?: React.CSSProperties; marks?: number; enter?: number }> = ({
  x,
  y,
  w,
  h,
  children,
  style,
  marks = 0,
  enter = 1,
}) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      height: h,
      opacity: enter,
      transform: `translateY(${(1 - enter) * 40}px)`,
      filter: enter < 0.98 ? `blur(${((1 - enter) * 10).toFixed(2)}px)` : undefined,
    }}
  >
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: C.lSurface,
        borderRadius: 14,
        border: `1px solid ${C.lLine}`,
        boxShadow: "0 24px 60px rgba(70,30,140,0.10), 0 2px 6px rgba(70,30,140,0.05)",
        overflow: "hidden",
        ...style,
      }}
    >
      {children}
    </div>
    {marks > 0 && <CropMarks w={w} h={h} p={marks} inset={-16} len={26} />}
  </div>
);

const Header: React.FC<{ icon: string; title: string; meta?: string; right?: React.ReactNode }> = ({ icon, title, meta, right }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 12, padding: "22px 26px 18px", borderBottom: `1px solid ${C.lLine}` }}>
    <div style={{ width: 36, height: 36, borderRadius: 10, background: "rgba(118,56,232,0.09)", display: "flex", alignItems: "center", justifyContent: "center" }}>
      <Icon name={icon} size={20} color={C.primary} stroke={1.8} />
    </div>
    <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
      <span style={ui(20, 620)}>{title}</span>
      {meta && <span style={ui(14, 470, C.lMuted)}>{meta}</span>}
    </div>
    <div style={{ marginLeft: "auto" }}>{right}</div>
  </div>
);

const bez = (p0: number[], p1: number[], p2: number[], p3: number[], t: number) => {
  const u = 1 - t;
  return [0, 1].map((k) => u * u * u * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t * t * t * p3[k]);
};

/* ------------------------------------------------------------------ bay 1 */
type BayProps = { f: number; t: Record<string, number>; P: boolean; W: number; H: number };
/* Portrait (9:16): each bay's two cards stack vertically and connectors loop through the side margin. */
const Bay1: React.FC<BayProps> = ({ f, t, P, W, H }) => {
  const TX = P ? 140 : 150, TY = P ? 355 : 200, TW = 800;
  const rowY = (i: number) => TY + 128 + i * 118;
  const AX = P ? 180 : 1050, AY = P ? 1010 : 300, AW = 720;
  const actY = (j: number) => AY + 110 + j * 96 + 40;
  const hlRows = [0, 2, 3];
  const scan = tween(f, t.turn + 2, t.turn + 34, 0, 1, ease.quadInOut);
  return (
    <>
      <Card x={TX} y={TY} w={TW} h={600} marks={tween(f, t.turn, t.turn + 14, 0, 1, ease.expoOut)}>
        <Header
          icon="video"
          title="Design review"
          meta="Today, 10:30 · 42 min · Transcript"
          right={<div style={{ display: "flex" }}>{["Maya Chen", "Leo Park", "Ava Romero", "Sam Okafor"].map((n, i) => <Avatar key={n} name={n} size={30} ring="#fff" style={{ marginLeft: i ? -8 : 0 }} />)}</div>}
        />
        <div style={{ padding: "8px 26px", display: "flex", flexDirection: "column" }}>
          {TRANSCRIPT.map((row, i) => {
            const hlIdx = hlRows.indexOf(i);
            const hlP = hlIdx < 0 ? 0 : tween(f, t.conv + 2 + hlIdx * 8, t.conv + 14 + hlIdx * 8, 0, 1, ease.cubicOut);
            return (
              <div key={i} style={{ display: "flex", gap: 16, padding: "18px 0", borderTop: i ? `1px solid ${C.lLine}` : undefined, height: 118, boxSizing: "border-box" }}>
                <Avatar name={row.who} size={38} />
                <div style={{ display: "flex", flexDirection: "column", gap: 6, minWidth: 0 }}>
                  <div style={{ display: "flex", gap: 10, alignItems: "baseline" }}>
                    <span style={ui(16, 620)}>{row.who}</span>
                    <span style={{ ...ui(14, 470, C.lFaint), fontFamily: FONTS.mono }}>{row.t}</span>
                  </div>
                  <span style={{ ...ui(20, 440, "#2B2436"), whiteSpace: "normal", lineHeight: 1.35 }}>
                    {row.text.map((seg, k) =>
                      typeof seg === "string" ? (
                        <span key={k}>{seg}</span>
                      ) : (
                        <span
                          key={k}
                          style={{
                            backgroundImage: `linear-gradient(90deg, rgba(172,116,255,0.32), rgba(172,116,255,0.32))`,
                            backgroundSize: `${hlP * 100}% 100%`,
                            backgroundRepeat: "no-repeat",
                            borderRadius: 4,
                            padding: "1px 2px",
                            color: hlP > 0.5 ? "#3D1A8A" : undefined,
                            fontWeight: hlP > 0.5 ? 560 : 440,
                          }}
                        >
                          {seg.hl}
                        </span>
                      ),
                    )}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
        {/* Nexus listening: a soft scan band */}
        {scan > 0 && scan < 1 && (
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 90 + scan * 500 - 60,
              height: 120,
              background: "linear-gradient(180deg, rgba(172,116,255,0), rgba(172,116,255,0.14) 50%, rgba(172,116,255,0))",
            }}
          />
        )}
      </Card>
      {/* highlight → task connectors */}
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        {hlRows.map((r, j) => {
          const p0 = [TX + TW - 30, rowY(r) - 20], p3 = P ? [AX + AW + 6, actY(j)] : [AX - 6, actY(j)];
          const p1 = [p0[0] + (P ? 60 : 120), p0[1]], p2 = [p3[0] + (P ? 100 : -140), p3[1]];
          const d = `M ${p0[0]} ${p0[1]} C ${p1[0]} ${p1[1]}, ${p2[0]} ${p2[1]}, ${p3[0]} ${p3[1]}`;
          const dp = tween(f, t.into + j * 4, t.into + 16 + j * 4, 0, 1, ease.cubicOut);
          const fade = 1 - tween(f, t.actions + 30, t.actions + 46, 0, 1);
          const [dx, dy] = bez(p0, p1, p2, p3, ease.cubicOut(dp));
          return (
            <g key={j} opacity={fade}>
              <DrawPath d={d} p={dp} stroke={C.soft} width={2.2} />
              {dp > 0 && dp < 1 && <circle cx={dx} cy={dy} r={6} fill={C.primary} />}
              {dp > 0 && <circle cx={p0[0]} cy={p0[1]} r={4} fill={C.soft} />}
            </g>
          );
        })}
      </svg>
      <Card x={AX} y={AY} w={AW} h={420} enter={tween(f, t.into - 6, t.into + 10, 0, 1, ease.expoOut)} marks={tween(f, t.actions + 12, t.actions + 26, 0, 1, ease.expoOut)}>
        <Header
          icon="sparkle"
          title="Action items"
          meta="From Design review"
          right={<Chip bg="rgba(118,56,232,0.1)" color={C.primaryDeep} style={{ fontSize: 14, padding: "5px 11px" }}>Created by Nexus AI</Chip>}
        />
        <div style={{ padding: "6px 26px" }}>
          {ACTIONS.map((a, j) => {
            const p = tween(f, t.actions + j * 6, t.actions + j * 6 + 16, 0, 1, ease.expoOut);
            return (
              <div
                key={a.title}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 16,
                  height: 96,
                  borderTop: j ? `1px solid ${C.lLine}` : undefined,
                  opacity: p,
                  transform: `translateX(${(1 - p) * -40}px)`,
                  filter: p < 0.98 ? `blur(${((1 - p) * 8).toFixed(2)}px)` : undefined,
                }}
              >
                <Checkbox checked={0} size={22} border="#CFC6DE" />
                <span style={{ ...ui(21, 560), flex: 1 }}>{a.title}</span>
                <Avatar name={a.who} size={32} />
                <span style={{ ...ui(15, 520, C.lMuted), width: 110 }}>{a.who.split(" ")[0]}</span>
                <Chip bg="rgba(118,56,232,0.08)" color={C.primaryDeep} style={{ fontSize: 14, padding: "5px 10px" }}>
                  <Icon name="calendar" size={14} color={C.primaryDeep} /> {a.due}
                </Chip>
              </div>
            );
          })}
        </div>
      </Card>
    </>
  );
};

/* ------------------------------------------------------------------ bay 2 */
const BARS = [41, 44, 43, 49, 53, 55, 61, 66];
const Bay2: React.FC<BayProps> = ({ f, t, P, W, H }) => {
  const TX = 130, TY = P ? 355 : 190, TW = 820;
  const rows = P ? 6 : RAW_ROWS.length; // portrait shows a shorter slice of the table
  const cellX = [24, 150, 300, 438, 548, 688];
  const rowH = 40;
  const tableTop = TY + 100 + 46;
  // chart geometry
  const CX = P ? 160 : 1040, CY = P ? 790 : 210, CW = 760, CH = 660;
  const plot = { x: CX + 60, y: CY + 300, w: 640, h: 270 };
  const bw = plot.w / (BARS.length + (BARS.length - 1) * 0.5);
  const barX = (k: number) => plot.x + k * bw * 1.5;
  const maxV = 70;
  const dataAt = t.data;
  const scanRow = Math.floor(tween(f, t.complex - 6, t.complex + 16, 0, rows, ease.linear));
  const scanOn = f >= t.complex - 6 && f <= t.complex + 18;
  const T = t.tight === 1;
  const cellsFade = tween(f, dataAt + 2, dataAt + (T ? 18 : 26), 0, 1, ease.quadInOut);
  const barsAt = dataAt + (T ? 14 : 24);
  const barsP = tween(f, dataAt + (T ? 18 : 26), dataAt + (T ? 30 : 40), 0, 1, ease.cubicOut);
  const dots = RAW_ROWS.slice(0, rows).flatMap((row, r) => [3, 4, 5].map((c) => ({ r, c })));
  const insightP = tween(f, t.clear - 2, t.clear + 14, 0, 1, ease.expoOut);
  return (
    <>
      <Card x={TX} y={TY} w={TW} h={P ? 400 : 700} style={{ background: "#FDFCFF" }}>
        <Header icon="sheet" title="events_export.csv" meta="13 of 48,210 rows · 6 columns" right={<Chip bg="#F1EEF7" color={C.lMuted} style={{ fontSize: 13, padding: "4px 9px" }}>Raw data</Chip>} />
        <div style={{ position: "relative", padding: "14px 0 0" }}>
          <div style={{ display: "flex", padding: "0 24px", height: 32, alignItems: "center" }}>
            {RAW_HEAD.map((h, c) => (
              <span key={h} style={{ position: "absolute", left: cellX[c], ...ui(13.5, 600, C.lMuted), fontFamily: FONTS.mono }}>
                {h}
              </span>
            ))}
          </div>
          {RAW_ROWS.map((row, r) => (
            <div key={r} style={{ position: "relative", height: rowH, borderTop: `1px solid ${C.lLine}`, background: scanOn && r === scanRow ? "rgba(172,116,255,0.12)" : undefined }}>
              {row.map((v, c) => (
                <span
                  key={c}
                  style={{
                    position: "absolute",
                    left: cellX[c],
                    top: 10,
                    ...ui(15, 450, c >= 3 ? "#3A3346" : "#8A839A"),
                    fontFamily: FONTS.mono,
                    opacity: c >= 3 ? 1 - cellsFade * 0.85 : 1,
                  }}
                >
                  {v}
                </span>
              ))}
            </div>
          ))}
        </div>
      </Card>
      <Card x={CX} y={CY} w={CW} h={CH} enter={tween(f, t.data - 10, t.data + 4, 0, 1, ease.expoOut)} marks={tween(f, t.insights, t.insights + 14, 0, 1, ease.expoOut)}>
        <Header icon="chart" title="Activation rate" meta="New teams · last 8 weeks" right={<Chip bg="rgba(63,185,132,0.12)" color="#23915F" style={{ fontSize: 14, padding: "5px 10px" }}>Live</Chip>} />
        <div style={{ position: "absolute", left: 30, top: 110, opacity: insightP, transform: `translateY(${(1 - insightP) * 16}px)`, filter: insightP < 0.98 ? `blur(${((1 - insightP) * 8).toFixed(2)}px)` : undefined }}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 16 }}>
            <span style={{ ...ui(76, 640, C.lText), letterSpacing: "-0.05em" }}>
              <CountUp from={0} to={24} at={t.clear} dur={26} prefix="+" suffix="%" />
            </span>
            <Chip bg="rgba(63,185,132,0.12)" color="#23915F" style={{ fontSize: 15, padding: "5px 10px" }}>
              <Icon name="arrowUp" size={15} color="#23915F" stroke={2.2} /> 66% this week
            </Chip>
          </div>
          <div style={{ ...ui(19, 470, C.lMuted), marginTop: 8 }}>
            Teams that turn on automations activate <span style={{ color: C.primary, fontWeight: 620 }}>2.1× faster</span>.
          </div>
        </div>
        {/* axis */}
        {[0, 1, 2, 3].map((g) => (
          <div key={g} style={{ position: "absolute", left: 60, right: 40, top: plot.y - CY + plot.h - (g * plot.h) / 3, borderTop: `1px ${g ? "dashed" : "solid"} ${C.lLine}` }} />
        ))}
        {["Aug 18", "Aug 25", "Sep 1", "Sep 8", "Sep 15", "Sep 22", "Sep 29", "Oct 6"].map((d, k) => (
          <span key={d} style={{ position: "absolute", left: barX(k) - CX - 6, top: plot.y - CY + plot.h + 12, ...ui(13, 500, C.lFaint) }}>
            {d}
          </span>
        ))}
      </Card>
      {/* bars grow from the landed points */}
      <div style={{ position: "absolute", left: plot.x, top: plot.y }}>
        <BarChart data={BARS} w={plot.w} h={plot.h} at={barsAt} step={T ? 1 : 2} dur={T ? 12 : 16} max={maxV} gap={0.5} radius={6} colors={(k) => (k === BARS.length - 1 ? C.primary : "rgba(172,116,255,0.45)")} />
      </div>
      <div style={{ position: "absolute", left: plot.x, top: plot.y }}>
        <LineChart data={BARS.map((v) => v + 4)} w={plot.w} h={plot.h} at={t.insights} dur={T ? 16 : 28} min={0} max={maxV} color={C.primaryDeep} width={3} pad={bw / 2} />
      </div>
      {/* data points in flight: table cells → bars */}
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        {dots.map(({ r, c }, i) => {
          const start = dataAt - 2 + i * (T ? 0.4 : 0.55);
          const p = tween(f, start, start + (T ? 16 : 22), 0, 1, ease.cinematic);
          if (p <= 0 || barsP >= 1) return null;
          const k = i % BARS.length;
          const stack = Math.floor(i / BARS.length);
          const sx = TX + cellX[c] + 18, sy = tableTop + r * rowH + 20;
          const ex = barX(k) + bw / 2, ey = plot.y + plot.h - 10 - stack * 16;
          const x = lerp(sx, ex, p);
          const y = lerp(sy, ey, p) - Math.sin(p * Math.PI) * 90;
          return <circle key={i} cx={x} cy={y} r={lerp(4, 6, p)} fill={C.primary} opacity={(1 - barsP) * Math.min(1, p * 4)} />;
        })}
      </svg>
    </>
  );
};

/* ------------------------------------------------------------------ bay 3 */
const STEPS: Array<[string, string, string]> = [
  ["download", "Export report", "Metricly → CSV"],
  ["sheet", "Update spreadsheet", "Launch KPIs.xlsx"],
  ["mail", "Email stakeholders", "12 recipients"],
  ["hash", "Post to #launch", "Team channel"],
];
const Bay3: React.FC<BayProps> = ({ f, t, P, W: FW, H: FH }) => {
  // landscape: steps in a row; portrait: steps in a column under the trigger
  const Y = P ? 620 : 440, W = P ? 640 : 300, H = P ? 150 : 200, G = P ? 34 : 84, X0 = P ? 220 : 330;
  const sx = (i: number) => (P ? X0 : X0 + i * (W + G));
  const sy = (i: number) => (P ? Y + i * (H + G) : Y);
  const HB = P ? { x: 110, y: 355, w: 860 } : { x: 330, y: 200, w: 1440 };
  const TRIG = P ? { x: 480, y: 510 } : { x: 150, y: Y + H / 2 - 40 };
  const toggleAt = t.automate + 2;
  const on = tween(f, toggleAt, toggleAt + 8, 0, 1, ease.cubicOut);
  const flow = tween(f, toggleAt + 8, toggleAt + 22, 0, 1, ease.cubicOut);
  const pulseStart = t.work + 2;
  const pulse = tween(f, pulseStart, pulseStart + 30, 0, 1, ease.quadInOut);
  // cursor: one manual click on step 1, then to the toggle
  const tg = { x: HB.x + HB.w - 200, y: HB.y + 62 };
  // L = frames the bay is on screen before "Automate". With a full lead (46 f) the cursor first does one
  // manual click on step 1; with the reel's short lead it goes straight to the toggle.
  const L = t.b3lead, manual = L >= 30;
  const s1: [number, number] = [sx(0) + 150, Y + (P ? 100 : 110)];
  const c0: [number, number] = [sx(0) + 240, Y + (P ? 260 : 330)];
  const cx = keys(f, manual
    ? [[t.automate - L, c0[0]], [t.automate - 30, s1[0], ease.cinematic], [t.automate - 18, s1[0]], [toggleAt - 2, tg.x + 18, ease.cinematic]]
    : [[t.automate - L, c0[0]], [toggleAt - 2, tg.x + 18, ease.cinematic]]);
  const cy = keys(f, manual
    ? [[t.automate - L, c0[1]], [t.automate - 30, s1[1], ease.cinematic], [t.automate - 18, s1[1]], [toggleAt - 2, tg.y + 8, ease.cinematic]]
    : [[t.automate - L, c0[1]], [toggleAt - 2, tg.y + 8, ease.cinematic]]);
  const press = (at: number) => tween(f, at - 2, at, 0, 1) - tween(f, at + 1, at + 5, 0, 1);
  const manualClick = manual ? t.automate - 28 : -1e6;
  const cursorO = tween(f, t.automate - L, t.automate - L + 6, 0, 1) * (1 - tween(f, toggleAt + 8, toggleAt + 16, 0, 1));
  const manualMinutes = Math.floor(tween(f, t.automate - 60, toggleAt, 38, 47, ease.linear));
  const result = tween(f, t.down - 4, t.down + 12, 0, 1, ease.expoOut);
  return (
    <>
      {/* header bar */}
      <Card x={HB.x} y={HB.y} w={HB.w} h={130}>
        <div style={{ display: "flex", alignItems: "center", height: "100%", padding: "0 30px", gap: 18 }}>
          <div style={{ width: 44, height: 44, borderRadius: 12, background: "rgba(118,56,232,0.09)", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Icon name="bolt" size={24} color={C.primary} stroke={1.8} />
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
            <span style={ui(24, 640)}>Weekly launch report</span>
            <span style={{ ...ui(16, 480, on > 0.5 ? C.primary : C.lMuted) }}>
              {on > 0.5 ? "Automated · runs every Monday at 9:00" : `Manual · ${manualMinutes} min every week`}
            </span>
          </div>
          <div style={{ marginLeft: "auto", display: "flex", alignItems: "center", gap: 14 }}>
            <span style={ui(18, 560, on > 0.5 ? C.lText : C.lMuted)}>Automate</span>
            <Toggle on={on} size={30} />
          </div>
        </div>
      </Card>
      {/* trigger node */}
      <div style={{ position: "absolute", left: TRIG.x, top: TRIG.y, width: 120, height: 80, opacity: flow, transform: P ? `translateY(${(1 - flow) * -20}px)` : `translateX(${(1 - flow) * -20}px)` }}>
        <div style={{ width: 120, height: 80, borderRadius: 16, background: C.primary, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 4, boxShadow: "0 16px 40px rgba(118,56,232,0.35)" }}>
          <Icon name="clock" size={22} color="#fff" stroke={2} />
          <span style={ui(14, 620, "#fff")}>Mon 9:00</span>
        </div>
      </div>
      {/* connectors */}
      <svg width={FW} height={FH} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        {[-1, 0, 1, 2].map((i) => {
          const seg = tween(f, toggleAt + 8 + (i + 1) * 3, toggleAt + 18 + (i + 1) * 3, 0, 1, ease.cubicOut);
          const d = P
            ? (() => {
                const x = X0 + W / 2, y1 = i < 0 ? TRIG.y + 80 : sy(i) + H, y2 = sy(i + 1);
                return `M ${x} ${y1 + 6} L ${x} ${y2 - 6}`;
              })()
            : (() => {
                const x1 = i < 0 ? 270 : sx(i) + W, x2 = sx(i + 1), y = Y + H / 2;
                return `M ${x1 + 6} ${y} L ${x2 - 6} ${y}`;
              })();
          return (
            <g key={i}>
              <DrawPath d={d} p={seg} stroke={C.soft} width={3} />
            </g>
          );
        })}
        {pulse > 0 && pulse < 1 && (() => {
          const [x, y] = P ? [X0 + W / 2, lerp(TRIG.y + 80, sy(3) + H, pulse)] : [lerp(270, sx(3) + W, pulse), Y + H / 2];
          return (
            <g>
              <circle cx={x} cy={y} r={16} fill={C.soft} opacity={0.25} />
              <circle cx={x} cy={y} r={7} fill={C.primary} />
            </g>
          );
        })()}
      </svg>
      {STEPS.map(([icon, title, meta], i) => {
        const passed = tween(f, pulseStart + 4 + i * 7, pulseStart + 10 + i * 7, 0, 1, ease.cubicOut);
        const manualDone = i === 0 && manual ? tween(f, manualClick, manualClick + 8, 0, 1) * (1 - on) : 0;
        return (
          <div
            key={title}
            style={{
              position: "absolute",
              left: sx(i),
              top: sy(i),
              width: W,
              height: H,
              borderRadius: 16,
              background: "#fff",
              border: `1.5px solid ${on > 0.5 ? `color-mix(in srgb, ${C.soft} ${Math.round(flow * 100)}%, ${C.lLine})` : C.lLine}`,
              boxShadow: `0 20px 50px rgba(70,30,140,${0.06 + flow * 0.06})`,
              padding: P ? 18 : 24,
              display: "flex",
              flexDirection: "column",
              gap: P ? 10 : 14,
              transform: `translateY(${on > 0 ? 0 : drift(f, i * 3, 0.03) * 3}px)`,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div style={{ width: 48, height: 48, borderRadius: 12, background: on > 0.5 ? "rgba(118,56,232,0.1)" : "#F2F0F6", display: "flex", alignItems: "center", justifyContent: "center" }}>
                <Icon name={icon} size={24} color={on > 0.5 ? C.primary : "#8A839A"} stroke={1.8} />
              </div>
              <Checkbox checked={Math.max(passed, manualDone)} size={26} color={passed > 0 ? C.primary : "#9A93AA"} />
            </div>
            <span style={ui(22, 620)}>{title}</span>
            <span style={ui(16, 470, C.lMuted)}>{meta}</span>
          </div>
        );
      })}
      {/* result */}
      <div style={{ position: "absolute", left: 0, right: 0, top: P ? sy(3) + H + 36 : Y + H + 70, display: "flex", justifyContent: "center", opacity: result, transform: `translateY(${(1 - result) * 18}px)` }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "16px 26px", borderRadius: 16, background: "#fff", border: `1px solid ${C.lLine}`, boxShadow: "0 20px 50px rgba(70,30,140,0.10)" }}>
          <NexusSymbol size={30} tone="light" bg="#fff" idSuffix="b3" />
          <span style={ui(22, 560)}>Runs on its own —</span>
          <span style={{ ...ui(22, 680, C.primary) }}>
            <CountUp to={3.5} at={t.down} dur={24} decimals={1} suffix=" hours" />
          </span>
          <span style={ui(22, 560)}>back every week</span>
        </div>
      </div>
      <Cursor x={cx} y={cy} press={press(manualClick) + press(toggleAt)} opacity={cursorO} scale={1.4} />
    </>
  );
};

export const S06AIAction: React.FC = () => {
  const { f, w, dur } = useScene();
  const { portrait: P, W, H } = useFormat();
  const t = {
    turn: w("s06_actions", "turn"),
    conv: w("s06_actions", "conversations"),
    into: w("s06_actions", "into"),
    actions: w("s06_actions", "actions"),
    transform: w("s06_insights", "transform"),
    complex: w("s06_insights", "complex"),
    data: w("s06_insights", "data"),
    clear: w("s06_insights", "clear"),
    insights: w("s06_insights", "insights"),
    automate: w("s06_automate", "automate"),
    work: w("s06_automate", "work"),
    down: w("s06_automate", "down"),
    b3lead: 46,
    tight: 0,
  };
  // "tight" = the reel's faster read: fewer frames per beat, so bay 2's choreography is compressed too
  const tight = t.automate - t.insights < 60;
  t.tight = tight ? 1 : 0;
  const truck1 = tight ? [t.transform - 14, t.transform + 4] : [t.transform - 22, t.transform - 2];
  // never leave bay 2 before the insight line has started drawing (binds only in the reel's tight read)
  const t2 = tight ? t.insights + 18 : t.automate - 52;
  const truck2 = [t2, t2 + 18];
  t.b3lead = Math.min(46, t.automate - truck2[1] + 6);
  const camX = keys(f, [
    [0, 0],
    [truck1[0], 0],
    [truck1[1], W, ease.heavyInOut],
    [truck2[0], W],
    [truck2[1], 2 * W, ease.heavyInOut],
  ]);
  const camX2 = keys(f + 1, [
    [0, 0],
    [truck1[0], 0],
    [truck1[1], W, ease.heavyInOut],
    [truck2[0], W],
    [truck2[1], 2 * W, ease.heavyInOut],
  ]);
  const vel = Math.abs(camX2 - camX);
  // within each bay: a slow push (breathing) that resets during the truck
  const local = f < truck1[1] ? f : f < truck2[1] ? f - truck1[1] : f - truck2[1];
  const push = 1.06 + Math.min(local, 160) * 0.00018;
  const inP = tween(f, 0, 14, 0, 1, ease.cubicOut);
  const outP = tween(f, dur - 16, dur, 0, 1, ease.expoIn);
  return (
    <AbsoluteFill style={{ opacity: inP }}>
      <DayField offsetX={camX} />
      <MotionBlur id="s06truck" sx={Math.min(48, vel * 0.32)}>
        <AbsoluteFill style={{ transform: `scale(${push}) translate(${drift(f, 21, 0.01) * 4}px, ${drift(f, 22, 0.01) * 3}px)`, filter: outP > 0 ? `blur(${(outP * 30).toFixed(2)}px)` : inP < 1 ? `blur(${((1 - inP) * 20).toFixed(2)}px)` : undefined, opacity: 1 - outP }}>
          {[Bay1, Bay2, Bay3].map((Bay, i) => {
            const left = i * W - camX;
            if (left > W || left < -W) return null;
            return (
              <div key={i} style={{ position: "absolute", left, top: 0, width: W, height: H, transform: P ? "scale(1.1)" : undefined }}>
                <Bay f={f} t={t} P={P} W={W} H={H} />
              </div>
            );
          })}
        </AbsoluteFill>
      </MotionBlur>
      <Grain opacity={0.05} blend="multiply" />
    </AbsoluteFill>
  );
};
