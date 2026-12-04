// Scene 5: gravitational time dilation (general relativity). Clocks held at different
// radii outside a Schwarzschild black hole tick at sqrt(1 - r_s/r) relative to a
// distant observer. Horizon radius r_s = 2GM/c^2 is 1 world unit here.
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig, Glow, NebulaSky, Starfield, WarpGrid } from "../components/three/core";
import { BlackHole } from "../components/three/blackhole";
import { Clock, COLORS, Equation, FadeText, FONT_MONO, Kicker, life, textGlow } from "../components/overlay";
import { cues, useT, W } from "../lib/timeline";
import { makeProjector } from "../lib/projection";
import { easeInOut, lerp, ramp } from "../lib/math";

const C = cues("gravity");
const T = {
  gravity: C.word("Gravity") - 0.2,
  massive: C.word("massive"),
  clocks: C.word("clocks") - 0.3,
  farther: C.word("farther") - 0.2,
  nearBH: C.word("Near", 1),
  enormous: C.word("enormous."),
  end: C.duration,
};
const EQ_AT = T.clocks + 1.6;

/** Schwarzschild rate of a static clock at radius r (units of r_s), relative to a distant observer. */
const rate = (r: number) => Math.sqrt(1 - 1 / r);
const GRID_Y = -2.6;
const funnel = (k: number) => (x: number, z: number) => {
  const r = Math.sqrt(x * x + z * z);
  return -k * 3.2 / (Math.pow(r, 0.9) + 0.35);
};

const camAt = (t: number) => {
  const a = easeInOut(ramp(t, 0, T.gravity + 1.2));
  const orbit = 0.25 - 0.02 * t;
  const d = lerp(34, 15, a);
  const h = lerp(1.5, 4.2, a);
  return { position: [Math.sin(orbit) * d, h, Math.cos(orbit) * d] as [number, number, number], lookAt: [0, -0.9, 0] as [number, number, number], fov: 48 };
};

