/**
 * Scene 3 (4.00-6.50 s): the surprise reveal. On the 4.000 s bass impact a controlled expansion of golden light
 * fills the frame, the ribbons are thrown apart (World.tsx) and the original metallic निर्माण title emerges from the
 * light (TitleLockup.tsx) with a specular sweep timed to the metallic shimmer at 4.2 s, then NIRMAAN ’27 and
 * BUILD BEYOND BOUNDARIES. This file holds the light: flash, shock ring and drifting embers.
 */
import React from "react";
import { useCurrentFrame } from "remotion";
import { ease } from "../animations/easing";
import { clamp, env, inv, rng } from "../animations/interp";
import { T } from "../config/timeline";

const EMBERS = (() => {
  const r = rng(41);
  return Array.from({ length: 34 }, () => ({ a: r() * Math.PI * 2, s: 0.4 + r() * 1.1, size: 2 + r() * 5, warm: r() < 0.6, d: r() }));
})();

export const NirmaanReveal: React.FC = () => {
  const f = useCurrentFrame();
  if (f < T.impact - 1 || f > T.settle + 60) return null;
  const k = f - T.impact;
  const flash = env(f, T.impact - 1, T.impact, T.impact + 2, T.impact + 20, ease.out, ease.out);
  const cy = 960;
  return (
    <>
      {/* shock ring: a thin band of golden light racing outwards */}
      {k >= 0 && k < 26 && (() => {
        const p = ease.out(k / 26);
        const r = 60 + p * 1250;
        return <div style={{ position: "absolute", left: 540 - r, top: cy - r * 1.05, width: 2 * r, height: 2.1 * r, borderRadius: "50%", opacity: (1 - p) * 0.9, mixBlendMode: "screen",
          background: `radial-gradient(ellipse 50% 50% at 50% 50%, rgba(255,224,163,0) 86%, rgba(255,236,200,0.85) 93%, rgba(255,160,90,0.4) 96%, rgba(119,58,255,0) 100%)`, filter: "blur(3px)" }} />;
      })()}
      {/* controlled expansion of golden light: the core is brightest on the hit, then the light spreads and thins */}
      {flash > 0.005 && (() => {
        const r = 260 + 1250 * ease.out(clamp(k / 24));
        return <div style={{ position: "absolute", left: 540 - r, top: cy - r, width: 2 * r, height: 2 * r, borderRadius: "50%", mixBlendMode: "screen",
          background: `radial-gradient(circle, rgba(255,250,236,${0.95 * flash}) 0%, rgba(255,222,165,${0.7 * flash}) 22%, rgba(255,150,90,${0.32 * flash}) 46%, rgba(150,80,255,${0.14 * flash}) 66%, rgba(119,58,255,0) 78%)` }} />;
      })()}
      {/* embers thrown outwards by the impact, drifting and fading */}
      {k >= 0 &&
        EMBERS.map((e, i) => {
          const t = clamp(k / (110 + e.d * 60));
          const dist = ease.out(t) * (260 + 520 * e.s);
          const o = (1 - t) * clamp(k / 4);
          if (o <= 0) return null;
          return (
            <div key={i} style={{ position: "absolute", left: 540 + Math.cos(e.a) * dist - e.size, top: cy + Math.sin(e.a) * dist * 1.25 - e.size + k * 0.15 * e.s, width: e.size * 2, height: e.size * 2, borderRadius: "50%",
              background: e.warm ? "radial-gradient(circle, #FFF1D6 0%, rgba(255,160,90,0.8) 40%, rgba(255,135,79,0) 70%)" : "radial-gradient(circle, #EBDDFF 0%, rgba(150,90,255,0.8) 40%, rgba(119,58,255,0) 70%)", opacity: o }} />
          );
        })}
    </>
  );
};
