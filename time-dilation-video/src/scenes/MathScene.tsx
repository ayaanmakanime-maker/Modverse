// Scene 4: the mathematics. Every variable explained, then the Lorentz factor
// gamma = 1/sqrt(1 - v^2/c^2) plotted live while a spacecraft accelerates.
import React from "react";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig, NebulaSky, Starfield, WarpStreaks } from "../components/three/core";
import { Card, COLORS, Equation, FadeText, FONT_MONO, FONT_TITLE, Kicker, life, textGlow } from "../components/overlay";
import { cues, useT, W } from "../lib/timeline";
import { easeInOut, easeOut, gamma, lerp, ramp, smooth } from "../lib/math";

const C = cues("math");
const T = {
  dt: Math.max(C.word("Δt") - 0.1, 1.1),
  dtau: C.word("Δτ") - 0.1,
  v: C.word("Δτ") + 1.6,
  c: C.word("Δτ") + 2.2,
  as: C.word("As") - 0.3,
  denominator: C.word("denominator") - 0.1,
  increasing: C.word("increasing"),
  end: C.duration,
};

// velocity schedule: interpolate u = -log10(1 - beta) so each milestone gets screen time
const KEYS: [number, number][] = [
  [T.as + 0.4, 0],
  [T.as + 1.7, 0.5],
  [T.as + 3.3, 0.9],
  [T.as + 5.0, 0.99],
  [T.as + 6.7, 0.999],
];
const uOf = (b: number) => -Math.log10(1 - b);
function betaAt(t: number) {
  if (t <= KEYS[0][0]) return 0;
  for (let i = 0; i < KEYS.length - 1; i++) {
    const [t0, b0] = KEYS[i], [t1, b1] = KEYS[i + 1];
    if (t <= t1) {
      const u = lerp(uOf(b0), uOf(b1), easeInOut((t - t0) / (t1 - t0)));
      return 1 - Math.pow(10, -u);
    }
  }
  return KEYS.at(-1)![1];
}

const MILESTONES = [
  { b: 0.5, label: "50% c", g: "1.15×" },
  { b: 0.9, label: "90% c", g: "2.29×" },
  { b: 0.99, label: "99% c", g: "7.09×" },
  { b: 0.999, label: "99.9% c", g: "22.37×" },
];

// graph geometry: x = v/c (linear), y = gamma (log scale 1..30)
const G = { x0: 170, x1: 930, y0: 1150, y1: 710 };
const gx = (b: number) => G.x0 + b * (G.x1 - G.x0);
const gy = (g: number) => G.y0 - (Math.log(g) / Math.log(30)) * (G.y0 - G.y1);

const EQ = String.raw`\htmlClass{dt}{\Delta t} = \dfrac{\htmlClass{dtau}{\Delta \tau}}{\htmlClass{den}{\sqrt{1 - \htmlClass{v}{v}^{2}/\htmlClass{c}{c}^{2}}}}`;

const Ship2D: React.FC<{ x: number; y: number; streak: number }> = ({ x, y, streak }) => (
  <svg width={260 + streak} height={70} style={{ position: "absolute", left: x - 230 - streak, top: y - 35, overflow: "visible" }}>
    <defs>
      <linearGradient id="streak" x1="0" x2="1">
        <stop offset="0" stopColor={COLORS.blue} stopOpacity={0} />
        <stop offset="1" stopColor={COLORS.gold} stopOpacity={0.9} />
      </linearGradient>
    </defs>
    <rect x={0} y={31} width={200 + streak} height={8} rx={4} fill="url(#streak)" />
    <g transform={`translate(${200 + streak}, 35)`}>
      <path d="M0,-12 L44,-6 Q60,0 44,6 L0,12 L8,0 Z" fill="#e9eef6" />
      <path d="M10,-12 L22,-24 L30,-8 Z M10,12 L22,24 L30,8 Z" fill="#9fb0c6" />
      <rect x={30} y={-3} width={14} height={6} rx={3} fill={COLORS.cyan} />
      <circle cx={-2} cy={0} r={8} fill="#fff4d0" style={{ filter: `drop-shadow(0 0 10px ${COLORS.gold})` }} />
    </g>
  </svg>
);

