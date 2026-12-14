/**
 * SCENE 6 — YOUR ROAD TO NIRMAAN (0:25–0:33, frames 1500–1979)
 * A vertical light path drawn down the frame (continuing the rewards beam). Four milestone cards lock onto it in
 * date order; the registration deadline carries an orange pulse and the grand finale lands larger, in gold, with its
 * start time. Choreography is a paused GSAP timeline seeked to the Remotion frame. Every date is visible together for
 * the last ~3.2 s of the scene (from frame ~288 to 480), so there is deliberately no exit animation on the text.
 */
import { CalendarCheck, Flag, Hourglass, Trophy } from "lucide-react";
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { useGsap } from "../animations/gsap";
import { clamp, inv } from "../animations/interp";
import { FlowBackdrop } from "../components/FlowBackdrop";
import { gradText, Label } from "../components/Kinetic";
import { Flare, Grain } from "../components/Overlays";
import { EVENT } from "../config/event";
import { FPS, SCENES, wordAt } from "../config/timeline";
import { COLORS, FONTS } from "../config/theme";

const D = SCENES.timeline.dur; // 480
const T = {
  deadline: wordAt("timeline", "january") - 6, // "Register by January 21st"
  finale: wordAt("timeline", "grand") - 6,
};

type Card = { key: "r1" | "dl" | "res" | "fin"; when: string; label: string; extra?: string; icon: typeof Flag; y: number; h: number };
const CARDS: Card[] = [
  { key: "r1", when: EVENT.dates.round1.when, label: EVENT.dates.round1.label, icon: Flag, y: 470, h: 214 },
  { key: "dl", when: EVENT.dates.deadline.when, label: EVENT.dates.deadline.label, icon: Hourglass, y: 712, h: 214 },
  { key: "res", when: EVENT.dates.results.when, label: EVENT.dates.results.label, icon: CalendarCheck, y: 954, h: 214 },
  { key: "fin", when: EVENT.dates.finale.when, label: EVENT.dates.finale.label, extra: EVENT.dates.finale.time, icon: Trophy, y: 1196, h: 340 },
];
const LINE_X = 150;
const CARD_X = 206;
const CARD_W = 714;

