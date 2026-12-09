import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ease } from "../engine/motion/easing";
import { lerp, tween } from "../engine/motion/interp";
import { C, F, SCENES, mark } from "./brand";
import { Backdrop, Grain, LogoCard, Vignette } from "./kit";
import { BrainNet, ChipIcon, InfinityTrail } from "./motifs";

const S = SCENES.S4.from;
const L = (k: string) => mark(k) - S;

/** Loop centres of the official logo once the card is open (cardWidth 900, cy 860). */
export const LOOP_L = { x: 315, y: 745 };
export const LOOP_R = { x: 765, y: 745 };

export const S4Intro: React.FC = () => {
  const f = useCurrentFrame();
  const chip = L("s4_chip"), trail = L("s4_trail"), logo = L("s4_logo"), nmims = L("s4_nmims");
  const end = SCENES.S4.durationInFrames;
  // brain: big and centred, then glides into the logo's left loop as the processor appears on the right
  const m = tween(f, chip - 6, chip + 22, 0, 1, ease.heavyInOut);
  const bx = lerp(540, LOOP_L.x, m), by = lerp(820, LOOP_L.y, m), bs = lerp(640, 300, m);
  const motifsOut = 1 - tween(f, logo + 2, logo + 14, 0, 1, ease.quadInOut);
  const push = 1 + tween(f, 0, end, 0, 0.05, ease.linear);
  const nm = tween(f, nmims - 4, nmims + 12, 0, 1, ease.typeIn);
  return (
    <AbsoluteFill>
      <Backdrop glowY={0.42} intensity={0.9 + 0.3 * tween(f, logo - 4, logo + 10, 0, 1)} />
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <BrainNet cx={bx} cy={by} size={bs} at={0} opacity={motifsOut} />
          <ChipIcon cx={LOOP_R.x} cy={LOOP_R.y} size={300} at={chip + 4} opacity={motifsOut * tween(f, chip + 2, chip + 8, 0, 1)} />
          <InfinityTrail at={trail} dur={logo - trail - 4} fadeAt={logo + 4} />
        </svg>
        <LogoCard at={logo} cy={860} width={900} exitAt={end - 10} />
        <div
          style={{
            position: "absolute", top: 1218, width: "100%", textAlign: "center", fontFamily: F.display, fontWeight: 600, fontSize: 50,
            letterSpacing: "0.24em", color: C.white, opacity: nm * (1 - tween(f, end - 10, end, 0, 1)), transform: `translateY(${(1 - nm) * 20}px)`,
          }}
        >
          NMIMS <span style={{ color: C.neon }}>|</span> MPSTME
        </div>
        <div style={{ position: "absolute", top: 1196, left: 540 - 160 * nm, width: 320 * nm, height: 2, background: `linear-gradient(90deg, transparent, ${C.neon}, transparent)`, opacity: nm }} />
      </AbsoluteFill>
      <Vignette strength={0.45} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
