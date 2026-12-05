// 2D layer over the 3D sets: crash titles, equations, counters, pinned labels, warning signs,
// stamps, flashes. Bold cartoon typography (Luckiest Guy) with dark outlines.
import React from "react";
import { clamp, easeOutBack, invLerp, ramp } from "../lib/math";
import { DISPLAY, MONO, SANS } from "../lib/fonts";

export const YELLOW = "#ffd43b";
export const OUTLINE = "#1b0f08";

/** Heavy outline via layered text-shadow (robust in headless Chrome). */
export const outline = (px: number, color = OUTLINE) => {
  const s: string[] = [];
  for (let a = 0; a < 16; a++) s.push(`${(Math.cos((a / 16) * Math.PI * 2) * px).toFixed(1)}px ${(Math.sin((a / 16) * Math.PI * 2) * px).toFixed(1)}px 0 ${color}`);
  s.push(`0 ${px * 1.6}px ${px * 1.2}px rgba(0,0,0,0.45)`);
  return s.join(",");
};

/** Life envelope: 0 before a, pops in over `inDur`, 1 until b, out over `outDur`. */
export const life = (t: number, a: number, b = 1e9, inDur = 0.3, outDur = 0.3) => Math.min(ramp(t, a, a + inDur), 1 - ramp(t, b - outDur, b));

type TextProps = { t: number; at: number; until?: number; x?: number; y: number; size: number; color?: string; children: React.ReactNode; width?: number; align?: "center" | "left"; crash?: boolean; rot?: number; stroke?: number; font?: string; tracking?: number };

/** Display text that pops (overshoot) or crashes in from huge scale. */
export const PopText: React.FC<TextProps> = ({ t, at, until = 1e9, x = 540, y, size, color = "#fff", children, width = 980, align = "center", crash, rot = 0, stroke, font = DISPLAY, tracking = 0.01 }) => {
  if (t < at || t > until) return null;
  const k = clamp((t - at) / (crash ? 0.28 : 0.38));
  const s = crash ? 1 + (1 - k) * (1 - k) * 2.6 : easeOutBack(k);
  const out = 1 - ramp(t, until - 0.25, until);
  const wob = crash && k >= 1 ? Math.sin((t - at - 0.28) * 30) * Math.exp(-(t - at - 0.28) * 7) * 0.04 : 0;
  return (
    <div style={{
      position: "absolute", left: x - width / 2, top: y, width, textAlign: align, fontFamily: font, fontSize: size, lineHeight: 1.04,
      color, letterSpacing: `${tracking}em`, textShadow: outline(stroke ?? Math.max(3, size * 0.07)), transform: `translateY(-50%) scale(${(s + wob) * (0.6 + out * 0.4)}) rotate(${rot}deg)`,
      opacity: Math.min(crash ? clamp(k * 3) : clamp(k * 2.5), out), transformOrigin: "50% 50%",
    }}>{children}</div>
  );
};

/** Plain fading text (labels, notes). */
export const Note: React.FC<{ t: number; at: number; until?: number; x?: number; y: number; width?: number; size?: number; color?: string; children: React.ReactNode; weight?: number; align?: "center" | "left" | "right"; bg?: string }> = ({ t, at, until = 1e9, x = 540, y, width = 900, size = 30, color = "#fff", children, weight = 800, align = "center", bg }) => {
  const o = life(t, at, until, 0.3, 0.3);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: x - width / 2, top: y, width, textAlign: align, opacity: o, transform: `translateY(${(1 - o) * 14}px)` }}>
      <span style={{ display: "inline-block", fontFamily: SANS, fontWeight: weight, fontSize: size, color, lineHeight: 1.25, textShadow: bg ? "none" : outline(Math.max(2, size * 0.08)), background: bg, padding: bg ? "10px 22px" : 0, borderRadius: 18 }}>{children}</span>
    </div>
  );
};

