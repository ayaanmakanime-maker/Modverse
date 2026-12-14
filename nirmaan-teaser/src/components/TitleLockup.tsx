/**
 * The hero lockup: the poster's ORIGINAL metallic निर्माण artwork (cut out, never redrawn) with ’27, NIRMAAN ’27 and
 * BUILD BEYOND BOUNDARIES. Only the light around and across the artwork is animated: a burst of golden light, a
 * radial reveal mask, a bloom halo, a specular sweep (masked to the letterforms) and a slow push.
 */
import React from "react";
import { Img, staticFile, useCurrentFrame } from "remotion";
import { ease } from "../animations/easing";
import { clamp, env, inv, lerp, tween } from "../animations/interp";
import { LAYOUT, TEXT, TITLE_ART } from "../config/brand";
import { COLORS, CX, FONTS, SAFE } from "../config/theme";
import { T } from "../config/timeline";
import { MetallicText } from "./MetallicText";

const mask = (src: string): React.CSSProperties => ({
  WebkitMaskImage: `url(${staticFile(src)})`, WebkitMaskSize: "100% 100%", maskImage: `url(${staticFile(src)})`, maskSize: "100% 100%",
});

/** Top of the title art: centred for the reveal, then it glides up into the poster layout. */
export function titleTop(f: number) {
  return lerp(LAYOUT.title.revealTop, LAYOUT.title.top, ease.inOut(inv(T.settle, T.settle + 30, f)));
}

export const TitleLockup: React.FC = () => {
  const f = useCurrentFrame();
  if (f < T.impact) return null;
  const W = LAYOUT.title.width;
  const H = (TITLE_ART.h / TITLE_ART.w) * W;
  const tickW = 104;
  const groupW = W + 8 + tickW;
  const left = (SAFE.left + SAFE.W - SAFE.right) / 2 - groupW / 2; // centred on the safe area, so ’27 stays inside the right margin
  const top = titleTop(f);

  const k = f - T.impact;
  const open = ease.outExpo(inv(0, 26, k)); // radial reveal out of the light
  const push = 1.1 - 0.1 * ease.outExpo(inv(0, 40, k)) + 0.035 * tween(f, T.impact + 40, 600, ease.linear); // settle, then slow push
  const exposure = lerp(2.0, 1, ease.out(inv(0, 22, k))); // emerges over-exposed from the flash
  const halo = lerp(1, 0.32, ease.out(inv(0, 70, k))) + 0.25 * env(f, T.echo - 4, T.echo + 6, T.echo + 10, T.echo + 30);
  const sweepP = (start: number, dur: number) => ease.inOut(inv(start, start + dur, f));
  const s1 = sweepP(T.sweep, 64);
  const s2 = sweepP(T.echo - 6, 40);
  const sweep = (p: number) =>
    p > 0 && p < 1 ? (
      <div style={{ position: "absolute", inset: 0, mixBlendMode: "screen", ...mask(TITLE_ART.mask),
        background: `linear-gradient(108deg, rgba(255,255,255,0) ${p * 170 - 45}%, rgba(255,236,200,0.55) ${p * 170 - 30}%, rgba(255,255,255,0.98) ${p * 170 - 24}%, rgba(255,236,200,0.5) ${p * 170 - 18}%, rgba(255,255,255,0) ${p * 170 - 4}%)` }} />
    ) : null;

  const radial = `radial-gradient(ellipse ${open * 140}% ${open * 190}% at 50% 55%, #000 62%, transparent 74%)`;
  const nameP = ease.out(inv(T.nameEn, T.nameEn + 34, f));
  const tagP = ease.out(inv(T.tagline, T.tagline + 34, f));
  const tickP = ease.out(inv(T.tick, T.tick + 30, f));

  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, pointerEvents: "none" }}>
      {/* soft wide light behind the title: strongest right after the impact, then a faint glow */}
      <div style={{ position: "absolute", left: CX - 620, top: top + H / 2 - 300, width: 1240, height: 600, opacity: lerp(0.9, 0.35, ease.out(inv(0, 60, k))) * (1 - 0.5 * tween(f, T.settle, T.settle + 50)), mixBlendMode: "screen",
        background: "radial-gradient(ellipse 50% 42% at 50% 50%, rgba(170,110,255,0.28) 0%, rgba(140,80,230,0.12) 45%, rgba(119,58,255,0) 72%)" }} />
      <div style={{ position: "absolute", left, top, width: groupW, height: H, transform: `scale(${push})`, transformOrigin: "50% 60%" }}>
        {/* the original artwork */}
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, WebkitMaskImage: radial, maskImage: radial }}>
          {/* bloom halo (gold, from the letterforms' own alpha) */}
          <div style={{ position: "absolute", inset: -20, opacity: halo, filter: "blur(22px)", ...mask(TITLE_ART.mask), WebkitMaskSize: `${W}px ${H}px`, WebkitMaskPosition: "20px 20px", maskSize: `${W}px ${H}px`, maskPosition: "20px 20px", maskRepeat: "no-repeat", WebkitMaskRepeat: "no-repeat", background: "#FFC27A" }} />
          {/* dimensional contact shadow */}
          <Img src={staticFile(TITLE_ART.src)} style={{ position: "absolute", left: 6, top: 12, width: W, height: H, filter: "brightness(0) blur(10px)", opacity: 0.55 }} />
          <Img src={staticFile(TITLE_ART.src)} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, filter: `brightness(${exposure}) saturate(${lerp(0.4, 1.05, clamp(k / 30))})` }} />
          <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H }}>{sweep(s1)}{sweep(s2)}</div>
        </div>
        {/* ’27 in metallic champagne gold, sitting on the title's baseline */}
        <div style={{ position: "absolute", left: W + 8, top: H * 0.52, opacity: tickP, transform: `translateX(${(1 - tickP) * 26}px)`, filter: tickP < 1 ? `blur(${(1 - tickP) * 6}px)` : undefined }}>
          <MetallicText text={TEXT.titleTick} font={FONTS.display} size={80} weight={600} sweepAt={T.sweep + 30} sweepDur={50} glow={0.5} depth={4} lineHeight={1} />
        </div>
      </div>
      {/* NIRMAAN ’27 */}
      <div style={{ position: "absolute", left: 0, width: 2 * CX, top: top + H + 30, textAlign: "center", opacity: nameP, filter: nameP < 1 ? `blur(${(1 - nameP) * 8}px)` : undefined }}>
        <span style={{ fontFamily: FONTS.display, fontWeight: 600, fontSize: 54, color: COLORS.white, letterSpacing: `${lerp(0.6, 0.3, nameP)}em`, marginRight: `-${lerp(0.6, 0.3, nameP)}em`, textShadow: "0 4px 18px rgba(8,4,16,0.8), 0 0 28px rgba(255,200,150,0.25)", whiteSpace: "nowrap" }}>{TEXT.nameEn}</span>
      </div>
      {/* BUILD BEYOND BOUNDARIES */}
      <div style={{ position: "absolute", left: 0, width: 2 * CX, top: top + H + 110, textAlign: "center", opacity: tagP, transform: `translateY(${(1 - tagP) * 12}px)` }}>
        <span style={{ fontFamily: FONTS.display, fontWeight: 600, fontSize: 28, letterSpacing: "0.26em", marginRight: "-0.26em", whiteSpace: "nowrap",
          backgroundImage: `linear-gradient(180deg, #FFF4DA 0%, ${COLORS.gold} 45%, #E2AE72 100%)`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent",
          filter: "drop-shadow(0 3px 10px rgba(8,4,16,0.85))" }}>{TEXT.tagline}</span>
      </div>
    </div>
  );
};
