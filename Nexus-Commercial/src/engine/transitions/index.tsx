import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ease } from "../motion/easing";
import { tween } from "../motion/interp";

/**
 * Transition library. Every transition here is optical or spatial — it hides the cut through a lens
 * or camera behaviour (defocus, push, whip) rather than a plain dissolve.
 */

/** Defocus in at the start and/or out at the end of a scene. Frames are scene-local. */
export const Defocus: React.FC<{
  inAt?: number;
  inDur?: number;
  outAt?: number;
  outDur?: number;
  maxBlur?: number;
  scaleIn?: number;
  scaleOut?: number;
  fadeColor?: string;
  children: React.ReactNode;
}> = ({ inAt, inDur = 16, outAt, outDur = 14, maxBlur = 36, scaleIn = 1.03, scaleOut = 1.04, children }) => {
  const f = useCurrentFrame();
  let blur = 0, op = 1, sc = 1;
  if (inAt !== undefined) {
    const p = tween(f, inAt, inAt + inDur, 0, 1, ease.cubicOut);
    blur += (1 - p) * maxBlur;
    op *= tween(f, inAt, inAt + inDur * 0.6, 0, 1, ease.quadInOut);
    sc *= scaleIn + (1 - scaleIn) * p;
  }
  if (outAt !== undefined) {
    const p = tween(f, outAt, outAt + outDur, 0, 1, ease.expoIn);
    blur += p * maxBlur;
    op *= 1 - tween(f, outAt + outDur * 0.35, outAt + outDur, 0, 1, ease.quadInOut);
    sc *= 1 + (scaleOut - 1) * p;
  }
  return (
    <AbsoluteFill style={{ filter: blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : undefined, opacity: op, transform: sc !== 1 ? `scale(${sc})` : undefined }}>
      {children}
    </AbsoluteFill>
  );
};

/** Directional whip: horizontal travel with motion blur proportional to velocity (camera truck). */
export function whip(frame: number, f0: number, f1: number, distance: number) {
  const x = tween(frame, f0, f1, 0, distance, ease.heavyInOut);
  const x2 = tween(frame + 1, f0, f1, 0, distance, ease.heavyInOut);
  const v = Math.abs(x2 - x);
  return { x, blur: Math.min(40, v * 0.22) };
}

/** Simple opacity window for overlapping sequences. */
export const FadeWindow: React.FC<{ inAt?: number; inDur?: number; outAt?: number; outDur?: number; children: React.ReactNode }> = ({
  inAt,
  inDur = 10,
  outAt,
  outDur = 10,
  children,
}) => {
  const f = useCurrentFrame();
  let op = 1;
  if (inAt !== undefined) op *= tween(f, inAt, inAt + inDur, 0, 1, ease.quadInOut);
  if (outAt !== undefined) op *= 1 - tween(f, outAt, outAt + outDur, 0, 1, ease.quadInOut);
  return <AbsoluteFill style={{ opacity: op }}>{children}</AbsoluteFill>;
};

/**
 * Directional motion blur (true per-axis blur via an SVG filter), for camera trucks and whips.
 * `sx`/`sy` are blur radii in px along each axis.
 */
export const MotionBlur: React.FC<{ id: string; sx: number; sy?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ id, sx, sy = 0, children, style }) => {
  const active = sx > 0.3 || sy > 0.3;
  return (
    <AbsoluteFill style={{ filter: active ? `url(#${id})` : undefined, ...style }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id={id} x="-10%" y="-10%" width="120%" height="120%">
          <feGaussianBlur stdDeviation={`${sx.toFixed(2)} ${sy.toFixed(2)}`} />
        </filter>
      </svg>
      {children}
    </AbsoluteFill>
  );
};