/** Pill label attached to a projected 3D point (with a short leader line). */
export const Pin: React.FC<{ t: number; at: number; until?: number; x: number; y: number; dx?: number; dy?: number; color?: string; size?: number; children: React.ReactNode; dot?: boolean }> = ({ t, at, until = 1e9, x, y, dx = 0, dy = -90, color = YELLOW, size = 34, children, dot = true }) => {
  const o = life(t, at, until, 0.25, 0.25);
  if (o <= 0) return null;
  const lx = x + dx, ly = y + dy;
  return (
    <>
      <svg style={{ position: "absolute", inset: 0, opacity: o, overflow: "visible" }} width={1080} height={1920}>
        <line x1={x} y1={y} x2={lx} y2={ly} stroke="#fff" strokeWidth={4} strokeLinecap="round" />
        {dot ? <circle cx={x} cy={y} r={8} fill={color} stroke={OUTLINE} strokeWidth={3} /> : null}
      </svg>
      <div style={{ position: "absolute", left: lx, top: ly, transform: `translate(-50%, -100%) scale(${0.7 + 0.3 * easeOutBack(o)})`, opacity: o, whiteSpace: "nowrap", fontFamily: DISPLAY, fontSize: size, color: OUTLINE, background: color, borderRadius: 999, padding: "8px 22px 4px", border: `4px solid ${OUTLINE}`, boxShadow: "0 8px 0 rgba(0,0,0,0.35)" }}>{children}</div>
    </>
  );
};

/** Equation rows revealed one by one; the newest row is bright, older rows dim. */
export const Equation: React.FC<{ t: number; rows: { at: number; text: React.ReactNode; big?: boolean }[]; y: number; until?: number; size?: number; x?: number }> = ({ t, rows, y, until = 1e9, size = 62, x = 540 }) => {
  const out = 1 - ramp(t, until - 0.3, until);
  if (out <= 0 || t < rows[0].at) return null;
  const shown = rows.filter((r) => t >= r.at);
  return (
    <div style={{ position: "absolute", left: x - 480, top: y, width: 960, opacity: out, display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
      {shown.map((r, i) => {
        const k = clamp((t - r.at) / 0.35);
        const latest = i === shown.length - 1;
        return (
          <div key={i} style={{
            fontFamily: DISPLAY, fontSize: r.big ? size * 1.35 : size, color: latest ? "#fff" : "rgba(255,255,255,0.72)", textShadow: outline(r.big ? 6 : 4.5),
            transform: `translateY(${(1 - k) * 30}px) scale(${0.7 + 0.3 * easeOutBack(k)})`, opacity: k, lineHeight: 1.05, whiteSpace: "nowrap",
          }}>{r.text}</div>
        );
      })}
    </div>
  );
};
export const Y: React.FC<{ children: React.ReactNode }> = ({ children }) => <span style={{ color: YELLOW }}>{children}</span>;

/** Big counting number. */
export const Counter: React.FC<{ t: number; from: number; to: number; a: number; b: number; decimals?: number; suffix?: string; prefix?: string; y: number; size?: number; x?: number; at?: number; until?: number; color?: string; ease?: (x: number) => number }> = ({ t, from, to, a, b, decimals = 0, suffix = "", prefix = "", y, size = 110, x = 540, at = a - 0.2, until = 1e9, color = YELLOW, ease = (q) => 1 - Math.pow(1 - q, 2.2) }) => {
  const v = from + (to - from) * ease(clamp(invLerp(a, b, t)));
  const txt = v.toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
  const done = t >= b ? Math.exp(-(t - b) * 6) : 0;
  return <PopText t={t} at={at} until={until} y={y} x={x} size={size * (1 + done * 0.12)} color={color}>{prefix}{txt}{suffix}</PopText>;
};

/** Yellow/black hazard warning sign. */
export const Warning: React.FC<{ t: number; at: number; until?: number; y: number; title: string; sub?: string; rot?: number }> = ({ t, at, until = 1e9, y, title, sub, rot = -3 }) => {
  if (t < at || t > until) return null;
  const k = clamp((t - at) / 0.3), s = easeOutBack(k);
  return (
    <div style={{ position: "absolute", left: 90, top: y, width: 900, transform: `rotate(${rot}deg) scale(${s})`, opacity: clamp(k * 3) * (1 - ramp(t, until - 0.25, until)) }}>
      <div style={{ background: "repeating-linear-gradient(-45deg,#ffd400 0 34px,#111 34px 68px)", padding: 14, borderRadius: 22, boxShadow: "0 16px 40px rgba(0,0,0,0.5)" }}>
        <div style={{ background: "#ffd400", borderRadius: 12, padding: "18px 24px 14px", textAlign: "center", border: "5px solid #111" }}>
          <div style={{ fontFamily: DISPLAY, fontSize: 60, color: "#111", lineHeight: 1.05 }}>⚠ {title}</div>
          {sub ? <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 30, color: "#111", marginTop: 6 }}>{sub}</div> : null}
        </div>
      </div>
    </div>
  );
};

