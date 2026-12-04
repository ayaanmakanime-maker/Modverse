// Word-synchronised subtitles. Timings come from Kokoro's own phoneme durations.
// Placed inside the vertical-video safe zone: clear of the top 230 px, the bottom
// ~440 px (Reels/Shorts UI) and the right-hand action buttons.
import React from "react";
import { useCurrentFrame } from "remotion";
import { TIMELINE, FPS } from "../lib/timeline";
import { clamp, easeOutBack } from "../lib/math";
import { FONT_BODY, COLORS } from "./overlay";

export const CAPTION_CENTER_Y = 1405;
export const CAPTION_CENTER_X = 510;

type Flat = { text: string; start: number; end: number; words: { text: string; start: number; end: number }[] };
const FLAT: Flat[] = TIMELINE.scenes.flatMap((s) =>
  s.captions.map((c) => ({
    text: c.text,
    start: s.narrationStart + c.start,
    end: s.narrationStart + c.end,
    words: c.words.map((i) => ({ text: s.words[i].text, start: s.narrationStart + s.words[i].start, end: s.narrationStart + s.words[i].end })),
  }))
);

export const Captions: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  // show a caption from its first word until the next caption starts (max +0.6 s)
  const idx = FLAT.findIndex((c, i) => t >= c.start - 0.05 && t < Math.min(c.end + 0.6, FLAT[i + 1]?.start ?? Infinity));
  if (idx < 0) return null;
  const c = FLAT[idx];
  const age = t - (c.start - 0.05);
  const pop = easeOutBack(clamp(age / 0.22));
  const fadeOut = clamp((Math.min(c.end + 0.6, FLAT[idx + 1]?.start ?? Infinity) - t) / 0.12);
  return (
    <div
      style={{
        position: "absolute",
        left: CAPTION_CENTER_X - 410,
        width: 820,
        top: CAPTION_CENTER_Y,
        transform: `translateY(-50%) scale(${0.9 + 0.1 * pop})`,
        opacity: clamp(age / 0.1) * fadeOut,
        display: "flex",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          padding: "14px 30px 16px",
          borderRadius: 22,
          background: "radial-gradient(ellipse at center, rgba(2,6,16,0.72), rgba(2,6,16,0.45))",
          boxShadow: "0 0 40px rgba(0,0,0,0.6)",
          textAlign: "center",
          fontFamily: FONT_BODY,
          fontWeight: 650,
          fontSize: 56,
          lineHeight: 1.18,
          letterSpacing: "-0.005em",
          maxWidth: 820,
        }}
      >
        {c.words.map((w, i) => {
          const spoken = t >= w.start;
          const active = t >= w.start && t < w.end + 0.05;
          return (
            <span
              key={i}
              style={{
                color: active ? COLORS.gold : spoken ? "#ffffff" : "rgba(235,244,255,0.5)",
                textShadow: active ? `0 0 18px ${COLORS.gold}99` : "0 2px 10px rgba(0,0,0,0.9)",
              }}
            >
              {w.text}
              {i < c.words.length - 1 ? " " : ""}
            </span>
          );
        })}
      </div>
    </div>
  );
};
