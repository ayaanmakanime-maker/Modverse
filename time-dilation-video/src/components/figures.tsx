// Stylised human figures for the twin comparison.
import React from "react";
import { COLORS } from "./overlay";

/** Bust silhouette; `grey` 0..1 greys the hair, `age` 0..1 adds lines and slouch. */
export const Person: React.FC<{ x: number; y: number; size?: number; color?: string; grey?: number; opacity?: number }> = ({
  x,
  y,
  size = 200,
  color = COLORS.blue,
  grey = 0,
  opacity = 1,
}) => {
  const hair = `rgb(${Math.round(40 + 170 * grey)},${Math.round(36 + 172 * grey)},${Math.round(44 + 170 * grey)})`;
  return (
    <svg
      viewBox="-100 -110 200 220"
      width={size}
      height={size * 1.1}
      style={{ position: "absolute", left: x - size / 2, top: y - size * 0.55, opacity, filter: `drop-shadow(0 0 14px ${color}77)` }}
    >
      <defs>
        <linearGradient id={`body-${color.slice(1)}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={color} stopOpacity={0.55} />
          <stop offset="1" stopColor={color} stopOpacity={0.05} />
        </linearGradient>
      </defs>
      <path d="M-78,110 C-78,50 -50,30 0,30 C50,30 78,50 78,110 Z" fill={`url(#body-${color.slice(1)})`} stroke={color} strokeWidth={2.5} />
      <circle cx={0} cy={-25} r={42} fill="#0b1628" stroke={color} strokeWidth={2.5} />
      <path d="M-44,-28 C-46,-80 46,-80 44,-28 C36,-52 -30,-58 -44,-28 Z" fill={hair} />
      {grey > 0.3 && (
        <g stroke={color} strokeOpacity={(grey - 0.3) * 1.2} strokeWidth={1.4} fill="none">
          <path d="M-18,-12 q6,4 12,0" />
          <path d="M6,-12 q6,4 12,0" />
          <path d="M-14,8 q14,8 28,0" />
        </g>
      )}
    </svg>
  );
};

/** Astronaut bust with a gold visor. */
export const Astronaut: React.FC<{ x: number; y: number; size?: number; color?: string; opacity?: number }> = ({
  x,
  y,
  size = 200,
  color = COLORS.gold,
  opacity = 1,
}) => (
  <svg
    viewBox="-100 -110 200 220"
    width={size}
    height={size * 1.1}
    style={{ position: "absolute", left: x - size / 2, top: y - size * 0.55, opacity, filter: `drop-shadow(0 0 14px ${color}77)` }}
  >
    <defs>
      <linearGradient id="suit" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#e9eef6" stopOpacity={0.55} />
        <stop offset="1" stopColor="#e9eef6" stopOpacity={0.05} />
      </linearGradient>
      <linearGradient id="visor" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#ffe3a0" />
        <stop offset="0.5" stopColor="#c07a1e" />
        <stop offset="1" stopColor="#3a2208" />
      </linearGradient>
    </defs>
    <path d="M-80,110 C-80,46 -52,26 0,26 C52,26 80,46 80,110 Z" fill="url(#suit)" stroke={color} strokeWidth={2.5} />
    <rect x={-26} y={52} width={52} height={30} rx={5} fill="none" stroke={color} strokeWidth={2} />
    <circle cx={0} cy={-26} r={54} fill="#111b2c" stroke="#e9eef6" strokeWidth={3} />
    <ellipse cx={0} cy={-24} rx={38} ry={30} fill="url(#visor)" />
    <path d="M-26,-40 q12,-12 30,-10" stroke="#fff" strokeOpacity={0.7} strokeWidth={4} fill="none" strokeLinecap="round" />
  </svg>
);
