import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame } from "remotion";
import { drift } from "../motion/noise";
import { lerp, mixColor } from "../motion/interp";

/**
 * Lighting system: atmospheric light fields that stand in for real light sources.
 *
 * NightField — the reference's "violet + ember" rig: one low, off-centre violet bloom below frame and a
 * warm ember counter-light in the opposite lower corner; the top half stays near-black for typography.
 * DayField — the lavender "lab": soft flat light, blueprint grid, violet fade at the bottom edge.
 */
export type NightPalette = { base: string; deep: string; bloom: string; bloom2: string; ember: string; emberDeep: string };

export const DEFAULT_NIGHT: NightPalette = {
  base: "#07060B",
  deep: "#1A0B2E",
  bloom: "#5A22D6",
  bloom2: "#7638E8",
  ember: "#B8472A",
  emberDeep: "#5A1A14",
};

const soft = (color: string, alpha: number) => {
  // approximate a gaussian falloff with several stops — avoids the hard "CSS gradient" look
  const a = (k: number) => `color-mix(in srgb, ${color} ${Math.round(alpha * k * 100)}%, transparent)`;
  return `${a(1)} 0%, ${a(0.72)} 22%, ${a(0.4)} 42%, ${a(0.16)} 62%, ${a(0.04)} 80%, transparent 100%`;
};

export const NightField: React.FC<{
  palette?: Partial<NightPalette>;
  /** 0..1.5 overall light level */
  intensity?: number;
  /** horizontal centre of the violet bloom (0..1) */
  bloomX?: number;
  /** horizontal centre of the ember (0..1) */
  emberX?: number;
  /** 0..1.5 ember strength */
  ember?: number;
  /** vertical height of light spill (1 = default) */
  height?: number;
  seed?: number;
  /** 0..1 blend toward a lavender dawn (used for "clarity") */
  lift?: number;
  style?: React.CSSProperties;
}> = ({ palette, intensity = 1, bloomX = 0.62, emberX = 0.12, ember = 1, height = 1, seed = 1, lift = 0, style }) => {
  const f = useCurrentFrame();
  const P = { ...DEFAULT_NIGHT, ...palette };
  const bx = (bloomX + drift(f, seed, 0.006) * 0.06) * 100;
  const ex = (emberX + drift(f, seed + 9, 0.005) * 0.05) * 100;
  const breathe = 1 + drift(f, seed + 4, 0.012) * 0.06;
  const I = intensity * breathe;
  const h = height;
  const base = lift > 0 ? mixColor(P.base, "#EDE6FA", lift) : P.base;
  return (
    <AbsoluteFill style={{ background: base, overflow: "hidden", ...style }}>
      <AbsoluteFill
        style={{
          background: [
            `radial-gradient(${78 * h}% ${62 * h}% at ${bx}% ${108}%, ${soft(P.bloom, 0.95 * I)})`,
            `radial-gradient(${46 * h}% ${44 * h}% at ${bx + 6}% ${104}%, ${soft(P.bloom2, 0.55 * I)})`,
            `radial-gradient(${52 * h}% ${46 * h}% at ${ex}% ${110}%, ${soft(P.ember, 0.75 * I * ember)})`,
            `radial-gradient(${70 * h}% ${60 * h}% at ${(bx + ex) / 2}% ${112}%, ${soft(P.emberDeep, 0.6 * I * ember)})`,
            `radial-gradient(120% ${90 * h}% at 50% 120%, ${soft(P.deep, 0.9 * I)})`,
          ].join(","),
          opacity: 1 - lift * 0.55,
        }}
      />
      {lift > 0 && (
        <AbsoluteFill
          style={{
            background: `radial-gradient(90% 80% at 50% 45%, rgba(255,255,255,${0.55 * lift}) 0%, rgba(238,229,255,${0.4 * lift}) 45%, transparent 100%)`,
          }}
        />
      )}
    </AbsoluteFill>
  );
};

export const DayField: React.FC<{
  offsetX?: number;
  offsetY?: number;
  gridAlpha?: number;
  columns?: number;
  fade?: number;
  style?: React.CSSProperties;
}> = ({ offsetX = 0, offsetY = 0, gridAlpha = 0.09, columns = 6, fade = 1, style }) => {
  const cell = 1920 / columns;
  const ox = ((-offsetX % cell) + cell) % cell;
  const oy = ((-offsetY % cell) + cell) % cell;
  return (
    <AbsoluteFill style={{ background: "#F6F2FD", overflow: "hidden", ...style }}>
      <AbsoluteFill
        style={{
          backgroundImage: `linear-gradient(to right, rgba(70,30,140,${gridAlpha}) 1.5px, transparent 1.5px), linear-gradient(to bottom, rgba(70,30,140,${gridAlpha}) 1.5px, transparent 1.5px)`,
          backgroundSize: `${cell}px ${cell}px`,
          backgroundPosition: `${ox}px ${oy}px`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `linear-gradient(to bottom, rgba(255,255,255,0.7) 0%, rgba(255,255,255,0) 35%, rgba(255,255,255,0) 62%, rgba(172,116,255,${0.28 * fade}) 88%, rgba(118,56,232,${0.42 * fade}) 100%)`,
        }}
      />
      <AbsoluteFill
        style={{ background: `radial-gradient(60% 50% at 8% 108%, rgba(232,120,90,${0.22 * fade}) 0%, transparent 70%)` }}
      />
    </AbsoluteFill>
  );
};

/** Film grain from pre-generated deterministic tiles. Kills gradient banding; reads as "shot", not "rendered". */
export const Grain: React.FC<{ opacity?: number; blend?: React.CSSProperties["mixBlendMode"] }> = ({ opacity = 0.07, blend = "overlay" }) => {
  const f = useCurrentFrame();
  const i = f % 6;
  const ox = Math.floor(((f * 73) % 384) as number);
  const oy = Math.floor(((f * 131) % 384) as number);
  return (
    <AbsoluteFill
      style={{
        backgroundImage: `url(${staticFile(`textures/grain_${i}.png`)})`,
        backgroundSize: "384px 384px",
        backgroundPosition: `${ox}px ${oy}px`,
        opacity,
        mixBlendMode: blend,
        pointerEvents: "none",
      }}
    />
  );
};

export const Vignette: React.FC<{ strength?: number; color?: string }> = ({ strength = 0.45, color = "8,4,16" }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(120% 100% at 50% 45%, rgba(${color},0) 55%, rgba(${color},${strength}) 100%)`,
      pointerEvents: "none",
    }}
  />
);

/** A soft directional light sweep (specular pass) across a surface. p: 0..1 position of the sweep. */
export const LightSweep: React.FC<{ p: number; angle?: number; width?: number; alpha?: number; color?: string }> = ({
  p,
  angle = 105,
  width = 18,
  alpha = 0.22,
  color = "255,255,255",
}) => {
  const c = lerp(-30, 130, p);
  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(${angle}deg, transparent ${c - width}%, rgba(${color},${alpha}) ${c}%, transparent ${c + width}%)`,
        mixBlendMode: "screen",
        pointerEvents: "none",
      }}
    />
  );
};