export const Gravity: React.FC = () => {
  const t = useT();
  const cam = camAt(t);
  const project = useMemo(() => makeProjector(cam), [cam.position[0], cam.position[1], cam.position[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  const warp = easeInOut(ramp(t, T.gravity, T.gravity + 1.8));
  const height = useMemo(() => funnel(warp), [warp]);

  // clock radii (units of r_s); the near clock is lowered toward the horizon
  const rFar = 4;
  const rNear = lerp(1.25, 1.01, easeInOut(ramp(t, T.nearBH, T.enormous + 0.6)));
  const clocksOn = ramp(t, T.clocks, T.clocks + 0.6);
  const farAng = 2.55, nearAng = 0.35;
  const farP: [number, number, number] = [Math.cos(farAng) * rFar * 1.6, 0, -Math.sin(farAng) * rFar * 1.6];
  const nearP: [number, number, number] = [Math.cos(nearAng) * rNear * 1.6, 0, -Math.sin(nearAng) * rNear * 1.6];
  // place markers on the funnel surface
  const onGrid = (p: [number, number, number]): [number, number, number] => [p[0], GRID_Y + height(p[0], p[2]), p[2]];
  const farW = onGrid(farP), nearW = onGrid(nearP);
  const farS = project(farW), nearS = project(nearW);

  // displayed clock times: each accumulates its own rate (x8 so the hands sweep visibly)
  const k = 8;
  const tc = Math.max(0, t - T.clocks);
  const nearTime = (() => {
    // integrate the near clock's changing rate
    let acc = 0;
    const steps = 60;
    for (let i = 0; i < steps; i++) {
      const tt = T.clocks + (tc * (i + 0.5)) / steps;
      const r = lerp(1.25, 1.01, easeInOut(ramp(tt, T.nearBH, T.enormous + 0.6)));
      acc += rate(r) * (tc / steps);
    }
    return acc * k;
  })();

  const farClock = { x: 200, y: 760 };
  const nearClock = { x: 870, y: 1085 };
  const distClock = { x: 900, y: 745 };

  return (
    <AbsoluteFill>
      <ThreeCanvas width={1080} height={1920} gl={{ antialias: true }}>
        <CameraRig {...cam} />
        <NebulaSky seed={6} rotation={[0.4, 0.5, 0.1]} opacity={0.75} hue={0.5} />
        <Starfield t={t} count={6000} seed={51} />
        <WarpGrid extent={15} lines={45} seg={90} height={height} position={[0, GRID_Y, 0]} opacity={0.75 * ramp(t, 1.0, T.gravity + 0.4)} color="#4fb3ff" fadePower={1.3} />
        <BlackHole t={t} />
        {clocksOn > 0 && (
          <>
            <Glow position={farW} color={COLORS.cyan} scale={0.9} opacity={clocksOn} />
            <Glow position={nearW} color={COLORS.gold} scale={0.9} opacity={clocksOn} />
          </>
        )}
      </ThreeCanvas>

      <Kicker text="GENERAL RELATIVITY · 1915" y={262} opacity={life(t, T.gravity, 99, 0.6)} color={COLORS.gold} />
      <FadeText x={W / 2} y={318} width={900} opacity={life(t, T.gravity + 0.5, EQ_AT, 0.5, 0.4)} size={34} color={COLORS.dim}>
        Mass curves spacetime, and clocks feel it
      </FadeText>

      {/* Schwarzschild equation + conditions */}
      <Equation
        tex={String.raw`\htmlClass{dtau}{\Delta\tau} = \htmlClass{dt}{\Delta t}\,\sqrt{1 - \dfrac{2GM}{r\,c^{2}}}`}
        x={W / 2}
        y={400}
        fontSize={60}
        opacity={ramp(t, EQ_AT, EQ_AT + 0.6)}
        highlight={{ dtau: 0.7, dt: 0.7 }}
        colors={{ dtau: COLORS.gold, dt: COLORS.cyan }}
      />
      <FadeText x={W / 2} y={495} width={960} opacity={ramp(t, EQ_AT + 0.7, EQ_AT + 1.3)} size={27} color={COLORS.white} lineHeight={1.4}>
        A <b>stationary</b> clock at radius r · <b>non-rotating, uncharged</b> black hole
        <br />
        <span style={{ color: COLORS.gold }}>Δτ</span>: the clock&apos;s proper time · <span style={{ color: COLORS.cyan }}>Δt</span>: a distant observer&apos;s time
      </FadeText>

      {/* clocks */}
      {clocksOn > 0 && (
        <>
          <svg width={W} height={1920} style={{ position: "absolute", inset: 0, opacity: clocksOn }}>
            <line x1={farClock.x} y1={farClock.y + 80} x2={farS.x} y2={farS.y} stroke={COLORS.cyan} strokeOpacity={0.6} strokeWidth={2} strokeDasharray="4 6" />
            <line x1={nearClock.x} y1={nearClock.y - 80} x2={nearS.x} y2={nearS.y} stroke={COLORS.gold} strokeOpacity={0.6} strokeWidth={2} strokeDasharray="4 6" />
          </svg>
          <Clock time={tc * k} x={distClock.x} y={distClock.y} size={120} color="#ffffff" opacity={clocksOn * ramp(t, T.farther, T.farther + 0.5)} smoothTicks glowAmount={0.5} />
          <FadeText x={distClock.x} y={distClock.y + 68} width={260} opacity={clocksOn * ramp(t, T.farther, T.farther + 0.5)} size={22} color={COLORS.dim}>
            far away · 1.00×
          </FadeText>
          <Clock time={tc * k * rate(rFar)} x={farClock.x} y={farClock.y} size={160} color={COLORS.cyan} opacity={clocksOn} smoothTicks />
          <Clock time={nearTime} x={nearClock.x} y={nearClock.y} size={160} color={COLORS.gold} opacity={clocksOn} smoothTicks />
          <div style={{ position: "absolute", left: farClock.x - 150, width: 300, top: farClock.y + 92, textAlign: "center", opacity: clocksOn, fontFamily: FONT_MONO }}>
            <div style={{ fontSize: 24, color: COLORS.dim }}>r = {rFar.toFixed(2)} rₛ</div>
            <div style={{ fontSize: 34, color: "#fff", textShadow: textGlow(COLORS.cyan, 0.5) }}>{rate(rFar).toFixed(2)}×</div>
          </div>
          <div style={{ position: "absolute", left: nearClock.x - 150, width: 300, top: nearClock.y + 92, textAlign: "center", opacity: clocksOn, fontFamily: FONT_MONO }}>
            <div style={{ fontSize: 24, color: COLORS.dim }}>r = {rNear.toFixed(2)} rₛ</div>
            <div style={{ fontSize: 34, color: "#fff", textShadow: textGlow(COLORS.gold, 0.5) }}>{rate(rNear).toFixed(2)}×</div>
          </div>
        </>
      )}
    </AbsoluteFill>
  );
};
