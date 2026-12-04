// Scene 1: the hook. Two identical clocks, a ship leaves Earth and comes back,
// split-screen twins (10 years on Earth vs 1 year aboard), then the title.
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig, Earth, Lights, NebulaSky, Spacecraft, Starfield } from "../components/three/core";
import { Clock, COLORS, FadeText, FONT_MONO, FONT_TITLE, Kicker, life, textGlow } from "../components/overlay";
import { Astronaut, Person } from "../components/figures";
import { cues, useT, W } from "../lib/timeline";
import { clamp, easeInOut, easeOut, lerp, mulberry32, ramp, smooth } from "../lib/math";

const C = cues("hook");
const T = {
  launch: C.word("travelled") - 0.2,
  ret: C.word("returned"),
  split: C.word("discovered") - 0.15,
  passed: C.wordEnd("passed?"),
  fiction: C.sentence(1),
  real: C.sentence(2),
  einstein: C.word("Einstein's"),
  rel: C.word("relativity."),
};

function shipState(t: number): { pos: [number, number, number]; thrust: number; roll: number } {
  const hover: [number, number, number] = [0.35, -0.55, 1.2];
  if (t < T.launch) return { pos: [hover[0], hover[1] + 0.05 * Math.sin(t * 2), hover[2]], thrust: 0.25, roll: -0.08 };
  if (t < T.ret) {
    const p = (t - T.launch) / (T.ret - T.launch);
    return { pos: [hover[0] + 0.6 * p * p, hover[1] + 7 * p * p * p + 0.4 * p, hover[2] - 60 * Math.pow(p, 3.2)], thrust: 0.6 + 0.8 * Math.min(1, p * 3), roll: -0.08 - 0.15 * p };
  }
  // return: tail-first descent with the engine braking toward Earth
  const q = clamp((t - T.ret) / (T.split + 0.6 - T.ret));
  const e = easeOut(q);
  return {
    pos: [lerp(-1.2, -0.45, e), lerp(7.5, -0.45, e), lerp(-60, 1.0, e)],
    thrust: 1.3 * (1 - q) + 0.25,
    roll: 0.1,
  };
}

const camAt = (t: number) => {
  const up = ramp(t, T.real - 0.2, T.einstein + 1.2);
  return {
    position: [0, 0.4 + 2.6 * easeInOut(up), 9 - 0.12 * t] as [number, number, number],
    lookAt: [0, 0.5 + 5.5 * easeInOut(up), 0] as [number, number, number],
    fov: 50,
  };
};