/** Rubber stamp (BANKRUPT, APPROVED...). */
export const Stamp: React.FC<{ t: number; at: number; until?: number; x?: number; y: number; text: string; color?: string; rot?: number; size?: number }> = ({ t, at, until = 1e9, x = 540, y, text, color = "#e53935", rot = -12, size = 120 }) => {
  if (t < at || t > until) return null;
  const k = clamp((t - at) / 0.18);
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${1 + (1 - k) * 1.8})`, opacity: k * (1 - ramp(t, until - 0.25, until)), fontFamily: DISPLAY, fontSize: size, color, border: `12px solid ${color}`, borderRadius: 24, padding: "14px 36px 4px", background: "rgba(255,255,255,0.12)", textShadow: "0 0 2px rgba(0,0,0,0.3)", whiteSpace: "nowrap" }}>{text}</div>
  );
};

/** Card with a small heading — award plaques, notices. */
export const Card: React.FC<{ t: number; at: number; until?: number; x?: number; y: number; width?: number; children: React.ReactNode; bg?: string; border?: string; rot?: number }> = ({ t, at, until = 1e9, x = 540, y, width = 860, children, bg = "rgba(255,255,255,0.96)", border = OUTLINE, rot = 0 }) => {
  if (t < at || t > until) return null;
  const k = clamp((t - at) / 0.4);
  return (
    <div style={{ position: "absolute", left: x - width / 2, top: y, width, transform: `translateY(${(1 - easeOutBack(k)) * 60}px) rotate(${rot}deg) scale(${0.85 + 0.15 * easeOutBack(k)})`, opacity: clamp(k * 2.5) * (1 - ramp(t, until - 0.3, until)), background: bg, border: `6px solid ${border}`, borderRadius: 30, padding: "26px 30px", boxShadow: "0 18px 0 rgba(0,0,0,0.3)", textAlign: "center" }}>
      {children}
    </div>
  );
};

export const Flash: React.FC<{ t: number; at: number; dur?: number; color?: string; peak?: number }> = ({ t, at, dur = 0.35, color = "#fff", peak = 0.85 }) => {
  if (t < at || t > at + dur) return null;
  return <div style={{ position: "absolute", inset: 0, background: color, opacity: peak * (1 - (t - at) / dur) }} />;
};

/** Comic speed lines for punch zooms. */
export const SpeedLines: React.FC<{ t: number; at: number; dur?: number; cx?: number; cy?: number; color?: string }> = ({ t, at, dur = 0.8, cx = 540, cy = 760, color = "rgba(255,255,255,0.85)" }) => {
  if (t < at || t > at + dur) return null;
  const k = (t - at) / dur;
  const lines = Array.from({ length: 44 }, (_, i) => {
    const a = (i / 44) * Math.PI * 2 + (i % 3) * 0.05, r0 = 430 + ((i * 97) % 160) - k * 120, r1 = 1300;
    return <line key={i} x1={cx + Math.cos(a) * r0} y1={cy + Math.sin(a) * r0} x2={cx + Math.cos(a) * r1} y2={cy + Math.sin(a) * r1} stroke={color} strokeWidth={6 + (i % 4) * 5} strokeLinecap="round" />;
  });
  return <svg style={{ position: "absolute", inset: 0, opacity: Math.sin(Math.PI * k) }} width={1080} height={1920}>{lines}</svg>;
};

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.5 }) => (
  <div style={{ position: "absolute", inset: 0, background: `radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,${strength}) 100%)`, pointerEvents: "none" }} />
);

/** Small scientific footnote. */
export const Footnote: React.FC<{ t: number; at: number; until?: number; y?: number; children: React.ReactNode }> = ({ t, at, until = 1e9, y = 1250, children }) => {
  const o = life(t, at, until, 0.4, 0.3);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 80, width: 860, top: y, textAlign: "center", opacity: o }}>
      <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 25, color: "#fff", background: "rgba(10,14,24,0.62)", padding: "8px 18px", borderRadius: 12, lineHeight: 1.45, display: "inline-block" }}>{children}</span>
    </div>
  );
};

export const Mono: React.FC<{ children: React.ReactNode; size?: number; color?: string }> = ({ children, size = 40, color = "#7CFC9A" }) => <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: size, color }}>{children}</span>;
