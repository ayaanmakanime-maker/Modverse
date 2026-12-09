/**
 * SPARC motifs, drawn as vectors: the circuit brain (left loop of the logo), the processor (right loop)
 * and the infinity energy trail that joins them. Geometry is laid out to land exactly where the official
 * logo's loops sit when the LogoCard opens (cardWidth 900, cy 860 -> loops at (315,745) and (765,745)).
 */
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import { ease } from "../engine/motion/easing";
import { clamp, tween } from "../engine/motion/interp";
import { C } from "./brand";

function rng(seed: number) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

/** Brain silhouette (lateral view), unit-ish coordinates, x to the right = frontal lobe. */
function brainR(th: number) {
  const base = 1 / Math.sqrt(Math.cos(th) ** 2 / 1.0 + Math.sin(th) ** 2 / 0.52);
  const gyri = 0.035 * Math.sin(th * 11) + 0.02 * Math.sin(th * 23 + 1);
  const notch = th > 0.35 * Math.PI && th < 0.75 * Math.PI ? -0.12 * Math.sin(((th - 0.35 * Math.PI) / (0.4 * Math.PI)) * Math.PI) : 0; // temporal notch (y down = +)
  return base + gyri + notch;
}

export function useBrainGraph(seed = 5, n = 70) {
  return useMemo(() => {
    const r = rng(seed);
    const nodes: [number, number][] = [];
    while (nodes.length < n) {
      const x = r() * 2 - 1, y = r() * 1.5 - 0.75;
      const th = Math.atan2(y, x);
      if (Math.hypot(x, y) < brainR(th < 0 ? th + 2 * Math.PI : th) * 0.9) {
        if (nodes.every(([a, b]) => Math.hypot(a - x, b - y) > 0.14)) nodes.push([x, y]);
      }
    }
    const edges: [number, number][] = [];
    nodes.forEach((p, i) => {
      const near = nodes
        .map((q, j) => [Math.hypot(q[0] - p[0], q[1] - p[1]), j] as [number, number])
        .filter(([, j]) => j !== i)
        .sort((a, b) => a[0] - b[0])
        .slice(0, 3);
      near.forEach(([, j]) => {
        if (!edges.some(([a, b]) => (a === i && b === j) || (a === j && b === i))) edges.push([i, j]);
      });
    });
    const outline: string[] = [];
    for (let k = 0; k <= 160; k++) {
      const th = (k / 160) * Math.PI * 2;
      const rr = brainR(th);
      outline.push(`${k ? "L" : "M"}${(Math.cos(th) * rr).toFixed(4)} ${(Math.sin(th) * rr).toFixed(4)}`);
    }
    return { nodes, edges, outline: outline.join(" ") + "Z" };
  }, [seed, n]);
}

/** Circuit brain: outline draws on, then signals propagate from the back of the brain forward. */
export const BrainNet: React.FC<{ cx: number; cy: number; size: number; at: number; opacity?: number }> = ({ cx, cy, size, at, opacity = 1 }) => {
  const f = useCurrentFrame() - at;
  const g = useBrainGraph();
  const draw = tween(f, 0, 22, 0, 1, ease.quadInOut);
  const s = size / 2;
  return (
    <g transform={`translate(${cx} ${cy}) scale(${s})`} opacity={opacity}>
      <path d={g.outline} fill="none" stroke={C.neon} strokeWidth={2.4 / s} strokeOpacity={0.85} pathLength={1} strokeDasharray={`${draw} 1`} />
      <path d="M0.02 -0.72 C 0.05 -0.2, -0.04 0.2, 0.02 0.42" fill="none" stroke={C.neon} strokeOpacity={0.35 * draw} strokeWidth={1.6 / s} />
      {g.edges.map(([a, b], i) => {
        const pa = g.nodes[a], pb = g.nodes[b];
        const t0 = 8 + (Math.min(pa[0], pb[0]) + 1) * 14;
        const p = tween(f, t0, t0 + 10, 0, 1, ease.quadInOut);
        const pulse = ((f - t0) % 26) / 26;
        const live = f > t0 + 10;
        return (
          <g key={i}>
            <line x1={pa[0]} y1={pa[1]} x2={pa[0] + (pb[0] - pa[0]) * p} y2={pa[1] + (pb[1] - pa[1]) * p} stroke={C.violet} strokeWidth={1.4 / s} strokeOpacity={0.9} />
            {live && (
              <circle cx={pa[0] + (pb[0] - pa[0]) * pulse} cy={pa[1] + (pb[1] - pa[1]) * pulse} r={3 / s} fill={C.white} opacity={0.7 * Math.sin(pulse * Math.PI)} />
            )}
          </g>
        );
      })}
      {g.nodes.map(([x, y], i) => {
        const t0 = 8 + (x + 1) * 14;
        const on = tween(f, t0, t0 + 6, 0, 1, ease.quintOut);
        return <circle key={i} cx={x} cy={y} r={(3.4 + on * 2.2) / s} fill={on > 0.5 ? C.white : C.neon} opacity={0.25 + on * 0.75} />;
      })}
    </g>
  );
};