export const Timeline: React.FC = () => {
  const f = useCurrentFrame();
  const s = useGsap(
    { title: { p: 0 }, line: { p: 0 }, r1: { p: 0 }, dl: { p: 0 }, res: { p: 0 }, fin: { p: 0 }, glow: { dl: 0, fin: 0 } },
    (tl, t) => {
      const sec = (fr: number) => fr / FPS;
      tl.to(t.title, { p: 1, duration: 0.7, ease: "expo.out" }, 0.05);
      tl.to(t.line, { p: 1, duration: 4.4, ease: "power2.inOut" }, 0.0);
      tl.to(t.r1, { p: 1, duration: 0.75, ease: "expo.out" }, 0.3);
      tl.to(t.dl, { p: 1, duration: 0.75, ease: "expo.out" }, sec(T.deadline));
      tl.to(t.glow, { dl: 1, duration: 0.25, ease: "power2.out" }, sec(T.deadline) + 0.15);
      tl.to(t.glow, { dl: 0.45, duration: 1.2, ease: "power2.inOut" }, sec(T.deadline) + 0.5);
      tl.to(t.res, { p: 1, duration: 0.75, ease: "expo.out" }, sec(T.deadline) + 1.25);
      tl.to(t.fin, { p: 1, duration: 0.9, ease: "back.out(1.25)" }, sec(T.finale));
      tl.to(t.glow, { fin: 1, duration: 0.3, ease: "power2.out" }, sec(T.finale) + 0.2);
      tl.to(t.glow, { fin: 0.55, duration: 1.4, ease: "power2.inOut" }, sec(T.finale) + 0.6);
    },
    [],
  )(f / FPS);
  const enter = 1 - inv(0, 22, f); // continuation of the rewards beam
  const lineTop = 440, lineBot = 1540;
  return (
    <AbsoluteFill style={{ background: COLORS.ink }}>
      <FlowBackdrop dim={0.5} warm={0.55} cool={0.9} shift={[0.3, -0.2]} zoom={1.15} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(16,9,31,0.72) 0%, rgba(16,9,31,0.55) 50%, rgba(16,9,31,0.78) 100%)" }} />

      {/* title */}
      <div style={{ position: "absolute", top: 262, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", opacity: s.title.p, transform: `translateY(${(1 - s.title.p) * 30}px)` }}>
        <Label text="Key dates" at={0} size={24} track={0.5} color="rgba(255,224,163,0.85)" />
        <div style={{ fontFamily: FONTS.display, fontWeight: 600, fontSize: 50, letterSpacing: "0.05em", marginTop: 10, whiteSpace: "nowrap", ...gradText("gold") }}>YOUR ROAD TO NIRMAAN</div>
      </div>

      {/* light path */}
      <div style={{ position: "absolute", left: LINE_X - 1.5, top: lineTop, width: 3, height: (lineBot - lineTop) * s.line.p, borderRadius: 2,
        background: `linear-gradient(180deg, ${COLORS.violet}, ${COLORS.orange} 70%, ${COLORS.gold})`, boxShadow: `0 0 18px ${COLORS.violet}, 0 0 6px ${COLORS.orange}` }} />
      <div style={{ position: "absolute", left: LINE_X - 10, top: lineTop + (lineBot - lineTop) * s.line.p - 10, width: 20, height: 20, borderRadius: 10,
        background: "#FFF3E0", boxShadow: `0 0 26px 8px ${COLORS.orange}`, opacity: s.line.p > 0 && s.line.p < 1 ? 1 : 0 }} />

      {CARDS.map((c) => {
        const p = s[c.key].p;
        if (p <= 0.001) return null;
        const Icon = c.icon;
        const fin = c.key === "fin", dl = c.key === "dl";
        const g = fin ? s.glow.fin : dl ? s.glow.dl : 0;
        const accent = fin ? COLORS.gold : dl ? COLORS.orange : "#B79BFF";
        const cy = c.y + c.h / 2;
        return (
          <React.Fragment key={c.key}>
            {/* node on the path */}
            <div style={{ position: "absolute", left: LINE_X - 13, top: cy - 13, width: 26, height: 26, borderRadius: 13, transform: `scale(${p})`,
              background: COLORS.ink, border: `3px solid ${accent}`, boxShadow: `0 0 ${14 + 30 * g}px ${accent}` }} />
            <div style={{ position: "absolute", left: LINE_X + 13, top: cy - 1, height: 2, width: (CARD_X - LINE_X - 13) * p, background: accent, opacity: 0.8 }} />
            <div style={{ position: "absolute", left: CARD_X, top: c.y, width: CARD_W, height: c.h, boxSizing: "border-box", borderRadius: 28, padding: fin ? "38px 36px" : "36px 36px",
              opacity: clamp(p * 1.4), transform: `translateX(${(1 - p) * 90}px)`, transformOrigin: "left center",
              background: fin ? "linear-gradient(150deg, rgba(255,224,163,0.2), rgba(119,58,255,0.22) 60%, rgba(50,18,115,0.4))" : "linear-gradient(150deg, rgba(119,58,255,0.2), rgba(50,18,115,0.42))",
              border: `${fin ? 2.5 : 1.5}px solid ${fin ? `rgba(255,224,163,${0.55 + 0.45 * g})` : dl ? `rgba(255,135,79,${0.5 + 0.5 * g})` : "rgba(190,165,255,0.4)"}`,
              boxShadow: `0 0 ${10 + 60 * g}px rgba(${fin ? "255,200,130" : "255,135,79"},${0.12 + 0.45 * g}), inset 0 1px 0 rgba(255,255,255,0.14)` }}>
              <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
                <Icon size={fin ? 50 : 42} color={accent} strokeWidth={1.8} />
                <div style={{ fontFamily: FONTS.sans, fontWeight: 800, fontSize: fin ? 58 : 48, letterSpacing: "-0.01em", whiteSpace: "nowrap", ...(fin ? gradText("gold") : { color: dl ? "#FFC09A" : COLORS.white }) }}>{c.when}</div>
              </div>
              <div style={{ fontFamily: FONTS.sans, fontWeight: 600, fontSize: fin ? 28 : 29, letterSpacing: fin ? "0.04em" : "0.07em", color: "rgba(248,245,255,0.92)", marginTop: 16, whiteSpace: "nowrap" }}>{c.label}</div>
              {c.extra && (
                <div style={{ display: "inline-block", marginTop: 26, padding: "12px 24px", borderRadius: 40, background: "rgba(255,224,163,0.14)", border: "1.5px solid rgba(255,224,163,0.6)",
                  fontFamily: FONTS.mono, fontWeight: 700, fontSize: 30, color: COLORS.gold, letterSpacing: "0.06em", opacity: clamp((p - 0.4) * 2) }}>{c.extra}</div>
              )}
            </div>
          </React.Fragment>
        );
      })}

      <Flare level={enter * 0.85} cx={540} cy={0} color="#FFE2BC" size={1700} />
      <Grain opacity={0.035} />
    </AbsoluteFill>
  );
};
