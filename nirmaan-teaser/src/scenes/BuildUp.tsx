/**
 * Scene 2 (4.50-7.50 s): the build-up. The source opens into two ribbons that wrap around the blueprint while gold
 * beams lock into it floor by floor and the keystone tops it off (3D, World.tsx + Construction.tsx). SPARC PRESENTS, small and refined:
 * SPARC is the organiser, not the attraction. At 7.2 s light and sound drop to near-nothing.
 */
import React from "react";
import { ease } from "../animations/easing";
import { env, inv, lerp } from "../animations/interp";
import { TEXT } from "../config/brand";
import { COLORS, CX, FONTS } from "../config/theme";
import { T, useStoryFrame } from "../config/timeline";

export const BuildUp: React.FC = () => {
  const f = useStoryFrame();
  if (f < T.ribbonsIn || f >= T.impact) return null;
  const p = ease.out(inv(T.presents, T.presents + 40, f));
  const q = ease.in(inv(T.presentsOut, T.presentsOut + 14, f));
  const track = lerp(1.0, 0.62, p);
  const dark = env(f, T.dark - 4, T.dark + 6, T.impact - 1, T.impact, ease.inOut, ease.out);
  return (
    <>
      <div style={{ position: "absolute", left: CX - 420, top: 1290, width: 840, height: 180, opacity: p * (1 - q), background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(8,4,15,0.92) 0%, rgba(8,4,15,0.7) 45%, rgba(8,4,15,0) 100%)" }} />
      <div style={{ position: "absolute", left: 0, width: 2 * CX, top: 1362, textAlign: "center", opacity: p * (1 - q), filter: p < 1 || q > 0 ? `blur(${(1 - p) * 6 + q * 6}px)` : undefined }}>
        <span style={{ fontFamily: FONTS.label, fontWeight: 500, fontSize: 28, letterSpacing: `${track}em`, marginRight: `-${track}em`, color: COLORS.white, opacity: 0.88, whiteSpace: "nowrap",
          textShadow: "0 0 16px rgba(170,120,255,0.45)" }}>{TEXT.presents}</span>
      </div>
      {/* the breath before the reveal: near-darkness, a single ember left at the centre */}
      <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 50% 50%, rgba(16,9,31,${0.55 * dark}) 0%, rgba(8,4,15,${0.86 * dark}) 22%)` }} />
    </>
  );
};
