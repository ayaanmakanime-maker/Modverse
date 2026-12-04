// Scene 3: the light clock. Same photon speed c in both frames; in the observer's
// frame the moving clock's photon runs a longer diagonal, so each tick takes longer.
// v = 0.6c gives an exact 3-4-5 triangle (gamma = 1.25), which drives the derivation.
import React from "react";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig, NebulaSky, Starfield, WarpGrid } from "../components/three/core";
import { COLORS, Equation, FadeText, FONT_MONO, FONT_TITLE, Kicker, life, textGlow } from "../components/overlay";
import { cues, useT, W } from "../lib/timeline";
import { clamp, easeInOut, easeOut, lerp, ramp } from "../lib/math";

const C = cues("lightclock");
const T = {
  mirrors: C.word("two") - 0.1,
  photon: C.word("photon"),
  when: C.word("When") - 0.3,
  moves: C.word("moves"),
  longer: C.word("longer,"),
  diagonal: C.word("diagonal"),
  since: C.word("Since"),
  constant: C.word("constant,"),
  tick: C.word("tick"),
  perspective: C.word("perspective."),
  end: C.duration,
};

const L = 300; // mirror separation (px)
const CPX = 400; // photon speed on screen (px/s) - the same in both frames
const BETA = 0.6;
const GAMMA = 1 / Math.sqrt(1 - BETA * BETA); // 1.25
const TOP = 420; // top mirror y
const BOT = TOP + L;
const HALF_REST = L / CPX; // 0.75 s per one-way trip at rest
const HALF_MOVE = HALF_REST * GAMMA; // 0.9375 s per one-way trip in the observer's frame
const VPX = BETA * CPX; // 240 px/s
const X0 = 440, X1 = 1010; // moving clock lane

/** vertical position of a photon bouncing between the mirrors; starts at the bottom */
const bounceY = (time: number, half: number) => {
  const ph = (time / half) % 2;
  return ph < 1 ? BOT - L * ph : TOP + L * (ph - 1);
};

const Mirror: React.FC<{ x: number; y: number; w?: number; o: number; color?: string }> = ({ x, y, w = 150, o, color = COLORS.cyan }) => (
  <g opacity={o}>
    <rect x={x - w / 2} y={y - 5} width={w} height={10} rx={5} fill={color} filter="url(#glow)" />
    <rect x={x - w / 2} y={y - 2} width={w} height={4} rx={2} fill="#fff" />
  </g>
);

