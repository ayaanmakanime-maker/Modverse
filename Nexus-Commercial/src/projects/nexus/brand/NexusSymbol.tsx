import React from "react";
import { FONTS } from "../../../engine/typography/fonts";
import { C, SYMBOL as S } from "./tokens";

/**
 * The Nexus symbol — "the woven N".
 * Two offset pillars (the right one raised: forward lift) joined by a diagonal that passes over the
 * left pillar and under the right one. Separate parts interlocking into one: the product promise.
 *
 * `parts` lets the construction animation offset each piece independently.
 */
type PartT = { dx?: number; dy?: number; o?: number; r?: number };

export const NexusSymbol: React.FC<{
  size?: number;
  bg?: string;
  mono?: string;
  parts?: { left?: PartT; diag?: PartT; right?: PartT };
  style?: React.CSSProperties;
  idSuffix?: string;
  /** "dark" = for dark backgrounds (pale pillars); "light" = ink pillars for light backgrounds */
  tone?: "dark" | "light";
}> = ({ size = 64, bg = C.nearBlack, mono, parts = {}, style, idSuffix = "", tone = "dark" }) => {
  const id = `nx${idSuffix}`;
  const tf = (p?: PartT, cx = 50, cy = 50) => `translate(${p?.dx ?? 0} ${p?.dy ?? 0}) rotate(${p?.r ?? 0} ${cx} ${cy})`;
  const L = S.left, R = S.right, D = S.diag;
  const sw = S.stroke;
  const knock = sw + S.gap * 2;
  const pillarFill = mono ?? `url(#${id}p)`;
  const pillarFillR = mono ?? `url(#${id}pr)`;
  const diagFill = mono ?? `url(#${id}d)`;
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" style={{ display: "block", overflow: "visible", ...style }}>
      <defs>
        <linearGradient id={`${id}p`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={tone === "dark" ? "#FFFFFF" : "#2B1A4A"} />
          <stop offset="1" stopColor={tone === "dark" ? "#CDB8FF" : "#170E2A"} />
        </linearGradient>
        <linearGradient id={`${id}pr`} x1="0" y1="0" x2="0.4" y2="1">
          <stop offset="0" stopColor={tone === "dark" ? "#F6F1FF" : "#3A2563"} />
          <stop offset="1" stopColor={tone === "dark" ? "#BFA2FF" : "#1C1133"} />
        </linearGradient>
        <linearGradient id={`${id}d`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor={C.soft} />
          <stop offset="1" stopColor={C.primary} />
        </linearGradient>
      </defs>
      <g transform={tf(parts.left, L.x, (L.y1 + L.y2) / 2)} opacity={parts.left?.o ?? 1}>
        <Capsule x1={L.x} y1={L.y1} x2={L.x} y2={L.y2} w={sw} fill={pillarFill} />
      </g>
      <g transform={tf(parts.diag, 50, 50)} opacity={parts.diag?.o ?? 1}>
        {/* knockout gap: the diagonal passes over the left pillar */}
        {!mono && <Capsule x1={D.x1} y1={D.y1} x2={D.x2} y2={D.y2} w={knock} fill={bg} />}
        <Capsule x1={D.x1} y1={D.y1} x2={D.x2} y2={D.y2} w={sw} fill={diagFill} />
      </g>
      <g transform={tf(parts.right, R.x, (R.y1 + R.y2) / 2)} opacity={parts.right?.o ?? 1}>
        {/* the right pillar sits in front of the diagonal */}
        {!mono && <Capsule x1={R.x} y1={R.y1} x2={R.x} y2={R.y2} w={knock} fill={bg} />}
        <Capsule x1={R.x} y1={R.y1} x2={R.x} y2={R.y2} w={sw} fill={pillarFillR} />
      </g>
    </svg>
  );
};

/** A stadium shape between two points (rect-based so gradients map correctly). */
const Capsule: React.FC<{ x1: number; y1: number; x2: number; y2: number; w: number; fill: string }> = ({ x1, y1, x2, y2, w, fill }) => {
  const len = Math.hypot(x2 - x1, y2 - y1);
  const ang = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI;
  return <rect x={x1 - w / 2} y={y1 - w / 2} width={len + w} height={w} rx={w / 2} fill={fill} transform={`rotate(${ang} ${x1} ${y1})`} />;
};

export const Wordmark: React.FC<{ size?: number; color?: string; style?: React.CSSProperties }> = ({ size = 64, color = C.lavender, style }) => (
  <span
    style={{
      fontFamily: FONTS.sans,
      fontWeight: 620,
      fontSize: size,
      letterSpacing: "-0.045em",
      color,
      lineHeight: 1,
      fontFeatureSettings: "'ss01' on, 'kern' on",
      ...style,
    }}
  >
    Nexus
  </span>
);

export const Lockup: React.FC<{ size?: number; bg?: string; color?: string; tone?: "dark" | "light"; style?: React.CSSProperties }> = ({ size = 64, bg, color, tone, style }) => (
  <div style={{ display: "flex", alignItems: "center", gap: size * 0.26, ...style }}>
    <NexusSymbol size={size * 1.3} bg={bg} tone={tone} idSuffix="lk" />
    <Wordmark size={size} color={color} style={{ marginTop: -size * 0.06 }} />
  </div>
);
