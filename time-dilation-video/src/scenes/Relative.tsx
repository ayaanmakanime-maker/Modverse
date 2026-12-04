// Scene 2: before Einstein one absolute clock ticked for everyone; special relativity
// turns it into spacetime where observers in relative motion measure different times.
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig, Glow, NebulaSky, Starfield, WarpGrid } from "../components/three/core";
import { Clock, COLORS, FadeText, FONT_MONO, FONT_TITLE, Kicker, life, textGlow } from "../components/overlay";
import { cues, useT, W } from "../lib/timeline";
import { makeProjector } from "../lib/projection";
import { clamp, easeInOut, lerp, mulberry32, ramp } from "../lib/math";

const C = cues("relative");
const T = {
  everywhere: C.word("same") - 0.3,
  but: C.word("But") - 0.2,
  special: C.word("special"),
  observers: C.word("observers") - 0.4,
  different: C.word("different"),
  end: C.duration,
};
const BETA = 0.8; // observer B moves at 0.8c relative to A
const RATE_B = Math.sqrt(1 - BETA * BETA); // 0.6: B's clock rate as measured in A's frame
const MORPH = { a: T.but - 0.1, b: T.but + 1.5 };

const camAt = (t: number) => {
  const ang = -0.1 + 0.025 * t;
  const d = lerp(15, 12.5, easeInOut(ramp(t, MORPH.a, T.observers + 2)));
  return { position: [Math.sin(ang) * d, 5.2, Math.cos(ang) * d] as [number, number, number], lookAt: [0, -1.0, 0] as [number, number, number], fov: 42 };
};

// B's track position along x (world units) - A sits at x = -1.5
const bX = (t: number) => -7 + (t - T.observers) * 1.55;