export const LightClock: React.FC = () => {
  const t = useT();

  // stationary clock: centred, then slides to the left column when the moving one enters
  const slide = easeInOut(ramp(t, T.when, T.when + 0.9));
  const sx = lerp(W / 2, 215, slide);
  const mirrorsIn = easeOut(ramp(t, T.mirrors - 0.2, T.mirrors + 0.5));
  const ts = Math.max(0, t - T.photon);
  const photonOn = ramp(t, T.photon - 0.1, T.photon + 0.2);
  const sy = bounceY(ts, HALF_REST);
  const restTicks = Math.floor(ts / (2 * HALF_REST));

  // moving clock (observer's frame)
  const movingIn = ramp(t, T.when + 0.4, T.when + 1.0);
  const tm = Math.max(0, t - T.moves);
  const loopLen = (X1 - X0) / VPX;
  const loopIdx = Math.floor(tm / loopLen);
  const tl = tm - loopIdx * loopLen; // time within this pass
  const mx = X0 + VPX * tl;
  const my = bounceY(tm, HALF_MOVE);
  const edgeFade = Math.min(clamp((mx - X0 + 10) / 50), clamp((X1 - mx) / 60));
  const moveTicks = Math.floor(tm / (2 * HALF_MOVE));
  // zig-zag trail for the current pass
  const trail: [number, number][] = [];
  const passStart = loopIdx * loopLen;
  trail.push([X0, bounceY(passStart, HALF_MOVE)]);
  for (let k = Math.ceil(passStart / HALF_MOVE); k * HALF_MOVE < tm; k++) {
    const tk = k * HALF_MOVE;
    if (tk <= passStart) continue;
    trail.push([X0 + VPX * (tk - passStart), bounceY(tk + 1e-6, HALF_MOVE)]);
  }
  trail.push([mx, my]);
  const diagGlow = ramp(t, T.diagonal - 0.3, T.diagonal + 0.3);

  // derivation panel
  const deriv = ramp(t, T.since - 0.2, T.since + 0.5);
  const eq1 = life(t, T.since + 0.6, T.tick + 0.5, 0.5, 0.4);
  const eq2 = life(t, T.tick + 0.5, T.perspective + 0.4, 0.5, 0.4);
  const eq3 = ramp(t, T.perspective + 0.2, T.perspective + 0.9);
  const triFade = 1 - ramp(t, T.perspective + 0.1, T.perspective + 0.6);
  const tri = { x: 215, y: 1185, s: 0.95 }; // right angle at bottom-left
  const vLeg = 240 * tri.s, hLeg = 180 * tri.s;
  const draw = easeInOut(ramp(t, T.since, T.since + 1.0));
  const rowFade = 1 - 0.35 * ramp(t, T.perspective, T.perspective + 0.8);

  return (
    <AbsoluteFill>
      <ThreeCanvas width={1080} height={1920}>
        <CameraRig position={[0, 3 + 0.05 * t, 14 - 0.1 * t]} lookAt={[0, 0, 0]} fov={45} />
        <NebulaSky seed={4} rotation={[0.5, 1.2 + t * 0.004, 0.2]} opacity={0.55} />
        <Starfield t={t} count={4000} seed={31} opacity={0.8} />
        <WarpGrid extent={16} lines={33} seg={24} position={[0, -6, 0]} opacity={0.35} />
      </ThreeCanvas>

      <Kicker text="THE LIGHT CLOCK" y={262} opacity={life(t, 0.2, 99, 0.6)} color={COLORS.cyan} />

      <svg width={W} height={1920} viewBox={`0 0 ${W} 1920`} style={{ position: "absolute", inset: 0, opacity: rowFade }}>
        <defs>
          <filter id="glow" filterUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">
            <feGaussianBlur stdDeviation="6" result="b" />
            <feMerge>
              <feMergeNode in="b" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <filter id="bigglow" filterUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">
            <feGaussianBlur stdDeviation="10" result="b" />
            <feMerge>
              <feMergeNode in="b" />
              <feMergeNode in="b" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>

        {/* stationary clock */}
        <Mirror x={sx} y={TOP} o={mirrorsIn} />
        <Mirror x={sx} y={BOT} o={mirrorsIn} />
        <line x1={sx} y1={TOP} x2={sx} y2={BOT} stroke={COLORS.blue} strokeOpacity={0.35 * photonOn} strokeWidth={3} strokeDasharray="6 10" />
        <circle cx={sx} cy={sy} r={11} fill="#fff" opacity={photonOn} filter="url(#bigglow)" />
        <circle cx={sx} cy={sy} r={18} fill={COLORS.cyan} opacity={0.35 * photonOn} filter="url(#bigglow)" />

        {/* moving clock */}
        {movingIn > 0 && (
          <g opacity={movingIn}>
            <line x1={X0 - 20} y1={BOT + 70} x2={X1 + 20} y2={BOT + 70} stroke={COLORS.dim} strokeOpacity={0.4} strokeWidth={2} />
            <polygon points={`${X1 + 20},${BOT + 70} ${X1 + 4},${BOT + 62} ${X1 + 4},${BOT + 78}`} fill={COLORS.dim} opacity={0.6} />
            <polyline points={trail.map((p) => p.join(",")).join(" ")} fill="none" stroke={COLORS.gold} strokeWidth={3 + 3 * diagGlow} strokeOpacity={0.55 + 0.45 * diagGlow} filter="url(#glow)" strokeLinejoin="round" />
            <g opacity={edgeFade}>
              <Mirror x={mx} y={TOP} o={1} color={COLORS.gold} />
              <Mirror x={mx} y={BOT} o={1} color={COLORS.gold} />
              <circle cx={mx} cy={my} r={11} fill="#fff" filter="url(#bigglow)" />
              <circle cx={mx} cy={my} r={18} fill={COLORS.gold} opacity={0.4} filter="url(#bigglow)" />
            </g>
          </g>
        )}
      </svg>

      {/* labels for the two frames */}
      <FadeText x={sx} y={BOT + 92} width={380} opacity={mirrorsIn * rowFade} size={24} font={FONT_TITLE} weight={600} color={COLORS.blue} letterSpacing="0.14em">
        {slide > 0.5 ? "CLOCK’S OWN FRAME" : "AT REST"}
      </FadeText>
      <FadeText x={(X0 + X1) / 2} y={BOT + 92} width={600} opacity={movingIn * rowFade} size={24} font={FONT_TITLE} weight={600} color={COLORS.gold} letterSpacing="0.14em">
        OBSERVER’S FRAME · v = 0.6c
      </FadeText>
      {/* tick counters */}
      <div style={{ position: "absolute", left: sx - 120, width: 240, top: TOP - 90, textAlign: "center", fontFamily: FONT_MONO, fontSize: 30, color: "#fff", opacity: photonOn * rowFade, textShadow: textGlow(COLORS.blue, 0.4) }}>
        ticks {restTicks}
      </div>
      <div style={{ position: "absolute", left: (X0 + X1) / 2 - 150, width: 300, top: TOP - 90, textAlign: "center", fontFamily: FONT_MONO, fontSize: 30, color: "#fff", opacity: movingIn * rowFade, textShadow: textGlow(COLORS.gold, 0.4) }}>
        ticks {moveTicks}
      </div>
      <FadeText x={(X0 + X1) / 2} y={TOP + L / 2 - 40} width={420} opacity={life(t, T.longer - 0.1, T.since + 0.4, 0.4, 0.4) * rowFade} size={30} weight={650} color={COLORS.gold} glowColor={COLORS.gold}>
        longer path
      </FadeText>
      <FadeText x={W / 2} y={BOT + 140} width={980} opacity={life(t, T.since + 0.1, T.perspective + 0.2, 0.5, 0.4)} size={32} color={COLORS.white}>
        Light travels at <span style={{ color: COLORS.cyan, fontWeight: 700 }}>c</span> in both frames, so the longer path means a{" "}
        <span style={{ color: COLORS.gold, fontWeight: 700 }}>longer tick</span>
      </FadeText>

      {/* derivation: the triangle */}
      {deriv > 0 && (
        <div style={{ position: "absolute", inset: 0, opacity: deriv * triFade }}>
          <svg width={W} height={1920} style={{ position: "absolute", inset: 0 }}>
            <defs>
              <filter id="glow2" filterUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">
                <feGaussianBlur stdDeviation="4" result="b" />
                <feMerge>
                  <feMergeNode in="b" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>
            </defs>
            <line x1={tri.x} y1={tri.y} x2={tri.x} y2={tri.y - vLeg * draw} stroke={COLORS.blue} strokeWidth={5} filter="url(#glow2)" />
            <line x1={tri.x} y1={tri.y} x2={tri.x + hLeg * draw} y2={tri.y} stroke={COLORS.white} strokeWidth={5} filter="url(#glow2)" />
            <line x1={tri.x + hLeg} y1={tri.y} x2={lerp(tri.x + hLeg, tri.x, draw)} y2={tri.y - vLeg * draw} stroke={COLORS.gold} strokeWidth={5} filter="url(#glow2)" opacity={draw > 0.02 ? 1 : 0} />
            <rect x={tri.x} y={tri.y - 18} width={18} height={18} fill="none" stroke={COLORS.white} strokeOpacity={0.7} strokeWidth={2} />
          </svg>
          <Equation tex={String.raw`c\Delta\tau/2`} x={tri.x - 88} y={tri.y - vLeg / 2} fontSize={38} color={COLORS.blue} width={170} opacity={draw} />
          <Equation tex={String.raw`v\Delta t/2`} x={tri.x + hLeg / 2} y={tri.y + 40} fontSize={38} width={200} opacity={draw} />
          <Equation tex={String.raw`c\Delta t/2`} x={tri.x + hLeg / 2 + 92} y={tri.y - vLeg / 2 - 30} fontSize={38} color={COLORS.gold} width={170} opacity={draw} />
        </div>
      )}
      {/* derivation: equations */}
      <Equation
        tex={String.raw`(c\Delta t/2)^{2} = (c\Delta\tau/2)^{2} + (v\Delta t/2)^{2}`}
        x={735}
        y={1050}
        fontSize={36}
        width={620}
        opacity={eq1}
      />
      <FadeText x={735} y={1105} width={600} opacity={eq1} size={24} color={COLORS.dim}>
        Pythagoras on the photon&apos;s path
      </FadeText>
      <Equation tex={String.raw`\Delta t^{2}\left(c^{2}-v^{2}\right) = c^{2}\,\Delta\tau^{2}`} x={735} y={1050} fontSize={44} width={620} opacity={eq2} />
      <FadeText x={735} y={1105} width={600} opacity={eq2} size={24} color={COLORS.dim}>
        multiply out and collect terms
      </FadeText>
      <Equation
        tex={String.raw`\htmlClass{dt}{\Delta t} = \dfrac{\htmlClass{dtau}{\Delta \tau}}{\sqrt{1 - v^{2}/c^{2}}}`}
        x={W / 2}
        y={lerp(1060, 1010, easeOut(eq3))}
        fontSize={lerp(60, 78, easeOut(eq3))}
        opacity={eq3}
        highlight={{ dt: 0.8 * eq3, dtau: 0.8 * eq3 }}
        colors={{ dt: COLORS.cyan, dtau: COLORS.gold }}
      />
      <FadeText x={W / 2} y={1145} opacity={ramp(t, T.perspective + 0.7, T.perspective + 1.3)} size={28} color={COLORS.dim}>
        here v = 0.6c, so Δt = 1.25 Δτ
      </FadeText>
    </AbsoluteFill>
  );
};
