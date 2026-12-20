/**
 * Type layer for the reference-format cut: "Calling all Builders" over the product shot, then the glasses macro with a
 * small tracked line and one large word that changes three times. Everything else is on the laptop screen itself.
 * The extended cut reuses the film's registration end card (verified, stationary QR).
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FMT, FS, rgba, SAFE, SANS, SERIF } from "../src/config/cfg";
import { ease, env, inv } from "../src/lib/anim";
import { EndCard } from "./Overlays";

const fade = (f: number, a: number, dur: number, c = Infinity, d = Infinity): React.CSSProperties => {
  const k = env(f, a, a + dur, c, d, ease.out, ease.in);
  const r = ease.out(inv(a, a + dur, f));
  return { opacity: k, transform: `translateY(${(1 - r) * 14}px)`, filter: `blur(${(1 - r) * 5}px)` };
};

export const FormatOverlays: React.FC<{ extended: boolean }> = ({ extended }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const land = width > height;
  const cx = land ? width / 2 : (SAFE.left + width - SAFE.right) / 2;
  const P = FS.product, M = FS.macro;
  const words = FMT.callingWords;
  const wLen = (M.to - M.from) / words.length;
  return (
    <AbsoluteFill>
      {f >= P.from && f < P.to && (
        <div style={{ position: "absolute", left: cx - 600, width: 1200, top: land ? 70 : 330, textAlign: "center" }}>
          <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: land ? 50 : 58, color: "#F2EEF8", letterSpacing: "0.01em", ...fade(f, P.from + 2, 10) }}>{FMT.productLine[0]}</div>
          <div
            style={{
              fontFamily: SERIF, fontStyle: "italic", fontWeight: 600, fontSize: land ? 170 : 190, lineHeight: 0.95, marginTop: land ? -4 : 0,
              backgroundImage: `linear-gradient(180deg, #E6D6FF 0%, ${C.lavender} 45%, #9C6BE8 100%)`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent",
              filter: `drop-shadow(0 0 30px ${rgba(C.violet, 0.45)})`, ...fade(f, P.from + 5, 12),
            }}
          >
            {FMT.productLine[1]}
          </div>
        </div>
      )}
      {f >= M.from && f < M.to && (
        <div style={{ position: "absolute", left: cx - 700, width: 1400, top: land ? height - 280 : height - SAFE.bottom - 250, textAlign: "center" }}>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: land ? 26 : 30, letterSpacing: "0.34em", color: rgba(C.lavender, 0.92), ...fade(f, M.from + 2, 10) }}>{FMT.callingSmall}</div>
          <div style={{ position: "relative", height: land ? 130 : 140, marginTop: 6 }}>
            {words.map((w, i) => {
              const a = M.from + i * wLen;
              const last = i === words.length - 1;
              return (
                <div key={w} style={{ position: "absolute", inset: 0, fontFamily: SANS, fontWeight: 700, fontSize: land ? 112 : 104, letterSpacing: "0.03em", color: "#FBF8FF", textShadow: `0 0 40px ${rgba(C.violet, 0.5)}`, ...fade(f, a, 5, last ? Infinity : a + wLen - 3, last ? Infinity : a + wLen) }}>
                  {w}
                </div>
              );
            })}
          </div>
        </div>
      )}
      {extended && f >= FS.endcard.from && <EndCard f={f} land={land} cx={cx} width={width} />}
    </AbsoluteFill>
  );
};
