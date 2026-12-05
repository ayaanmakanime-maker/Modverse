import React from "react";
import { useCurrentFrame } from "remotion";
import { ease } from "../motion/easing";
import { tween } from "../motion/interp";

/**
 * Chart & data-visualisation engine. Charts animate the way data behaves: lines draw along their
 * path, bars grow from a shared baseline in sequence, values count. No decorative motion.
 */

/** Smooth path through points (Catmull–Rom → cubic Bézier, tension 0.5). */
export function smoothPath(pts: Array<[number, number]>, tension = 0.5): string {
  if (pts.length < 2) return "";
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i - 1] ?? pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] ?? p2;
    const c1x = p1[0] + ((p2[0] - p0[0]) / 6) * tension * 2, c1y = p1[1] + ((p2[1] - p0[1]) / 6) * tension * 2;
    const c2x = p2[0] - ((p3[0] - p1[0]) / 6) * tension * 2, c2y = p2[1] - ((p3[1] - p1[1]) / 6) * tension * 2;
    d += ` C ${c1x.toFixed(2)} ${c1y.toFixed(2)}, ${c2x.toFixed(2)} ${c2y.toFixed(2)}, ${p2[0].toFixed(2)} ${p2[1].toFixed(2)}`;
  }
  return d;
}

export const LineChart: React.FC<{
  data: number[];
  w: number;
  h: number;
  at: number;
  dur?: number;
  min?: number;
  max?: number;
  color?: string;
  width?: number;
  area?: string;
  dot?: boolean;
  pad?: number;
}> = ({ data, w, h, at, dur = 36, min, max, color = "#7638E8", width = 3, area, dot = true, pad = 6 }) => {
  const f = useCurrentFrame();
  const lo = min ?? Math.min(...data), hi = max ?? Math.max(...data);
  const pts = data.map((v, i): [number, number] => [pad + (i / (data.length - 1)) * (w - pad * 2), pad + (1 - (v - lo) / (hi - lo || 1)) * (h - pad * 2)]);
  const p = tween(f, at, at + dur, 0, 1, ease.cubicOut);
  const d = smoothPath(pts);
  const last = pts[Math.max(0, Math.min(pts.length - 1, Math.round(p * (pts.length - 1))))];
  const clipW = pad + p * (w - pad * 2);
  const id = `lc${Math.round(w + h + data.length * 7 + (data[0] ?? 0))}`;
  return (
    <svg width={w} height={h} style={{ overflow: "visible", display: "block" }}>
      <defs>
        <clipPath id={id}>
          <rect x={0} y={-20} width={clipW} height={h + 40} />
        </clipPath>
        {area && (
          <linearGradient id={id + "g"} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={area} stopOpacity={0.28} />
            <stop offset="1" stopColor={area} stopOpacity={0} />
          </linearGradient>
        )}
      </defs>
      <g clipPath={`url(#${id})`}>
        {area && <path d={`${d} L ${pts[pts.length - 1][0]} ${h} L ${pts[0][0]} ${h} Z`} fill={`url(#${id}g)`} />}
        <path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" />
      </g>
      {dot && p > 0.02 && (
        <g transform={`translate(${p >= 0.999 ? pts[pts.length - 1][0] : clipW}, ${p >= 0.999 ? pts[pts.length - 1][1] : last[1]})`} opacity={p >= 0.999 ? 1 : 0}>
          <circle r={width * 3.2} fill={color} opacity={0.18} />
          <circle r={width * 1.5} fill={color} stroke="#fff" strokeWidth={1.5} />
        </g>
      )}
    </svg>
  );
};

export const BarChart: React.FC<{
  data: number[];
  w: number;
  h: number;
  at: number;
  step?: number;
  dur?: number;
  max?: number;
  colors?: (i: number) => string;
  gap?: number;
  radius?: number;
}> = ({ data, w, h, at, step = 3, dur = 20, max, colors = () => "#7638E8", gap = 0.36, radius = 5 }) => {
  const f = useCurrentFrame();
  const hi = max ?? Math.max(...data);
  const bw = w / (data.length + (data.length - 1) * gap) ;
  return (
    <svg width={w} height={h} style={{ display: "block", overflow: "visible" }}>
      {data.map((v, i) => {
        const p = tween(f, at + i * step, at + i * step + dur, 0, 1, ease.quintOut);
        const bh = (v / hi) * h * p;
        const x = i * bw * (1 + gap);
        return <rect key={i} x={x} y={h - bh} width={bw} height={Math.max(0, bh)} rx={Math.min(radius, bh / 2)} fill={colors(i)} />;
      })}
    </svg>
  );
};

/** Progress ring. */
export const Ring: React.FC<{ value: number; size: number; stroke?: number; color?: string; track?: string; at: number; dur?: number }> = ({
  value,
  size,
  stroke = 8,
  color = "#7638E8",
  track = "rgba(118,56,232,0.14)",
  at,
  dur = 40,
}) => {
  const f = useCurrentFrame();
  const p = tween(f, at, at + dur, 0, value, ease.quintOut);
  const r = (size - stroke) / 2;
  return (
    <svg width={size} height={size} style={{ display: "block", transform: "rotate(-90deg)" }}>
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={track} strokeWidth={stroke} />
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" pathLength={1} strokeDasharray={`${p} 1`} />
    </svg>
  );
};

/** Animated stroke draw-on for any SVG path (uses normalised pathLength). */
export const DrawPath: React.FC<{ d: string; p: number; stroke?: string; width?: number; dash?: string; opacity?: number }> = ({
  d,
  p,
  stroke = "#7638E8",
  width = 2,
  opacity = 1,
}) => <path d={d} fill="none" stroke={stroke} strokeWidth={width} strokeLinecap="round" pathLength={1} strokeDasharray={`${Math.max(0.0001, p)} 1`} opacity={opacity} />;