const TitleReveal: React.FC<{ t: number }> = ({ t }) => {
  const a = T.einstein - 0.45;
  const letters = "TIME DILATION".split("");
  const sparks = useMemo(() => {
    const r = mulberry32(99);
    return Array.from({ length: 70 }, () => ({ ang: r() * Math.PI * 2, sp: 120 + r() * 520, sz: 2 + r() * 5, gold: r() < 0.5, life: 0.8 + r() * 1.4 }));
  }, []);
  const sweep = clamp((t - a - 0.2) / 1.4);
  const flare = Math.exp(-Math.pow((t - (a + 0.55)) / 0.25, 2));
  const titleY = 700;
  return (
    <>
      {/* horizontal anamorphic flare */}
      <div
        style={{
          position: "absolute",
          left: 0,
          width: W,
          top: titleY - 70,
          height: 12,
          background: `linear-gradient(90deg, transparent, rgba(143,220,255,${0.9 * flare}), rgba(255,255,255,${flare}), rgba(255,198,92,${0.8 * flare}), transparent)`,
          filter: "blur(4px)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: W / 2 - 300,
          width: 600,
          top: titleY - 300,
          height: 600,
          background: `radial-gradient(circle, rgba(143,220,255,${0.25 * flare}), transparent 60%)`,
        }}
      />
      {sparks.map((s, i) => {
        const age = t - (a + 0.45);
        if (age < 0 || age > s.life) return null;
        const d = s.sp * easeOut(age / s.life) * 1.1;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: W / 2 + Math.cos(s.ang) * d * 1.4,
              top: titleY + Math.sin(s.ang) * d * 0.5,
              width: s.sz,
              height: s.sz,
              borderRadius: "50%",
              background: s.gold ? COLORS.gold : COLORS.cyan,
              boxShadow: `0 0 ${s.sz * 3}px ${s.gold ? COLORS.gold : COLORS.cyan}`,
              opacity: 1 - age / s.life,
            }}
          />
        );
      })}
      {["TIME", "DILATION"].map((word, line) => (
        <div key={word} style={{ position: "absolute", left: 0, width: W, top: titleY - 230 + line * 160, textAlign: "center", whiteSpace: "nowrap", textShadow: "none" }}>
          {word.split("").map((ch, j) => {
            const i = line * 5 + j;
            const p = clamp((t - a - i * 0.05) / 0.55);
            return (
              <span
                key={j}
                style={{
                  display: "inline-block",
                  fontFamily: FONT_TITLE,
                  fontWeight: 800,
                  fontSize: 150,
                  letterSpacing: "0.05em",
                  opacity: smooth(p),
                  filter: `blur(${(1 - easeOut(p)) * 14}px) drop-shadow(0 0 22px rgba(79,179,255,${0.5 * smooth(p)}))`,
                  transform: `translateY(${(1 - easeOut(p)) * 40}px) scale(${1.25 - 0.25 * easeOut(p)})`,
                  backgroundImage: `linear-gradient(100deg, #cfe9ff 0%, #ffffff ${lerp(-20, 120, sweep) - 8}%, #fff4d6 ${lerp(-20, 120, sweep)}%, #9fd3ff ${lerp(-20, 120, sweep) + 10}%, #8fc4ff 100%)`,
                  WebkitBackgroundClip: "text",
                  backgroundClip: "text",
                  color: "transparent",
                }}
              >
                {ch}
              </span>
            );
          })}
        </div>
      ))}
      <div
        style={{
          position: "absolute",
          left: W / 2 - 330,
          width: 660,
          top: titleY + 128,
          height: 2,
          background: `linear-gradient(90deg, transparent, ${COLORS.gold}, transparent)`,
          transform: `scaleX(${easeOut(clamp((t - a - 0.5) / 0.9))})`,
          boxShadow: `0 0 12px ${COLORS.gold}`,
        }}
      />
      <FadeText x={W / 2} y={titleY + 156} opacity={ramp(t, T.rel - 0.5, T.rel + 0.3)} size={44} font={FONT_TITLE} weight={300} color="#dbe9ff" letterSpacing="0.04em">
        Why time is an illusion of perspective
      </FadeText>
    </>
  );
};

