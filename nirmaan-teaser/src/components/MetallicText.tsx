/**
 * Metallic champagne-gold text with real depth: a stacked extrusion (warm bronze to shadow), a brushed-metal
 * gradient face, an animated specular sweep across the letterforms and a soft bloom halo. It is plain shaped text
 * (Chromium + HarfBuzz), so Devanagari conjuncts and the reph in निर्माण are always correct.
 */
import React from "react";
import { ease } from "../animations/easing";
import { clamp, inv } from "../animations/interp";
import { COLORS } from "../config/theme";
import { useStoryFrame } from "../config/timeline";

type Props = {
  text: string;
  font: string;
  size: number;
  weight?: number;
  /** frame the specular sweep crosses the word (scene-relative); repeats every `every` frames if set */
  sweepAt?: number;
  sweepDur?: number;
  every?: number;
  depth?: number; // extrusion in px
  tracking?: string;
  lineHeight?: number;
  glow?: number; // 0..1
  tone?: "gold" | "rose";
  style?: React.CSSProperties;
};

export const MetallicText: React.FC<Props> = ({
  text, font, size, weight = 400, sweepAt = 0, sweepDur = 70, every, depth = Math.max(3, size / 26), tracking = "0", lineHeight = 1.25, glow = 0.55, tone = "gold", style,
}) => {
  const f = useStoryFrame();
  const local = every ? ((f - sweepAt) % every + every) % every : f - sweepAt;
  const s = ease.inOut(inv(0, sweepDur, local)); // sweep position 0..1
  const sweepOn = local >= 0 && local <= sweepDur;
  const base: React.CSSProperties = {
    fontFamily: font, fontSize: size, fontWeight: weight, letterSpacing: tracking, lineHeight, whiteSpace: "nowrap", margin: 0,
  };
  const face =
    tone === "gold"
      ? `linear-gradient(178deg, #FFFAEC 0%, #FFE9BE 18%, ${COLORS.gold} 34%, #E8B06C 50%, #FFE3AE 58%, #C98F55 78%, #FFE6B8 100%)`
      : `linear-gradient(178deg, #FFFFFF 0%, #FCE9F0 20%, ${COLORS.rose} 38%, #C9A2C6 52%, #FBE2EA 60%, #B98AB8 80%, #F7DDEA 100%)`;
  const layers = Math.round(depth);
  return (
    <div style={{ position: "relative", display: "inline-block", ...style }}>
      {/* soft halo for bloom */}
      <div aria-hidden style={{ ...base, position: "absolute", inset: 0, color: tone === "gold" ? "#FFB765" : "#E6A7FF", opacity: glow * 0.55, filter: `blur(${size / 9}px)` }}>{text}</div>
      {/* extrusion: stacked copies stepping down-right, warm bronze into shadow */}
      {Array.from({ length: layers }, (_, i) => {
        const t = (i + 1) / layers;
        const c = tone === "gold" ? `rgb(${Math.round(150 - 90 * t)}, ${Math.round(92 - 64 * t)}, ${Math.round(52 - 36 * t)})` : `rgb(${Math.round(120 - 80 * t)}, ${Math.round(70 - 50 * t)}, ${Math.round(120 - 80 * t)})`;
        return (
          <div aria-hidden key={i} style={{ ...base, position: "absolute", left: (i + 1) * 0.35, top: i + 1, color: c }}>
            {text}
          </div>
        );
      })}
      {/* contact shadow */}
      <div aria-hidden style={{ ...base, position: "absolute", left: depth * 0.6, top: depth * 1.6, color: "rgba(5,2,12,0.75)", filter: `blur(${depth * 1.2}px)`, zIndex: -1 }}>{text}</div>
      {/* metal face */}
      <div style={{ ...base, position: "relative", backgroundImage: face, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", WebkitTextStroke: `${Math.max(0.6, size / 160)}px rgba(255,246,226,0.55)` }}>{text}</div>
      {/* specular sweep: a bright diagonal band that travels across the letterforms */}
      {sweepOn && (
        <div
          aria-hidden
          style={{
            ...base, position: "absolute", left: 0, top: 0, color: "transparent", mixBlendMode: "screen",
            backgroundImage: `linear-gradient(105deg, rgba(255,255,255,0) ${s * 160 - 40}%, rgba(255,255,255,0.95) ${s * 160 - 25}%, rgba(255,250,235,0) ${s * 160 - 10}%)`,
            WebkitBackgroundClip: "text", backgroundClip: "text", opacity: clamp(Math.sin(Math.PI * s) * 1.4),
          }}
        >
          {text}
        </div>
      )}
    </div>
  );
};
