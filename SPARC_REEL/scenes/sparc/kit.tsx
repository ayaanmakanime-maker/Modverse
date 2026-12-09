import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { ease, Ease } from "../engine/motion/easing";
import { clamp, tween } from "../engine/motion/interp";
import { noise1 } from "../engine/motion/noise";
import { C, F } from "./brand";

/** Deep-purple atmospheric field: two slow light pools over the void, film grain, vignette. */
export const Backdrop: React.FC<{ glowX?: number; glowY?: number; intensity?: number; tint?: string }> = ({
  glowX = 0.5,
  glowY = 0.42,
  intensity = 1,
  tint = C.royal,
}) => {
  const f = useCurrentFrame();
  const dx = noise1(f * 0.004, 3) * 0.06;
  const dy = noise1(f * 0.004, 7) * 0.04;
  return (
    <AbsoluteFill style={{ background: C.void }}>
      <AbsoluteFill
        style={{
          opacity: intensity,
          background: `radial-gradient(70% 45% at ${(glowX + dx) * 100}% ${(glowY + dy) * 100}%, ${tint}cc 0%, ${C.deep}88 45%, transparent 78%),
                       radial-gradient(60% 35% at ${(1 - glowX - dx) * 100}% ${(glowY + 0.42) * 100}%, ${C.deep} 0%, transparent 70%)`,
        }}
      />
    </AbsoluteFill>
  );
};

export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.06 }) => {
  const f = useCurrentFrame();
  const seed = (f * 7919) % 997;
  return (
    <AbsoluteFill style={{ opacity, mixBlendMode: "overlay", pointerEvents: "none" }}>
      <svg width="100%" height="100%">
        <filter id={`g${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.55 }) => (
  <AbsoluteFill
    style={{ pointerEvents: "none", background: `radial-gradient(120% 80% at 50% 45%, transparent 55%, rgba(8,5,20,${strength}) 100%)` }}
  />
);

/** Macro-lens depth of field: soft blur bands at the top and bottom of the frame. */
export const DofBands: React.FC<{ top?: number; bottom?: number; blur?: number }> = ({ top = 520, bottom = 560, blur = 10 }) => (
  <>
    <div
      style={{
        position: "absolute", left: 0, right: 0, top: 0, height: top, backdropFilter: `blur(${blur}px)`,
        WebkitMaskImage: "linear-gradient(to bottom, black 35%, transparent)", maskImage: "linear-gradient(to bottom, black 35%, transparent)",
      }}
    />
    <div
      style={{
        position: "absolute", left: 0, right: 0, bottom: 0, height: bottom, backdropFilter: `blur(${blur}px)`,
        WebkitMaskImage: "linear-gradient(to top, black 35%, transparent)", maskImage: "linear-gradient(to top, black 35%, transparent)",
      }}
    />
  </>
);

export type Tok = { t: string; c?: string; w?: number };

/**
 * Kinetic headline: each word rises out of a mask (no bouncing), lines stagger.
 * `at` is the local frame the first word starts; `step` frames between words.
 */
export const Title: React.FC<{
  lines: Tok[][];
  at: number;
  step?: number;
  size?: number;
  weight?: number;
  y: number;
  x?: number;
  align?: "center" | "left";
  exitAt?: number;
  exitDur?: number;
  lineHeight?: number;
  tracking?: number;
  color?: string;
  font?: string;
  dur?: number;
  wordAt?: number[]; // explicit per-word start frames (overrides step)
}> = ({ lines, at, step = 3, size = 96, weight = 700, y, x = 540, align = "center", exitAt, exitDur = 12, lineHeight = 1.02, tracking = -0.02, color = C.white, font = F.display, dur = 16, wordAt }) => {
  const f = useCurrentFrame();
  let k = 0;
  const exit = exitAt === undefined ? 0 : tween(f, exitAt, exitAt + exitDur, 0, 1, ease.exit);
  return (
    <div
      style={{
        position: "absolute", top: y, left: align === "center" ? 0 : x, width: align === "center" ? "100%" : undefined,
        textAlign: align, fontFamily: font, fontWeight: weight, fontSize: size, lineHeight, letterSpacing: `${tracking}em`, color,
        opacity: 1 - exit, filter: exit > 0 ? `blur(${exit * 10}px)` : undefined, transform: `translateY(${-exit * 18}px)`,
      }}
    >
      {lines.map((line, li) => (
        <div key={li} style={{ display: "flex", justifyContent: align === "center" ? "center" : "flex-start", gap: "0.26em" }}>
          {line.map((w, wi) => {
            const s = wordAt?.[k] ?? at + k * step;
            k++;
            const p = tween(f, s, s + dur, 0, 1, ease.typeIn);
            return (
              <span key={wi} style={{ display: "inline-block", overflow: "hidden", paddingBottom: "0.14em", marginBottom: "-0.14em", paddingTop: "0.04em" }}>
                <span
                  style={{
                    display: "inline-block", transform: `translateY(${(1 - p) * 105}%)`, opacity: clamp(p * 1.6),
                    color: w.c ?? color, fontWeight: w.w ?? weight,
                  }}
                >
                  {w.t}
                </span>
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

/** Small HUD label in mono caps with a status dot. */
export const Hud: React.FC<{ text: string; x: number; y: number; at: number; on?: number; color?: string; size?: number; align?: "left" | "center" }> = ({
  text, x, y, at, on = 1, color = C.neon, size = 24, align = "left",
}) => {
  const f = useCurrentFrame();
  const p = tween(f, at, at + 10, 0, 1, ease.quintOut);
  const shown = Math.round(text.length * p);
  return (
    <div
      style={{
        position: "absolute", left: align === "center" ? 0 : x, width: align === "center" ? "100%" : undefined, top: y,
        textAlign: align, fontFamily: F.mono, fontSize: size, letterSpacing: "0.14em", color: C.white, opacity: p * on,
        display: "flex", justifyContent: align === "center" ? "center" : "flex-start", alignItems: "center", gap: 12,
      }}
    >
      <span style={{ width: 9, height: 9, borderRadius: 9, background: color, boxShadow: `0 0 12px ${color}` }} />
      {text.slice(0, shown)}
    </div>
  );
};

/**
 * The official logo on its light plate. The artwork is never recoloured: on dark purple its navy needs a
 * light ground, so it sits on a #F5F3FF card exactly like the original's white. Reveal: light bloom ->
 * card opens -> symbol, wordmark, full name in sequence (layers cut from the original file).
 */
export const LogoCard: React.FC<{ at: number; cx?: number; cy: number; width: number; exitAt?: number; layered?: boolean; float?: boolean }> = ({
  at, cx = 540, cy, width, exitAt, layered = true, float = true,
}) => {
  const f = useCurrentFrame();
  const open = tween(f, at, at + 18, 0, 1, ease.expoOut);
  const bloom = tween(f, at - 6, at + 2, 0, 1, ease.quadInOut) * (1 - tween(f, at + 2, at + 26, 0, 1, ease.cubicOut));
  const exit = exitAt === undefined ? 0 : tween(f, exitAt, exitAt + 12, 0, 1, ease.exit);
  const ar = 1748 / 2640;
  const cardW = width;
  const cardH = width * ar + 40;
  const y0 = cy - cardH / 2 + (float ? Math.sin((f - at) / 40) * 4 : 0);
  const lay = (d: number) => (layered ? tween(f, at + d, at + d + 16, 0, 1, ease.typeIn) : open);
  return (
    <>
      <div
        style={{
          position: "absolute", left: cx - 360, top: cy - 360, width: 720, height: 720, borderRadius: "50%",
          background: `radial-gradient(circle, ${C.white} 0%, ${C.neon}88 30%, transparent 68%)`, opacity: bloom * 0.9,
          transform: `scale(${0.4 + bloom * 1.1})`, mixBlendMode: "screen",
        }}
      />
      <div
        style={{
          position: "absolute", left: cx - cardW / 2, top: y0, width: cardW, height: cardH, borderRadius: 34,
          background: `linear-gradient(160deg, #FFFFFF 0%, ${C.white} 55%, #ECE6FF 100%)`,
          boxShadow: `0 40px 120px rgba(112,40,217,${0.45 * open}), 0 0 0 1px rgba(255,255,255,0.6) inset`,
          clipPath: `inset(${(1 - open) * 50}% ${(1 - open) * 50}% round 34px)`, opacity: (open > 0 ? 1 : 0) * (1 - exit),
          transform: `scale(${0.94 + 0.06 * open - exit * 0.03})`, overflow: "hidden",
        }}
      >
        {(["symbol", "wordmark", "fullname"] as const).map((n, i) => (
          <Img
            key={n}
            src={staticFile(`branding/reveal_layer_${n}.png`)}
            style={{
              position: "absolute", left: 0, top: 20, width: cardW, height: cardW * ar,
              opacity: lay([4, 12, 20][i]), transform: `translateY(${(1 - lay([4, 12, 20][i])) * 14}px)`,
            }}
          />
        ))}
      </div>
    </>
  );
};