export const MathScene: React.FC = () => {
  const t = useT();
  const beta = betaAt(t);
  const g = gamma(beta);
  const lift = easeInOut(ramp(t, 0.6, 1.25)); // hold in place through the cross-fade, then rise
  const eqY = lerp(1010, 440, lift);
  const eqSize = 78;
  const cardsOn = 1 - ramp(t, T.as, T.as + 0.5);
  const graphOn = ramp(t, T.as + 0.1, T.as + 0.7);
  const denHi = life(t, T.denominator, T.increasing + 0.2, 0.3, 0.4);
  const hi = {
    dt: Math.max(life(t, T.dt, T.dtau + 0.1, 0.3, 0.3), life(t, T.increasing + 0.4, 99, 0.3, 0.3)),
    dtau: life(t, T.dtau, T.v + 0.1, 0.3, 0.3),
    v: Math.max(life(t, T.v, T.c + 0.1, 0.3, 0.3), life(t, T.as + 0.3, T.denominator, 0.3, 0.3)),
    c: life(t, T.c, T.as + 0.2, 0.3, 0.3),
    den: denHi,
  };
  const anyHi = Math.max(hi.dt, hi.dtau, hi.v, hi.c, hi.den);

  // curve drawn up to the current beta: linear samples to 0.9, then dense in u = -log10(1 - beta)
  const pts: string[] = [];
  const bLin = Math.min(beta, 0.9);
  for (let i = 0; i <= 120; i++) {
    const b = (i / 120) * bLin;
    pts.push(`${gx(b).toFixed(1)},${gy(gamma(b)).toFixed(1)}`);
  }
  if (beta > 0.9) {
    const u1 = uOf(beta);
    for (let i = 1; i <= 120; i++) {
      const b = 1 - Math.pow(10, -lerp(1, u1, i / 120));
      pts.push(`${gx(b).toFixed(1)},${gy(gamma(b)).toFixed(1)}`);
    }
  }

  const cards = [
    { k: "dt", tex: String.raw`\Delta t`, color: COLORS.cyan, title: "elapsed time", body: "measured in the observer’s frame", at: T.dt },
    { k: "dtau", tex: String.raw`\Delta\tau`, color: COLORS.gold, title: "proper time", body: "measured by the moving clock itself", at: T.dtau },
    { k: "v", tex: "v", color: COLORS.blue, title: "relative velocity", body: "between clock and observer", at: T.v },
    { k: "c", tex: "c", color: COLORS.white, title: "speed of light", body: "299,792 km/s, the same for every observer", at: T.c },
  ];

  return (
    <AbsoluteFill>
      <ThreeCanvas width={1080} height={1920}>
        <CameraRig position={[0, 0, 0]} lookAt={[0, 0, -10]} fov={60} />
        <NebulaSky seed={5} rotation={[0.1, 2.6, 0]} opacity={0.6} />
        <Starfield t={t} count={3000} seed={41} opacity={1 - 0.6 * smooth(beta)} />
        <WarpStreaks t={t} travel={t * (8 + 160 * Math.pow(beta, 2))} warp={Math.pow(beta, 1.5)} opacity={0.35 + 0.65 * graphOn} />
      </ThreeCanvas>

      <Kicker text="THE LORENTZ FACTOR" y={262} opacity={life(t, 0.3, 99, 0.6)} />
      <Equation tex={EQ} x={W / 2} y={eqY} fontSize={eqSize} highlight={hi} dim={0.45 * anyHi} colors={{ dt: COLORS.cyan, dtau: COLORS.gold, v: COLORS.blue, c: COLORS.white, den: COLORS.gold }} />

      {/* denominator readout */}
      <FadeText x={W / 2} y={565} opacity={life(t, T.denominator, T.end + 1, 0.4)} size={32} font={FONT_MONO} color={COLORS.gold} glowColor={COLORS.gold}>
        √(1 − v²/c²) = {Math.sqrt(1 - beta * beta).toFixed(3)}
      </FadeText>

      {/* variable cards */}
      {cards.map((c, i) => {
        const o = ramp(t, c.at, c.at + 0.45) * cardsOn;
        if (o <= 0) return null;
        return (
          <Card key={c.k} x={90} y={640 + i * 150} width={900} opacity={o} accent={c.color}>
            <div style={{ display: "flex", alignItems: "center", gap: 30, paddingLeft: 14 }}>
              <div style={{ width: 120, height: 84, flexShrink: 0, position: "relative" }}>
                <Equation tex={c.tex} x={60} y={42} fontSize={64} width={120} color={c.color} />
              </div>
              <div>
                <div style={{ fontFamily: FONT_TITLE, fontWeight: 700, fontSize: 32, color: c.color, letterSpacing: "0.04em" }}>{c.title}</div>
                <div style={{ fontSize: 28, color: COLORS.white, opacity: 0.85, marginTop: 4 }}>{c.body}</div>
              </div>
            </div>
          </Card>
        );
      })}

      {/* graph */}
      {graphOn > 0 && (
        <div style={{ position: "absolute", inset: 0, opacity: graphOn }}>
          <svg width={W} height={1920} style={{ position: "absolute", inset: 0 }}>
            <defs>
              <filter id="cg" filterUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">
                <feGaussianBlur stdDeviation="5" result="b" />
                <feMerge>
                  <feMergeNode in="b" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>
            </defs>
            <rect x={G.x0 - 40} y={G.y1 - 50} width={G.x1 - G.x0 + 80} height={G.y0 - G.y1 + 130} rx={20} fill="rgba(2,8,20,0.55)" />
            {[1, 2, 5, 10, 20].map((v) => (
              <g key={v}>
                <line x1={G.x0} x2={G.x1} y1={gy(v)} y2={gy(v)} stroke="#fff" strokeOpacity={0.08} />
                <text x={G.x0 - 14} y={gy(v) + 9} fill={COLORS.dim} fontSize={26} textAnchor="end" fontFamily="JetBrains Mono">{v}</text>
              </g>
            ))}
            {[0, 0.25, 0.5, 0.75, 1].map((v) => (
              <g key={v}>
                <line x1={gx(v)} x2={gx(v)} y1={G.y0} y2={G.y0 + 10} stroke={COLORS.dim} />
                <text x={gx(v)} y={G.y0 + 42} fill={COLORS.dim} fontSize={26} textAnchor="middle" fontFamily="JetBrains Mono">{v === 1 ? "c" : `${v}c`}</text>
              </g>
            ))}
            <line x1={G.x0} y1={G.y0} x2={G.x1 + 10} y2={G.y0} stroke={COLORS.dim} strokeWidth={2} />
            <line x1={G.x0} y1={G.y0} x2={G.x0} y2={G.y1 - 20} stroke={COLORS.dim} strokeWidth={2} />
            <line x1={gx(1)} y1={G.y0} x2={gx(1)} y2={G.y1 - 20} stroke={COLORS.red} strokeOpacity={0.7} strokeWidth={2} strokeDasharray="8 8" />
            <polyline points={pts.join(" ")} fill="none" stroke={COLORS.gold} strokeWidth={5} filter="url(#cg)" strokeLinejoin="round" />
            <circle cx={gx(beta)} cy={gy(g)} r={10} fill="#fff" filter="url(#cg)" />
            {MILESTONES.map((m) => {
              const o = 1;
              const reached = beta >= m.b - 1e-4;
              if (!reached) return null;
              return <circle key={m.b} cx={gx(m.b)} cy={gy(gamma(m.b))} r={8} fill={COLORS.gold} opacity={o} filter="url(#cg)" />;
            })}
          </svg>
          <div style={{ position: "absolute", left: G.x0 - 20, top: G.y1 - 88, fontFamily: FONT_TITLE, fontWeight: 600, fontSize: 24, letterSpacing: "0.1em", color: COLORS.dim }}>γ = Δt / Δτ (log scale)</div>
          <div style={{ position: "absolute", left: gx(1) - 120, width: 110, textAlign: "right", top: G.y1 - 30, fontFamily: FONT_MONO, fontSize: 22, color: COLORS.red, opacity: 0.85 }}>v → c</div>
          {MILESTONES.map((m) => {
            const reachT = KEYS.find((k) => k[1] === m.b)![0];
            const o = ramp(t, reachT - 0.15, reachT + 0.25);
            if (o <= 0) return null;
            const px = gx(m.b), py = gy(gamma(m.b));
            const left = m.b === 0.5;
            return (
              <div
                key={m.b}
                style={{
                  position: "absolute",
                  left: left ? px - 262 : px - 330,
                  width: left ? 240 : 300,
                  textAlign: "right",
                  top: left ? py - 66 : py - 26,
                  opacity: o,
                  transform: `scale(${0.85 + 0.15 * easeOut(o)})`,
                  fontFamily: FONT_MONO,
                  whiteSpace: "nowrap",
                }}
              >
                <span style={{ fontSize: 26, color: COLORS.white, opacity: 0.85 }}>{m.label} → </span>
                <span style={{ fontSize: 36, color: COLORS.gold, textShadow: textGlow(COLORS.gold, 0.5) }}>{m.g}</span>
              </div>
            );
          })}
          {/* accelerating ship + live readout */}
          <div style={{ position: "absolute", left: G.x0, top: 1238, width: G.x1 - G.x0, height: 2, background: "rgba(255,255,255,0.15)" }} />
          <Ship2D x={gx(beta)} y={1238} streak={Math.min(300, (g - 1) * 26)} />
          <div style={{ position: "absolute", left: G.x0 - 20, top: 1262, fontFamily: FONT_MONO, fontSize: 30, color: "#fff", textShadow: textGlow(COLORS.blue, 0.4) }}>
            v = {beta.toFixed(3)}c
          </div>
          <div style={{ position: "absolute", left: G.x1 - 330, width: 350, textAlign: "right", top: 1262, fontFamily: FONT_MONO, fontSize: 30, color: COLORS.gold, textShadow: textGlow(COLORS.gold, 0.4) }}>
            γ = {g.toFixed(2)}×
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
