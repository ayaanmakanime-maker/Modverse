// Animated subtitles from the real speech timings: bold white text with a dark outline,
// numbers in bright yellow, the spoken word fully lit and upcoming words dimmed, a subtle
// scale pop on punchlines, a speaker tag for dialogue. Max two lines, kept inside the
// Reels / Shorts safe zone (clear of the bottom UI and the right-hand action buttons).
import React from "react";
import { useCurrentFrame } from "remotion";
import { FPS, TIMELINE } from "../lib/timeline";
import { SANS, DISPLAY } from "../lib/fonts";
import { clamp, easeOutBack } from "../lib/math";
import { outline, YELLOW } from "./overlay";

export const CAPTION_Y = 1400; // vertical centre of the caption block
export const CAPTION_X = 515; // shifted left of centre: right edge has the platform buttons
const NUMBER_WORDS = /^(one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|hundred|thousand|million|seventy-five|twenty-four)$/i;
const isNumber = (w: string) => /\d/.test(w) || NUMBER_WORDS.test(w.replace(/[.,!?;:]+$/, ""));

type Flat = { text: string; start: number; end: number; who: string; punch: boolean; words: { text: string; start: number; end: number }[] };
const ALL: Flat[] = TIMELINE.scenes.flatMap((s) => s.captions.map((c) => ({ ...c, start: c.start + s.start, end: c.end + s.start, words: c.words.map((w) => ({ ...w, start: w.start + s.start, end: w.end + s.start })) })));

export const Captions: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let idx = -1;
  for (let i = 0; i < ALL.length; i++) {
    const c = ALL[i], next = ALL[i + 1];
    const hold = next ? Math.min(c.end + 0.45, next.start - 0.02) : c.end + 0.6;
    if (t >= c.start - 0.08 && t <= hold) { idx = i; break; }
  }
  if (idx < 0) return null;
  const c = ALL[idx];
  const age = t - (c.start - 0.08);
  const k = clamp(age / 0.16);
  const pop = c.punch ? 1 + 0.09 * Math.sin(clamp(age / 0.45) * Math.PI) : 1;
  const cast = TIMELINE.cast[c.who];
  return (
    <div style={{ position: "absolute", left: CAPTION_X - 430, width: 860, top: CAPTION_Y, transform: `translateY(-50%) scale(${(0.92 + 0.08 * easeOutBack(k)) * pop})`, opacity: k, textAlign: "center" }}>
      {cast?.label ? (
        <div style={{ display: "inline-block", fontFamily: DISPLAY, fontSize: 30, color: "#16100a", background: cast.color, borderRadius: 999, padding: "6px 20px 2px", marginBottom: 12, border: "4px solid #16100a" }}>{cast.label}</div>
      ) : null}
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 62, lineHeight: 1.12, color: "#fff", textShadow: outline(5.5) }}>
        {c.words.map((w, i) => {
          const said = t >= w.start - 0.03;
          const num = isNumber(w.text);
          return (
            <span key={i} style={{ color: num ? YELLOW : "#fff", opacity: said ? 1 : 0.5 }}>
              {w.text}
              {i < c.words.length - 1 ? " " : ""}
            </span>
          );
        })}
      </div>
    </div>
  );
};