/** Signal pulse along an SVG path (neon dash travelling + faint full path). */
export const SignalPath: React.FC<{ d: string; at: number; dur: number; len: number; width?: number; color?: string; trace?: number; fadeAt?: number }> = ({
  d, at, dur, len, width = 4, color = C.neon, trace = 0.22, fadeAt,
}) => {
  const f = useCurrentFrame();
  const p = tween(f, at, at + dur, 0, 1, ease.quadInOut);
  const fade = fadeAt === undefined ? 1 : 1 - tween(f, fadeAt, fadeAt + 12, 0, 1);
  const head = p * (len + 160);
  return (
    <g opacity={fade * (f >= at ? 1 : 0)}>
      <path d={d} fill="none" stroke={color} strokeOpacity={trace} strokeWidth={width * 0.5} strokeDasharray={`${head} ${len * 2}`} />
      <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeDasharray={`120 ${len * 3}`} strokeDashoffset={-(head - 120)} style={{ filter: `drop-shadow(0 0 8px ${color})` }} />
    </g>
  );
};

/** Hard-cut flash used on impacts (short, not a random transition). */
export const Flash: React.FC<{ at: number; dur?: number; color?: string; peak?: number }> = ({ at, dur = 8, color = C.white, peak = 0.55 }) => {
  const f = useCurrentFrame();
  const o = f < at ? 0 : peak * (1 - tween(f, at, at + dur, 0, 1, ease.cubicOut));
  return <AbsoluteFill style={{ background: color, opacity: o, mixBlendMode: "screen", pointerEvents: "none" }} />;
};

export const fadeIO = (f: number, a: number, b: number, c: number, d: number, e: Ease = ease.quadInOut) =>
  f < c ? tween(f, a, b, 0, 1, e) : 1 - tween(f, c, d, 0, 1, e);
