/**
 * SCENE 2 — NIRMAAN REVEAL (0:04–0:09, frames 240–539)
 * A violet ribbon and an orange-gold ribbon sweep in and meet in an infinity (after the SPARC emblem), then open out
 * into framing swirls as the metallic title निर्माण ’27 rises. Institution row (NMIMS | MPSTME) at the top,
 * organiser and collaborator (SPARC × SheBuilds) below, all on narration cues.
 */
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ease } from "../animations/easing";
import { clamp, inv, lerp, tween } from "../animations/interp";
import { BackdropQuad } from "../components/FlowBackdrop";
import { Particles, Ribbon, V3 } from "../components/fx3d";
import { Label, RevealLine } from "../components/Kinetic";
import { MetallicText } from "../components/MetallicText";
import { Flare, Grain, Logo } from "../components/Overlays";
import { Stage3D } from "../components/Stage3D";
import { EVENT } from "../config/event";
import { SCENES, wordAt } from "../config/timeline";
import { COLORS, FONTS } from "../config/theme";

const D = SCENES.reveal.dur; // 300
const T = {
  sparc: wordAt("reveal", "spark"),
  mpstme: wordAt("reveal", "mps", { fallback: 0.15 }),
  she: wordAt("reveal", "she"),
  title: wordAt("reveal", "nirm", { fallback: 0.7 }) - 8,
  meet: 78,
  open: 150,
  out: D - 30,
};

/** Half of a lemniscate (one lobe), preceded by a sweeping lead-in from off-frame. */
function lobe(side: 1 | -1): V3[] {
  const a = 0.98;
  const pts: V3[] = [
    [side * 3.4, side * 2.6, 0.9],
    [side * 2.1, side * 1.35, 0.5],
  ];
  // lemniscate of Bernoulli, from the outer top of the lobe round to the crossing point
  const N = 26;
  for (let i = 0; i <= N; i++) {
    const t = side === 1 ? lerp(Math.PI * 0.42, Math.PI * -0.75, i / N) : lerp(Math.PI * 1.42, Math.PI * 0.25, i / N);
    const den = 1 + Math.sin(t) ** 2;
    pts.push([(a * Math.cos(t)) / den * 1.0, ((a * Math.sin(t) * Math.cos(t)) / den) * 1.15, 0.22 * Math.sin(2 * t) * side]);
  }
  pts.push([side * -0.18, side * -0.2, 0.05 * side]);
  return pts;
}