export const Relative: React.FC = () => {
  const t = useT();
  const cam = camAt(t);
  const project = useMemo(() => makeProjector(cam), [cam.position[0], cam.position[2]]); // eslint-disable-line react-hooks/exhaustive-deps

  // --- Newton's absolute clock -------------------------------------------------
  const newtonFade = 1 - ramp(t, MORPH.a, MORPH.a + 0.5);
  const newton = life(t, 0.1, 99, 0.6) * newtonFade;
  const clockTime = 3 * 3600 + 25 * 60 + t;
  const smallClocks = useMemo(() => {
    const r = mulberry32(5);
    const spots = [[130, 430], [950, 440], [95, 700], [985, 715], [150, 975], [930, 985], [300, 1150], [780, 1160], [540, 1215]];
    return spots.map(([x, y]) => ({ x, y, s: 92 + r() * 30, d: r() * 0.6 }));
  }, []);

  // --- particle morph: clock outline -> grid intersections ----------------------
  const particles = useMemo(() => {
    const r = mulberry32(21);
    const pts: { sx: number; sy: number; gx: number; gz: number; d: number }[] = [];
    for (let i = 0; i < 140; i++) {
      const a = (i / 140) * Math.PI * 2;
      const rr = i % 2 === 0 ? 205 : 160 + r() * 30;
      const gi = Math.floor(r() * 9), gj = Math.floor(r() * 9);
      pts.push({ sx: W / 2 + Math.sin(a) * rr, sy: 640 - Math.cos(a) * rr, gx: -6 + gi * 1.5, gz: -6 + gj * 1.5, d: r() * 0.35 });
    }
    return pts;
  }, []);
  const morphOn = t > MORPH.a - 0.1 && t < MORPH.b + 0.6;
  const gridIn = ramp(t, MORPH.a + 0.7, MORPH.b);

  // --- observers --------------------------------------------------------------
  const obsIn = ramp(t, T.observers, T.observers + 0.6);
  const tA = Math.max(0, t - T.observers); // A's proper time since start (A's frame)
  const tB = tA * RATE_B; // B's clock reading, as measured in A's frame
  const posA = project([-1.2, 0.9, 0.3]);
  const posB = project([bX(t), 0.9, 1.7]);
  const symmetry = ramp(t, T.different + 1.0, T.different + 1.6);

  const timeline = (y: number, rate: number, color: string, label: string, val: number) => {
    const x0 = 150, x1 = 940, pxPerS = 110;
    const len = Math.min(x1 - x0, tA * pxPerS);
    const ticks = [];
    for (let k = 1; k <= 12; k++) {
      const tk = k / rate; // A-frame time when this clock shows k seconds
      if (tk > tA) break;
      const x = x0 + tk * pxPerS;
      if (x > x1) break;
      const age = tA - tk;
      ticks.push(
        <div key={k} style={{ position: "absolute", left: x - 2, top: y - 16, width: 4, height: 32, borderRadius: 2, background: color, boxShadow: `0 0 ${10 + 20 * Math.exp(-age * 4)}px ${color}`, transform: `scaleY(${1 + 0.6 * Math.exp(-age * 5)})` }} />
      );
    }
    return (
      <>
        <div style={{ position: "absolute", left: x0, top: y - 2, width: x1 - x0, height: 4, background: "rgba(255,255,255,0.12)", borderRadius: 2 }} />
        <div style={{ position: "absolute", left: x0, top: y - 2, width: len, height: 4, background: color, borderRadius: 2, boxShadow: `0 0 12px ${color}` }} />
        {ticks}
        <div style={{ position: "absolute", left: x0, top: y - 58, fontFamily: FONT_TITLE, fontWeight: 600, fontSize: 24, letterSpacing: "0.16em", color }}>{label}</div>
        <div style={{ position: "absolute", left: x1 - 300, width: 300, textAlign: "right", top: y - 64, fontFamily: FONT_MONO, fontSize: 34, color: "#fff", textShadow: textGlow(color, 0.5) }}>{val.toFixed(1)} s</div>
      </>
    );
  };

  return (
    <AbsoluteFill>
      <ThreeCanvas width={1080} height={1920} gl={{ antialias: true }}>
        <CameraRig {...cam} />
        <NebulaSky seed={3} rotation={[0.2, 0.8 + t * 0.004, 0]} opacity={0.85} />
        <Starfield t={t} count={5000} seed={23} />
        {gridIn > 0 && (
          <>
            <WarpGrid extent={11} lines={23} seg={40} opacity={0.9 * gridIn} color="#4fb3ff" />
          </>
        )}
        {obsIn > 0 && (
          <>
            <Glow position={[-1.2, 0.5, 0.3]} color={COLORS.blue} scale={1.6} opacity={obsIn} />
            <Glow position={[-1.2, 0.5, 0.3]} color="#ffffff" scale={0.45} opacity={obsIn} />
            <Glow position={[bX(t), 0.5, 1.7]} color={COLORS.gold} scale={1.6} opacity={obsIn} />
            <Glow position={[bX(t), 0.5, 1.7]} color="#ffffff" scale={0.45} opacity={obsIn} />
            {Array.from({ length: 10 }, (_, i) => (
              <Glow key={i} position={[bX(t) - 0.35 * (i + 1), 0.5, 1.7]} color={COLORS.gold} scale={1.1 - i * 0.08} opacity={obsIn * 0.35 * (1 - i / 10)} />
            ))}
          </>
        )}
      </ThreeCanvas>

      {/* Newton's absolute time */}
      <Kicker text="NEWTON · ABSOLUTE TIME" y={262} opacity={newton} color={COLORS.gold} />
      {smallClocks.map((c, i) => (
        <Clock key={i} time={clockTime} x={c.x} y={c.y} size={c.s} color={COLORS.gold} opacity={newton * ramp(t, T.everywhere + c.d, T.everywhere + c.d + 0.4) * 0.8} glowAmount={0.6} />
      ))}
      <Clock time={clockTime} x={W / 2} y={640} size={420} color={COLORS.gold} opacity={newton} />
      <FadeText x={W / 2} y={915} opacity={life(t, 2.0, MORPH.a + 0.3, 0.5, 0.3)} size={38} weight={500}>
        One universal time,
        <br />
        <span style={{ color: COLORS.gold }}>ticking identically everywhere</span>
      </FadeText>

      {/* morph particles */}
      {morphOn &&
        particles.map((p, i) => {
          const q = easeInOut(clamp((t - MORPH.a - p.d) / (MORPH.b - MORPH.a - 0.35)));
          const g = project([p.gx, 0, p.gz]);
          const x = lerp(p.sx, g.x, q), y = lerp(p.sy, g.y, q) - Math.sin(q * Math.PI) * 120;
          const a = Math.min(ramp(t, MORPH.a - 0.1, MORPH.a + 0.2), 1 - ramp(t, MORPH.b, MORPH.b + 0.6));
          const c = q < 0.5 ? COLORS.gold : COLORS.cyan;
          return <div key={i} style={{ position: "absolute", left: x - 3, top: y - 3, width: 6, height: 6, borderRadius: 3, background: "#fff", boxShadow: `0 0 10px ${c}, 0 0 20px ${c}`, opacity: a }} />;
        })}

      <Kicker text="SPECIAL RELATIVITY · 1905" y={262} opacity={life(t, T.special, 99, 0.6)} color={COLORS.cyan} />
      <FadeText x={W / 2} y={318} opacity={life(t, T.special + 0.4, T.observers + 0.2, 0.5, 0.4)} size={34} color={COLORS.dim}>
        Space and time woven into one fabric
      </FadeText>

      {/* observers, their clocks and timelines */}
      {obsIn > 0 && (
        <>
          <Clock time={tA} x={posA.x} y={posA.y - 135} size={150} color={COLORS.blue} opacity={obsIn} label="A" sublabel="at rest" />
          {posB.x > -100 && posB.x < W + 100 && (
            <Clock time={tB} x={posB.x} y={posB.y - 135} size={150} color={COLORS.gold} opacity={obsIn} label="B" sublabel="v = 0.8c" />
          )}
          <div style={{ position: "absolute", inset: 0, opacity: obsIn }}>
            <FadeText x={W / 2} y={940} opacity={1} size={27} color={COLORS.dim} font={FONT_TITLE} weight={600} letterSpacing="0.18em">
              ELAPSED TIME · MEASURED IN A&apos;S FRAME
            </FadeText>
            {timeline(1050, 1, COLORS.blue, "A’S CLOCK", tA)}
            {timeline(1150, RATE_B, COLORS.gold, "B’S CLOCK", tB)}
          </div>
          <FadeText x={W / 2} y={1196} opacity={symmetry} size={28} width={940} color={COLORS.white}>
            In B&apos;s frame it&apos;s <span style={{ color: COLORS.blue }}>A&apos;s</span> clock that runs slow.
            <br />
            <span style={{ color: COLORS.dim }}>Each clock ticks normally for its owner.</span>
          </FadeText>
        </>
      )}
      {/* faint easing of the bottom area so timelines read over the grid */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 960, height: 330, background: "linear-gradient(180deg, transparent, rgba(0,3,10,0.55) 30%, rgba(0,3,10,0.55) 80%, transparent)", opacity: obsIn, zIndex: -1 }} />
    </AbsoluteFill>
  );
};
