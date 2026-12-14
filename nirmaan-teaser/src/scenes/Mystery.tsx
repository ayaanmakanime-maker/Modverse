/**
 * Scene 1 (0.00-4.50 s): something is coming. Darkness; at 0.8 s a golden light ignites (3D, World.tsx) and a compass
 * and straightedge start to draw construction geometry around it, then the blueprint of a tower (Construction.tsx);
 * soft volumetric shafts; SOMETHING BIG / IS COMING. emerges out of the darkness: a band of light travels across each
 * line, carving it out of a soft mask while the blur and the tracking settle. As the camera pushes on, the words are
 * absorbed into the light.
 */
import React from "react";
import { ease } from "../animations/easing";
import { clamp, inv, lerp } from "../animations/interp";
import { TEXT } from "../config/brand";
import { COLORS, CX, FONTS } from "../config/theme";
import { T, useStoryFrame } from "../config/timeline";

const EmergeLine: React.FC<{ text: string; at: number; size: number; weight?: number; gold?: boolean }> = ({ text, at, size, weight = 600, gold }) => {
  const f = useStoryFrame();
  const p = ease.out(inv(at, at + 40, f)); // overall emergence
  const band = inv(at - 4, at + 34, f); // the light band crossing the line
  const x = lerp(-30, 130, band);
  const m = `linear-gradient(100deg, #000 ${x - 30}%, rgba(0,0,0,0.35) ${x - 8}%, transparent ${x + 6}%)`;
  const track = lerp(0.42, 0.2, ease.out(inv(at, at + 70, f)));
  const shine = clamp(1 - Math.abs(band - 0.5) * 2.2);
  return (
    <div style={{ position: "relative", whiteSpace: "nowrap", WebkitMaskImage: m, maskImage: m, opacity: clamp(p * 1.4), filter: `blur(${(1 - p) * 9}px)` }}>
      <span style={{ fontFamily: FONTS.sans, fontWeight: weight, fontSize: size, letterSpacing: `${track}em`, marginRight: `-${track}em`,
        backgroundImage: gold
          ? `linear-gradient(180deg, #FFF6E2 0%, ${COLORS.gold} 50%, #D9A468 100%)`
          : `linear-gradient(180deg, #FFFFFF 0%, ${COLORS.white} 55%, #CFC4EC 100%)`,
        WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent",
        filter: `drop-shadow(0 0 ${8 + 18 * shine}px rgba(255,205,150,${0.15 + 0.45 * shine}))` }}>{text}</span>
    </div>
  );
};

export const Mystery: React.FC = () => {
  const f = useStoryFrame();
  if (f >= T.sourceFlare + 12) return null;
  const out = ease.in(inv(T.textOut, T.sourceFlare + 8, f));
  return (
    <div style={{ position: "absolute", left: 0, top: 1060, width: 2 * CX, display: "flex", flexDirection: "column", alignItems: "center", gap: 18,
      opacity: 1 - out, transform: `scale(${1 + 0.12 * out}) translateY(${-40 * out}px)`, filter: out > 0 ? `blur(${out * 10}px)` : undefined }}>
      <EmergeLine text={TEXT.teaser[0]} at={T.line1} size={76} />
      <EmergeLine text={TEXT.teaser[1]} at={T.line2} size={76} gold />
    </div>
  );
};

/** Atmosphere over the whole opening: a violet haze around the source and slow volumetric light shafts. */
export const Atmosphere: React.FC = () => {
  const f = useStoryFrame();
  const a = (1 - 0.75 * ease.inOut(inv(130, 240, f))) * ease.inOut(inv(T.ignite, T.ignite + 14, f)); // dark until the light ignites
  if (a <= 0.01) return null;
  const t = f / 60;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", mixBlendMode: "screen", opacity: a }}>
      <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 50% ${46 + 2 * Math.sin(t)}%, rgba(150,80,255,0.34) 0%, rgba(110,46,220,0.2) 16%, rgba(70,28,150,0.1) 32%, rgba(40,16,90,0) 55%)` }} />
      {[0, 1, 2].map((i) => (
        <div key={i} style={{ position: "absolute", left: -300 + i * 380 + 30 * Math.sin(t * 0.6 + i), top: -200, width: 260, height: 2400, transform: `rotate(${18 - i * 4}deg)`,
          background: `linear-gradient(90deg, rgba(255,170,110,0) 0%, rgba(${i === 1 ? "255,180,120" : "150,100,255"},${0.06 + 0.02 * Math.sin(t * 1.3 + i * 2)}) 50%, rgba(255,170,110,0) 100%)`, filter: "blur(30px)" }} />
      ))}
    </div>
  );
};
