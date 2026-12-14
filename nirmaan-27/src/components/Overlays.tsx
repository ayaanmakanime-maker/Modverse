/** 2D overlays: film grain, vignette, transitions (energy wave, flare, light sweep), logos, QR code, SPARC badge. */
import QRCodeLib from "qrcode";
import React, { useMemo } from "react";
import { Img, staticFile, useCurrentFrame } from "remotion";
import { ease } from "../animations/easing";
import { clamp, env, inv, lerp } from "../animations/interp";
import { LOGOS } from "../config/event";
import { COLORS } from "../config/theme";

export const Fill: React.FC<{ children?: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ position: "absolute", inset: 0, ...style }}>{children}</div>
);

/** Fine animated film grain (feTurbulence reseeded every frame). */
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.05 }) => {
  const f = useCurrentFrame();
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity, mixBlendMode: "overlay", pointerEvents: "none" }}>
      <filter id={`g${f}`}>
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 97} stitchTiles="stitch" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="100%" height="100%" filter={`url(#g${f})`} />
    </svg>
  );
};

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.6 }) => (
  <Fill style={{ background: `radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(6,3,14,${strength}) 100%)`, pointerEvents: "none" }} />
);

/** Expanding energy shockwave from a point: ring + bright core + colour fill. p: 0..1 */
export const EnergyWave: React.FC<{ at: number; dur?: number; cx?: number; cy?: number; fadeOut?: number; color?: string }> = ({ at, dur = 30, cx = 540, cy = 960, fadeOut = 0, color = COLORS.orange }) => {
  const f = useCurrentFrame();
  const p = inv(at, at + dur, f);
  if (p <= 0) return null;
  const r = ease.in(p) * 2400 + 20;
  const fade = fadeOut > 0 ? 1 - inv(at + dur, at + dur + fadeOut, f) : 1;
  if (fade <= 0) return null;
  return (
    <Fill style={{ pointerEvents: "none", opacity: fade }}>
      <div style={{ position: "absolute", left: cx - r, top: cy - r, width: 2 * r, height: 2 * r, borderRadius: "50%",
        background: `radial-gradient(circle, rgba(255,240,215,${0.9 * p}) 0%, ${color}${Math.round(clamp(p * 1.4) * 200).toString(16).padStart(2, "0")} ${lerp(30, 62, p)}%, rgba(119,58,255,${0.85 * p}) 78%, rgba(119,58,255,0) 82%)`,
        boxShadow: `0 0 ${80 + 120 * p}px ${30 * p}px rgba(255,170,110,${0.5 * (1 - p * 0.5)})`, filter: `blur(${6 + 10 * p}px)` }} />
    </Fill>
  );
};

/** Radial light flare (transition into / out of a bright point). level 0..1 */
export const Flare: React.FC<{ level: number; cx?: number; cy?: number; color?: string; size?: number }> = ({ level, cx = 540, cy = 960, color = "#FFD7A8", size = 1500 }) => {
  if (level <= 0.002) return null;
  const r = size * (0.25 + 0.75 * level);
  return (
    <Fill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: cx - r, top: cy - r, width: 2 * r, height: 2 * r, borderRadius: "50%", opacity: clamp(level * 1.2),
        background: `radial-gradient(circle, rgba(255,255,255,${level}) 0%, ${color} 18%, rgba(255,135,79,${0.6 * level}) 40%, rgba(119,58,255,${0.35 * level}) 62%, rgba(119,58,255,0) 72%)`, mixBlendMode: "screen" }} />
      <Fill style={{ background: `rgba(255,236,214,${Math.max(0, level - 0.55) * 2.0})` }} />
    </Fill>
  );
};

/** Diagonal gold light band sweeping across the frame (wipe). p 0..1 */
export const LightSweep: React.FC<{ p: number; angle?: number; color?: string }> = ({ p, angle = 112, color = "255,214,160" }) => {
  if (p <= 0 || p >= 1) return null;
  const x = lerp(-40, 140, p);
  return (
    <Fill style={{ pointerEvents: "none", mixBlendMode: "screen",
      background: `linear-gradient(${angle}deg, rgba(${color},0) ${x - 22}%, rgba(${color},0.55) ${x - 6}%, rgba(255,255,255,0.95) ${x}%, rgba(${color},0.55) ${x + 6}%, rgba(${color},0) ${x + 22}%)` }} />
  );
};