/** Processor icon with radiating traces (like the logo's right loop), drawn on with strokes. */
export const ChipIcon: React.FC<{ cx: number; cy: number; size: number; at: number; opacity?: number }> = ({ cx, cy, size, at, opacity = 1 }) => {
  const f = useCurrentFrame() - at;
  const d = (a: number, b: number) => tween(f, a, b, 0, 1, ease.quadInOut);
  const s = size / 2;
  const pins = useMemo(() => {
    const out: { x1: number; y1: number; x2: number; y2: number; bx: number; by: number }[] = [];
    [-0.24, 0, 0.24].forEach((k, i) => {
      const L = [0.62, 0.78, 0.62][i];
      out.push({ x1: k, y1: -0.36, x2: k, y2: -L, bx: k + (i - 1) * 0.12, by: -L - 0.06 });
      out.push({ x1: k, y1: 0.36, x2: k, y2: L, bx: k - (i - 1) * 0.12, by: L + 0.06 });
      out.push({ x1: -0.36, y1: k, x2: -L, y2: k, bx: -L - 0.06, by: k + (i - 1) * 0.12 });
      out.push({ x1: 0.36, y1: k, x2: L, y2: k, bx: L + 0.06, by: k - (i - 1) * 0.12 });
    });
    return out;
  }, []);
  return (
    <g transform={`translate(${cx} ${cy}) scale(${s})`} opacity={opacity} strokeLinecap="round" strokeLinejoin="round">
      <rect x={-0.36} y={-0.36} width={0.72} height={0.72} rx={0.08} fill="none" stroke={C.magenta} strokeWidth={3 / s} pathLength={1} strokeDasharray={`${d(0, 16)} 1`} />
      <rect x={-0.2} y={-0.2} width={0.4} height={0.4} rx={0.03} fill={C.magenta} fillOpacity={0.85 * d(10, 22)} />
      {pins.map((p, i) => {
        const k = d(8 + i * 1.2, 20 + i * 1.2);
        const pulse = ((f - 24 - i * 3) % 30) / 30;
        return (
          <g key={i}>
            <path d={`M${p.x1} ${p.y1} L${p.x2} ${p.y2} L${p.bx} ${p.by}`} fill="none" stroke={C.magenta} strokeWidth={2.2 / s} pathLength={1} strokeDasharray={`${k} 1`} />
            <circle cx={p.bx} cy={p.by} r={0.035} fill="none" stroke={C.magenta} strokeWidth={2 / s} opacity={k} />
            {f > 24 && <circle cx={p.x2 + (p.x1 - p.x2) * pulse} cy={p.y2 + (p.y1 - p.y2) * pulse} r={2.6 / s} fill={C.white} opacity={0.8 * Math.sin(pulse * Math.PI)} />}
          </g>
        );
      })}
    </g>
  );
};

/** Lemniscate points (lobes centred at cx±dx), y squashed/stretched to the logo's loop proportions. */
export function lemniscate(cx: number, cy: number, a: number, yScale = 1.3, n = 480): [number, number][] {
  const pts: [number, number][] = [];
  for (let i = 0; i <= n; i++) {
    // start at the crossing, go into the left loop (brain) first, then the right (chip)
    const t = Math.PI / 2 + (i / n) * Math.PI * 2;
    const d = 1 + Math.sin(t) ** 2;
    pts.push([cx + (a * Math.cos(t)) / d, cy + (yScale * a * Math.sin(t) * Math.cos(t)) / d]);
  }
  return pts;
}

/** Energy trail running the infinity path: bright head, tapering tail, then the whole loop glows. */
export const InfinityTrail: React.FC<{ at: number; dur: number; cx?: number; cy?: number; a?: number; yScale?: number; width?: number; fadeAt?: number; tail?: number; color2?: string }> = ({
  at, dur, cx = 540, cy = 745, a = 380, yScale = 1.3, width = 15, fadeAt, tail = 0.45, color2 = C.magenta,
}) => {
  const f = useCurrentFrame();
  const pts = useMemo(() => lemniscate(cx, cy, a, yScale), [cx, cy, a, yScale]);
  const u = tween(f, at, at + dur, 0, 1, ease.quadInOut);
  const done = tween(f, at + dur - 6, at + dur + 8, 0, 1, ease.quadInOut);
  const fade = fadeAt === undefined ? 1 : 1 - tween(f, fadeAt, fadeAt + 12, 0, 1, ease.quadInOut);
  if (f < at) return null;
  const n = pts.length - 1;
  const head = Math.round(u * n);
  const segs = 36;
  const full = pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
  const id = `inf${at}`;
  return (
    <g opacity={fade} style={{ filter: `drop-shadow(0 0 10px ${C.neon})` }}>
      <defs>
        <linearGradient id={id} x1={cx - a} x2={cx + a} y1={cy} y2={cy} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={C.violet} />
          <stop offset="0.5" stopColor={C.neon} />
          <stop offset="1" stopColor={color2} />
        </linearGradient>
      </defs>
      <path d={full} fill="none" stroke={`url(#${id})`} strokeWidth={width * 0.8} strokeOpacity={done * 0.9} strokeLinecap="round" />
      {Array.from({ length: segs }, (_, k) => {
        const i1 = head - Math.round((k / segs) * tail * n);
        const i0 = head - Math.round(((k + 1) / segs) * tail * n);
        if (i1 <= 0) return null;
        const seg = pts.slice(Math.max(0, i0), i1 + 1);
        if (seg.length < 2) return null;
        const d = seg.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
        const w = width * (1 - k / segs) * (1 - done);
        return <path key={k} d={d} fill="none" stroke={`url(#${id})`} strokeWidth={Math.max(0.5, w)} strokeOpacity={(1 - k / segs) * (1 - done * 0.7)} strokeLinecap="round" />;
      })}
      {u < 1 && head < pts.length && (
        <circle cx={pts[head][0]} cy={pts[head][1]} r={width * 0.9} fill={C.white} style={{ filter: `drop-shadow(0 0 14px ${C.neon})` }} />
      )}
    </g>
  );
};

export { clamp };
