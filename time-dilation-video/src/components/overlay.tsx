// 2D overlay components: clocks, KaTeX equations, labels, captions, vignette.
import React, { useMemo } from "react";
import katex from "katex";
import { clamp, easeOut, ramp } from "../lib/math";
import { W } from "../lib/timeline";

export const COLORS = {
  blue: "#4fb3ff",
  cyan: "#8fdcff",
  gold: "#ffc65c",
  amber: "#ff9d3c",
  white: "#eef6ff",
  dim: "#8ea3bd",
  red: "#ff6b6b",
};
export const FONT_TITLE = "'Montserrat', sans-serif";
export const FONT_BODY = "'Inter Variable', 'Inter', sans-serif";
export const FONT_MONO = "'JetBrains Mono', monospace";

const glow = (c: string, s = 1) => `0 0 ${8 * s}px ${c}, 0 0 ${22 * s}px ${c}88, 0 0 ${48 * s}px ${c}44`;
export const textGlow = glow;

/** Glowing analogue clock. `time` is the time shown, in seconds; hands tick once per second. */
export const Clock: React.FC<{
  time: number;
  size?: number;
  color?: string;
  x: number;
  y: number;
  opacity?: number;
  label?: string;
  sublabel?: string;
  smoothTicks?: boolean;
  scale?: number;
  glowAmount?: number;
}> = ({ time, size = 220, color = COLORS.blue, x, y, opacity = 1, label, sublabel, smoothTicks = false, scale = 1, glowAmount = 1 }) => {
  // seconds hand: ease into each tick (mechanical feel)
  const whole = Math.floor(time);
  const frac = time - whole;
  const tick = smoothTicks ? time : whole + easeOut(clamp(frac / 0.18));
  const sec = tick * 6;
  const min = (time / 60) * 6;
  const hr = (time / 3600) * 30 + 300;
  const r = 100;
  return (
    <div
      style={{
        position: "absolute",
        left: x - size / 2,
        top: y - size / 2,
        width: size,
        height: size,
        opacity,
        transform: `scale(${scale})`,
        filter: `drop-shadow(0 0 ${10 * glowAmount}px ${color}aa) drop-shadow(0 0 ${30 * glowAmount}px ${color}55)`,
      }}
    >
      <svg viewBox="-110 -110 220 220" width={size} height={size}>
        <defs>
          <radialGradient id={`face-${color.slice(1)}`} cx="50%" cy="45%" r="60%">
            <stop offset="0%" stopColor={color} stopOpacity={0.16} />
            <stop offset="70%" stopColor="#020611" stopOpacity={0.75} />
            <stop offset="100%" stopColor={color} stopOpacity={0.25} />
          </radialGradient>
        </defs>
        <circle r={r} fill={`url(#face-${color.slice(1)})`} stroke={color} strokeWidth={3.2} />
        <circle r={r - 9} fill="none" stroke={color} strokeOpacity={0.35} strokeWidth={1} />
        {Array.from({ length: 60 }, (_, i) => {
          const a = (i / 60) * Math.PI * 2;
          const big = i % 5 === 0;
          const r0 = big ? r - 20 : r - 12;
          return (
            <line
              key={i}
              x1={Math.sin(a) * r0}
              y1={-Math.cos(a) * r0}
              x2={Math.sin(a) * (r - 5)}
              y2={-Math.cos(a) * (r - 5)}
              stroke={big ? "#ffffff" : color}
              strokeOpacity={big ? 0.95 : 0.55}
              strokeWidth={big ? 3 : 1.2}
              strokeLinecap="round"
            />
          );
        })}
        <line x1={0} y1={8} x2={0} y2={-48} stroke="#ffffff" strokeWidth={6} strokeLinecap="round" transform={`rotate(${hr})`} />
        <line x1={0} y1={10} x2={0} y2={-70} stroke="#ffffff" strokeWidth={4} strokeLinecap="round" transform={`rotate(${min})`} />
        <line x1={0} y1={18} x2={0} y2={-84} stroke={color} strokeWidth={2.2} strokeLinecap="round" transform={`rotate(${sec})`} />
        <circle r={5.5} fill={color} />
        <circle r={2.2} fill="#fff" />
      </svg>
      {label && (
        <div
          style={{
            position: "absolute",
            top: size + 10,
            left: -100,
            width: size + 200,
            textAlign: "center",
            fontFamily: FONT_TITLE,
            fontWeight: 700,
            fontSize: Math.max(24, size * 0.13),
            letterSpacing: "0.22em",
            color,
            textShadow: glow(color, 0.6),
          }}
        >
          {label}
          {sublabel && (
            <div style={{ fontFamily: FONT_BODY, fontWeight: 500, letterSpacing: "0.02em", fontSize: Math.max(22, size * 0.1), color: COLORS.white, opacity: 0.85, marginTop: 6, textShadow: "none" }}>
              {sublabel}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

let eqCounter = 0;
/**
 * KaTeX equation. Mark parts with \htmlClass{name}{...} and pass `highlight`
 * {name: 0..1} / `colors` {name: css color} to make them glow.
 */
export const Equation: React.FC<{
  tex: string;
  fontSize?: number;
  x: number;
  y: number;
  opacity?: number;
  color?: string;
  highlight?: Record<string, number>;
  colors?: Record<string, string>;
  dim?: number;
  scale?: number;
  align?: "center" | "left";
  width?: number;
}> = ({ tex, fontSize = 72, x, y, opacity = 1, color = COLORS.white, highlight = {}, colors = {}, dim = 0, scale = 1, align = "center", width = 1000 }) => {
  const id = useMemo(() => `eq${eqCounter++}`, []);
  const html = useMemo(() => katex.renderToString(tex, { displayMode: true, trust: true, strict: false, throwOnError: true, output: "html" }), [tex]);
  const rules = Object.keys({ ...highlight, ...colors })
    .map((k) => {
      const h = highlight[k] ?? 0;
      const c = colors[k] ?? COLORS.gold;
      return `.${id} .${k}{color:${h > 0.01 ? c : "inherit"};text-shadow:${h > 0.01 ? glow(c, h) : "none"};opacity:${1 - dim * (1 - h)};transition:none}`;
    })
    .join("\n");
  return (
    <div
      className={id}
      style={{
        position: "absolute",
        left: align === "center" ? x - width / 2 : x,
        top: y,
        width,
        textAlign: align,
        transform: `translateY(-50%) scale(${scale})`,
        transformOrigin: align === "center" ? "50% 50%" : "0% 50%",
        fontSize,
        color,
        opacity,
        textShadow: "0 0 18px rgba(120,190,255,0.35)",
      }}
    >
      <style>{`.${id} .katex-display{margin:0} .${id} .katex{font-size:1em} ${rules}`}</style>
      <div dangerouslySetInnerHTML={{ __html: html }} style={{ display: align === "center" ? "block" : "inline-block" }} />
    </div>
  );
};

/** Small caps section label, e.g. "SPECIAL RELATIVITY · 1905". */
export const Kicker: React.FC<{ text: string; y: number; opacity?: number; color?: string; size?: number; x?: number }> = ({
  text,
  y,
  opacity = 1,
  color = COLORS.cyan,
  size = 30,
  x = W / 2,
}) => (
  <div
    style={{
      position: "absolute",
      left: x - 480,
      width: 960,
      top: y,
      textAlign: "center",
      fontFamily: FONT_TITLE,
      fontWeight: 600,
      fontSize: size,
      letterSpacing: `${0.32 + (1 - opacity) * 0.2}em`,
      color,
      opacity,
      textShadow: glow(color, 0.5),
    }}
  >
    {text}
  </div>
);

/** Text block with a fade/slide-in. */
export const FadeText: React.FC<{
  children: React.ReactNode;
  x: number;
  y: number;
  width?: number;
  opacity: number;
  size?: number;
  color?: string;
  weight?: number;
  align?: "left" | "center" | "right";
  font?: string;
  glowColor?: string;
  lineHeight?: number;
  letterSpacing?: string;
}> = ({ children, x, y, width = 900, opacity, size = 36, color = COLORS.white, weight = 500, align = "center", font = FONT_BODY, glowColor, lineHeight = 1.3, letterSpacing }) => (
  <div
    style={{
      position: "absolute",
      left: align === "center" ? x - width / 2 : align === "right" ? x - width : x,
      top: y,
      width,
      textAlign: align,
      fontFamily: font,
      fontSize: size,
      fontWeight: weight,
      lineHeight,
      color,
      opacity: clamp(opacity),
      transform: `translateY(${(1 - clamp(opacity)) * 18}px)`,
      textShadow: glowColor ? glow(glowColor, 0.5) : "0 2px 12px rgba(0,0,0,0.8)",
      letterSpacing,
    }}
  >
    {children}
  </div>
);

/** Frosted info card with a coloured accent bar. */
export const Card: React.FC<{
  x: number;
  y: number;
  width: number;
  opacity: number;
  accent?: string;
  children: React.ReactNode;
  padding?: number;
}> = ({ x, y, width, opacity, accent = COLORS.blue, children, padding = 22 }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width,
      padding,
      boxSizing: "border-box",
      borderRadius: 18,
      background: "linear-gradient(135deg, rgba(10,22,44,0.78), rgba(4,8,18,0.7))",
      border: `1.5px solid ${accent}66`,
      boxShadow: `0 0 30px ${accent}22, inset 0 0 24px ${accent}10`,
      opacity: clamp(opacity),
      transform: `translateY(${(1 - easeOut(opacity)) * 24}px) scale(${0.96 + 0.04 * easeOut(opacity)})`,
      fontFamily: FONT_BODY,
      color: COLORS.white,
    }}
  >
    <div style={{ position: "absolute", left: 0, top: 16, bottom: 16, width: 4, borderRadius: 2, background: accent, boxShadow: `0 0 12px ${accent}` }} />
    {children}
  </div>
);

/** Cinematic vignette + subtle top/bottom gradients for legibility. */
export const Vignette: React.FC<{ strength?: number }> = ({ strength = 1 }) => (
  <div
    style={{
      position: "absolute",
      inset: 0,
      pointerEvents: "none",
      background: `radial-gradient(ellipse 85% 70% at 50% 46%, rgba(0,0,0,0) 55%, rgba(0,0,0,${0.55 * strength}) 100%)`,
    }}
  />
);

/** Fade amount helper for an element living in [a, b] seconds. */
export const life = (t: number, a: number, b: number, fin = 0.45, fout = 0.45) => Math.min(ramp(t, a, a + fin), 1 - ramp(t, b - fout, b));