export const Hook: React.FC = () => {
  const t = useT();
  const cam = camAt(t);
  const ship = shipState(t);
  const splitIn = ramp(t, T.split - 0.1, T.split + 0.6);
  const splitOut = ramp(t, T.real - 0.1, T.real + 0.5);
  const split = splitIn * (1 - splitOut);
  const dim3d = 1 - 0.55 * split;

  // years elapsed as measured on return
  const prog = easeInOut(clamp((t - T.split - 0.25) / (T.passed - T.split + 0.2)));
  const earthYears = 10 * prog;
  const shipYears = 1 * prog;

  // clocks: identical & synced, then each moves into its panel
  const base = 37 + t;
  const earthTime = base + Math.max(0, t - T.split) * 720 * prog; // runs visibly faster in the Earth panel
  const shipTime = base + Math.max(0, t - T.split) * 72 * prog;
  const mv = easeInOut(ramp(t, T.split - 0.2, T.split + 0.6));
  const bob = (ph: number) => 10 * Math.sin(t * 1.4 + ph);
  const clockA = { x: lerp(330, 270, mv), y: lerp(560 + bob(0), 520, mv), size: lerp(240, 200, mv) };
  const clockB = { x: lerp(750, 810, mv), y: lerp(560 + bob(1.7), 520, mv), size: lerp(240, 200, mv) };
  const clocksOpacity = Math.min(ramp(t, 0.2, 1.0), 1 - splitOut);

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: dim3d }}>
        <ThreeCanvas width={1080} height={1920} gl={{ antialias: true }}>
          <CameraRig {...cam} />
          <Lights sun={[6, 4, 5]} />
          <NebulaSky seed={1} rotation={[0.3, 2.1, 0]} />
          <Starfield t={t} count={6500} seed={11} />
          <Earth radius={2.4} position={[0, -3.75, 0]} spin={0.6 + t * 0.03} t={t} sun={[1, 0.55, 0.5]} />
          {t < T.split + 0.5 && <Spacecraft position={ship.pos} rotation={[0, 0.4, ship.roll]} scale={0.32} thrust={ship.thrust} t={t} />}
        </ThreeCanvas>
      </AbsoluteFill>

      {/* opening clocks */}
      <Kicker text="TWO IDENTICAL CLOCKS" y={300} opacity={life(t, 0.3, T.split - 0.1, 0.6, 0.4) * 0.9} size={28} color={COLORS.dim} />

      {/* split screen */}
      {split > 0.001 && (
        <>
          <div style={{ position: "absolute", left: 24, top: 250, width: 508, height: 880, borderRadius: 28, opacity: split, background: "linear-gradient(180deg, rgba(20,60,120,0.38), rgba(4,12,30,0.55))", border: `1.5px solid ${COLORS.blue}55`, transform: `translateX(${(1 - splitIn) * -60}px)` }} />
          <div style={{ position: "absolute", left: 548, top: 250, width: 508, height: 880, borderRadius: 28, opacity: split, background: "linear-gradient(180deg, rgba(120,80,20,0.34), rgba(30,16,4,0.55))", border: `1.5px solid ${COLORS.gold}55`, transform: `translateX(${(1 - splitIn) * 60}px)` }} />
          <Kicker text="ON EARTH" x={278} y={290} size={30} color={COLORS.blue} opacity={split} />
          <Kicker text="ON THE SHIP" x={802} y={290} size={30} color={COLORS.gold} opacity={split} />
          <Person x={278} y={820} size={190} color={COLORS.blue} grey={clamp(earthYears / 10)} opacity={split} />
          <Astronaut x={802} y={820} size={190} opacity={split} />
          {[
            { x: 278, yrs: earthYears, unit: "years", age: 30 + earthYears, c: COLORS.blue },
            { x: 802, yrs: shipYears, unit: "year", age: 30 + shipYears, c: COLORS.gold },
          ].map((p, i) => (
            <div key={i} style={{ position: "absolute", left: p.x - 240, width: 480, top: 965, textAlign: "center", opacity: split }}>
              <div style={{ fontFamily: FONT_MONO, fontSize: 74, color: "#fff", textShadow: textGlow(p.c, 0.7) }}>
                {p.yrs.toFixed(1)}
                <span style={{ fontSize: 34, marginLeft: 10, color: p.c }}>{p.unit}</span>
              </div>
              <div style={{ fontFamily: "'Inter Variable'", fontSize: 30, color: COLORS.white, opacity: 0.8, marginTop: 4 }}>
                age 30 → {Math.floor(p.age + 1e-6)}
              </div>
            </div>
          ))}
          <div style={{ position: "absolute", left: 539, top: 260, width: 2, height: 860, opacity: split, background: `linear-gradient(180deg, transparent, ${COLORS.white}, transparent)`, boxShadow: `0 0 16px ${COLORS.cyan}` }} />
          <FadeText x={W / 2} y={1160} opacity={ramp(t, T.fiction - 0.3, T.fiction + 0.3) * split} size={30} color={COLORS.dim} width={980}>
            Round trip at 99.5% of light speed (γ ≈ 10), measured on return.
            <br />
            Aboard the ship, every clock still ticks normally.
          </FadeText>
        </>
      )}
      <Clock time={earthTime} x={clockA.x} y={clockA.y} size={clockA.size} color={COLORS.blue} opacity={clocksOpacity} smoothTicks={t > T.split} label={split < 0.5 ? "EARTH" : undefined} />
      <Clock time={shipTime} x={clockB.x} y={clockB.y} size={clockB.size} color={COLORS.gold} opacity={clocksOpacity} smoothTicks={t > T.split} label={split < 0.5 ? "SHIP" : undefined} />

      {t > T.einstein - 0.6 && <TitleReveal t={t} />}
    </AbsoluteFill>
  );
};
