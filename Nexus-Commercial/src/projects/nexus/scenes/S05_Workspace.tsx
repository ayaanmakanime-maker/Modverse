import React from "react";
import { AbsoluteFill } from "remotion";
import { Grain, LightSweep, NightField, Vignette } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { keys, lerp, tween } from "../../../engine/motion/interp";
import { drift } from "../../../engine/motion/noise";
import { useScene } from "../../../engine/scene/SceneContext";
import { pf, useFormat } from "../../../engine/scene/format";
import { APP_H, APP_W, NexusApp } from "../ui/NexusApp";

/**
 * S05 — "One intelligent workspace that brings everything together."
 * Opens tight on the sidebar logo (continuing S04's match move), then dollies back and tilts to
 * reveal the workspace — with empty slots. On "brings everything together" the scattered tools of
 * S02 dock in as Nexus modules, each from the direction it previously occupied in space.
 * Ends by pushing into today's meeting, which motivates S06.
 */
const LOGO_APP: [number, number] = [37, 85];
const K0 = 3.0;
export const S05_START = { logo: [330, 250] as [number, number], logoPx: 22 * K0, k: K0 };
/** Where the sidebar logo sits on screen when S05 opens (S04's match move lands here). */
export const s05Start = (portrait: boolean) => ({ ...S05_START, logo: (portrait ? [170, 560] : S05_START.logo) as [number, number] });

const centerFor = (screen: [number, number], appPt: [number, number], k: number): [number, number] => [
  screen[0] - k * (appPt[0] - APP_W / 2),
  screen[1] - k * (appPt[1] - APP_H / 2),
];

export const S05Workspace: React.FC = () => {
  const { f, w, dur } = useScene();
  const { portrait: P, cx: FX, cy: FY } = useFormat();
  const START = s05Start(P);
  const S = "s05_workspace";
  const fInt = w(S, "intelligent");
  const fWork = w(S, "workspace");
  const fBrings = w(S, "brings");
  const fEvery = w(S, "everything");
  const fTogether = w(S, "together");
  const pushAt = dur - 24;

  // camera (expressed as app centre on screen + scale + tilt)
  const c0 = centerFor(START.logo, LOGO_APP, K0);
  // portrait: the 1600-wide app can't fit a 1080 frame at a readable size, so the camera frames the
  // main column + AI panel, then drifts left to the modules as they dock
  const k1 = pf(P, 0.9, 1.1);
  const c1: [number, number] = P
    ? (() => {
        const a = centerFor([FX, FY], [1080, 470], k1), b = centerFor([FX, FY], [748, 520], k1);
        const d = tween(f, fBrings - 8, fEvery + 6, 0, 1, ease.cinematic);
        return [lerp(a[0], b[0], d), lerp(a[1], b[1], d)];
      })()
    : [960, 556];
  const pb = tween(f, 4, fWork + 22, 0, 1, ease.cinematic);
  const settle = tween(f, fWork + 22, pushAt, 0, 1, ease.linear);
  let k = lerp(K0, k1, pb) * (1 + settle * 0.035);
  let cx = lerp(c0[0], c1[0], pb) + drift(f, 11, 0.01) * 6;
  let cy = lerp(c0[1], c1[1], pb) + drift(f, 12, 0.01) * 5;
  const rx = lerp(0, pf(P, 9, 7), pb) - settle * 2.5;
  const ry = lerp(0, pf(P, -10, -6), pb) + settle * 4;
  // final push into the meetings card (today's design review)
  const push = tween(f, pushAt, dur, 0, 1, ease.expoIn);
  const meetPt: [number, number] = [1032, 385];
  if (push > 0) {
    const kp = lerp(k, 3.4, push);
    const cp = centerFor([FX, P ? FY : 540], meetPt, kp);
    cx = lerp(cx, cp[0], push);
    cy = lerp(cy, cp[1], push);
    k = kp;
  }

  // docking: each module arrives from where its tool lived in S02's space
  const dock = (at: number, from: [number, number], rot: number) => {
    const p = tween(f, at, at + 20, 0, 1, ease.expoOut);
    const o = tween(f, at - 2, at + 8, 0, 1, ease.quadInOut);
    return {
      opacity: o,
      transform: `translate(${from[0] * (1 - p)}px, ${from[1] * (1 - p)}px) rotate(${rot * (1 - p)}deg) scale(${1 + 0.12 * (1 - p)})`,
      filter: p < 0.98 ? `blur(${((1 - p) * 14).toFixed(2)}px)` : undefined,
    } as React.CSSProperties;
  };
  const mods = {
    progress: dock(fBrings - 2, [-900, -520], -6),
    velocity: dock(fBrings + 6, [980, -560], 5),
    tasks: dock(fEvery + 2, [-1100, 420], 4),
    meetings: dock(fEvery + 10, [1000, 520], -5),
    timeline: dock(fEvery + 16, [0, 700], 2),
  };
  const ghost = 1 - tween(f, fTogether, fTogether + 16, 0, 1, ease.quadInOut);

  // cursor: completes a task once the workspace is assembled
  const cStart = fTogether + 6;
  const click = cStart + 26;
  const cp = tween(f, cStart, click - 2, 0, 1, ease.cinematic);
  const press = tween(f, click - 2, click, 0, 1) - tween(f, click + 1, click + 5, 0, 1);
  const cursorOp = tween(f, cStart, cStart + 8, 0, 1) * (1 - tween(f, pushAt - 6, pushAt + 4, 0, 1));

  const sweep = tween(f, fWork, fWork + 40, 0, 1, ease.cubicOut);
  return (
    <AbsoluteFill style={{ opacity: tween(f, 0, 10, 0, 1, ease.quadInOut) }}>
      <NightField intensity={0.7 + pb * 0.25} ember={0.7} bloomX={0.5} emberX={0.1} seed={9} />
      <AbsoluteFill style={{ perspective: 2600, filter: push > 0.02 ? `blur(${(push * 18).toFixed(2)}px)` : undefined }}>
        <div
          style={{
            position: "absolute",
            left: cx - APP_W / 2,
            top: cy - APP_H / 2,
            width: APP_W,
            height: APP_H,
            transform: `scale(${k}) rotateX(${rx}deg) rotateY(${ry}deg)`,
            transformOrigin: "50% 50%",
          }}
        >
          <NexusApp
            f={f}
            t={{ aiType: fInt + 2, ring: fBrings + 10, bars: fBrings + 18, check: click, presence: fTogether + 20, timeline: fEvery + 24 }}
            cursor={{ p: cp, press, o: cursorOp }}
            mods={mods}
            ghost={ghost}
            overlay={
              <>
                <AbsoluteFill style={{ pointerEvents: "none" }}>
                  <LightSweep p={sweep} alpha={0.07} width={14} />
                </AbsoluteFill>
              </>
            }
          />
          {/* floor reflection */}
          <div
            style={{
              position: "absolute",
              left: 0,
              top: APP_H + 18,
              width: APP_W,
              height: 260,
              background: "linear-gradient(180deg, rgba(118,56,232,0.16), rgba(118,56,232,0) 70%)",
              borderRadius: 14,
              filter: "blur(18px)",
              opacity: pb,
            }}
          />
        </div>
      </AbsoluteFill>
      <Vignette strength={0.5} />
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};