/** A logo from the poster (never redrawn), revealed by a soft mask wipe with a glint, optionally lifted on a plate. */
export const Logo: React.FC<{
  id: keyof typeof LOGOS;
  height: number;
  at?: number;
  dur?: number;
  out?: number;
  style?: React.CSSProperties;
  glint?: boolean;
}> = ({ id, height, at = 0, dur = 30, out, style, glint = true }) => {
  const f = useCurrentFrame();
  const L = LOGOS[id];
  const w = (L.w / L.h) * height;
  const p = ease.out(inv(at, at + dur, f));
  const o = out !== undefined ? 1 - ease.in(inv(out, out + 14, f)) : 1;
  const g = inv(at + dur * 0.4, at + dur * 1.6, f);
  if (p <= 0 || o <= 0) return <div style={{ width: w, height, ...style }} />;
  return (
    <div style={{ position: "relative", width: w, height, opacity: o, ...style }}>
      <Img src={staticFile(L.src)} style={{ width: w, height, display: "block",
        WebkitMaskImage: `linear-gradient(100deg, #000 ${p * 130 - 30}%, transparent ${p * 130}%)`, maskImage: `linear-gradient(100deg, #000 ${p * 130 - 30}%, transparent ${p * 130}%)`,
        transform: `translateY(${(1 - p) * 10}px)`, filter: p < 0.99 ? `blur(${(1 - p) * 4}px)` : undefined }} />
      {glint && g > 0 && g < 1 && (
        <div style={{ position: "absolute", inset: 0, mixBlendMode: "screen",
          WebkitMaskImage: `url(${staticFile(L.src)})`, WebkitMaskSize: "100% 100%", maskImage: `url(${staticFile(L.src)})`, maskSize: "100% 100%",
          background: `linear-gradient(105deg, rgba(255,255,255,0) ${g * 160 - 40}%, rgba(255,244,220,0.9) ${g * 160 - 25}%, rgba(255,255,255,0) ${g * 160 - 10}%)` }} />
      )}
    </div>
  );
};

/** Thin vertical divider used between logos. */
export const Divider: React.FC<{ height: number; at?: number; color?: string }> = ({ height, at = 0, color = "rgba(248,245,255,0.55)" }) => {
  const f = useCurrentFrame();
  const p = ease.out(inv(at, at + 24, f));
  return <div style={{ width: 2, height: height * p, background: color, alignSelf: "center", borderRadius: 1 }} />;
};

/** QR code (qrcode library, error correction L: the long URL then fits version 9 = 53 modules, larger modules than M) drawn as crisp SVG modules on a white plate with a quiet zone. Static. */
export const QR: React.FC<{ url: string; size: number }> = ({ url, size }) => {
  const qr = useMemo(() => QRCodeLib.create(url, { errorCorrectionLevel: "L" }), [url]);
  const n = qr.modules.size;
  const quiet = 4;
  const total = n + 2 * quiet;
  const rects: React.ReactNode[] = [];
  for (let y = 0; y < n; y++) {
    let run = -1;
    for (let x = 0; x <= n; x++) {
      const on = x < n && qr.modules.get(y, x);
      if (on && run < 0) run = x;
      if (!on && run >= 0) {
        rects.push(<rect key={`${y}-${run}`} x={run + quiet} y={y + quiet} width={x - run} height={1.02} fill="#0B0618" />);
        run = -1;
      }
    }
  }
  return (
    <svg width={size} height={size} viewBox={`0 0 ${total} ${total}`} shapeRendering="crispEdges" style={{ display: "block", background: "#FFFFFF", borderRadius: size * 0.035 }}>
      {rects}
    </svg>
  );
};

/** Subtle persistent SPARC mark (white treatment of the official logo) for the middle of the reel. */
export const SparcBadge: React.FC<{ from: number; to: number; x?: number; y?: number; height?: number; opacity?: number }> = ({ from, to, x = 80, y = 200, height = 64, opacity = 0.78 }) => {
  const f = useCurrentFrame();
  const a = env(f, from, from + 24, to - 18, to);
  if (a <= 0) return null;
  const L = LOGOS.sparc;
  return <Img src={staticFile(L.src)} style={{ position: "absolute", left: x, top: y, height, width: (L.w / L.h) * height, opacity: a * opacity }} />;
};