export const EventReveal: React.FC = () => {
  const f = useCurrentFrame();
  const left = useMemo(() => lobe(-1), []);
  const right = useMemo(() => lobe(1), []);

  const draw = ease.inOut(inv(0, T.meet, f));
  const open = ease.inOut(inv(T.open, T.open + 70, f));
  const meetFlash = Math.exp(-Math.max(0, f - T.meet) / 10) * (f >= T.meet - 2 ? 1 : 0);
  const outFlare = ease.in(inv(T.out, D, f));
  const inFlare = 1 - ease.out(inv(0, 22, f));

  const cam = [
    { f: 0, pos: [0, 0.35, 6.4] as V3, at: [0, 0.35, 0] as V3, fov: 35 },
    { f: T.meet, pos: [0, 0.38, 5.9] as V3, at: [0, 0.38, 0] as V3, fov: 35 },
    { f: D, pos: [0, 0.38, 5.2] as V3, at: [0, 0.38, 0] as V3, fov: 35 },
  ];
  const s = lerp(1, 1.9, open);
  const rot = lerp(0, -0.42, open);

  const titleSweep = T.title + 26;
  return (
    <AbsoluteFill style={{ background: COLORS.ink }}>
      <Stage3D cam={cam} env={false} fx={{ bloom: 0.75, threshold: 0.72, radius: 0.55, vignette: 0.45 }}>
        <BackdropQuad warm={0.55 + 0.35 * open} cool={0.9} dim={0.85} zoom={1.1} speed={1.2} />
        <group position={[0, 0.62 + 0.14 * open, -1.6 * open]} scale={[s, s, s]} rotation={[0, 0, rot]}>
          <Ribbon pts={left} width={0.2} twist={5} colors={["#3A1890", COLORS.violet, "#B37CFF"]} head={draw} glow={0.55 + meetFlash} opacity={1 - 0.45 * open} speed={1.4} />
          <Ribbon pts={right} width={0.2} twist={-5} colors={["#FF6A2B", COLORS.orange, COLORS.gold]} head={draw} glow={0.55 + meetFlash} opacity={1 - 0.45 * open} speed={1.4} />
        </group>
        <Particles count={160} box={[5, 8, 4]} center={[0, 0.4, -1]} size={1.3} opacity={0.6} color="#FFD9B0" color2={COLORS.orange} seed={8} />
      </Stage3D>

      {/* institution row */}
      <div style={{ position: "absolute", top: 214, left: 0, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 26 }}>
        {/* official NMIMS | MPSTME lockup, shown as NMIMS does on dark covers: full colour on a white plate */}
        <Logo id="nmimsMpstme" height={127} at={T.mpstme - 6} dur={28} glint={false} style={{ filter: "drop-shadow(0 8px 22px rgba(6,2,18,0.55))" }} />
      </div>

      {/* SPARC PRESENTS */}
      <div style={{ position: "absolute", top: 470, width: 1080, display: "flex", justifyContent: "center" }}>
        <Label text="SPARC  PRESENTS" at={T.sparc} size={30} track={0.5} color={COLORS.gold} />
      </div>

      {/* title */}
      <div style={{ position: "absolute", top: 560, width: 1080, display: "flex", justifyContent: "center", alignItems: "baseline" }}>
        <RevealLine at={T.title} dur={34} blur={18}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 18 }}>
            <MetallicText text={EVENT.nameDevanagari} font={FONTS.devanagari} size={196} sweepAt={titleSweep} sweepDur={60} glow={0.6} lineHeight={1.45} />
            <MetallicText text="’27" font={FONTS.display} weight={600} size={112} sweepAt={titleSweep + 14} sweepDur={50} glow={0.5} lineHeight={1.2} />
          </div>
        </RevealLine>
      </div>
      <div style={{ position: "absolute", top: 900, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
        <RevealLine at={T.title + 22} dur={26}>
          <div style={{ fontFamily: FONTS.display, fontWeight: 600, fontSize: 66, letterSpacing: "0.12em", color: COLORS.white, textShadow: "0 4px 24px rgba(10,4,24,0.8)" }}>NIRMAAN ’27</div>
        </RevealLine>
        <Label text={EVENT.tagline} at={T.title + 36} size={36} track={0.14} weight={600} font={FONTS.display} color={COLORS.gold} style={{ textShadow: "0 2px 18px rgba(10,4,24,0.9)" }} />
      </div>

      {/* organiser x collaborator */}
      <div style={{ position: "absolute", top: 1236, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", gap: 30 }}>
        <Label text="IN COLLABORATION WITH SHEBUILDS" at={T.she} size={24} track={0.32} color="rgba(248,245,255,0.88)" />
        <div style={{ display: "flex", alignItems: "center", gap: 46 }}>
          <Logo id="sparc" height={140} at={T.sparc + 6} />
          <div style={{ fontFamily: FONTS.display, fontSize: 46, color: COLORS.gold, opacity: tween(f, T.she, T.she + 20) }}>×</div>
          <Logo id="shebuilds" height={140} at={T.she + 6} />
        </div>
      </div>

      <Flare level={Math.max(meetFlash * 0.35, outFlare, inFlare * 0.9)} cy={outFlare > inFlare ? 730 : 960} />
      <Grain opacity={0.04} />
      <AbsoluteFill style={{ background: COLORS.inkDeep, opacity: clamp(0) }} />
    </AbsoluteFill>
  );
};
