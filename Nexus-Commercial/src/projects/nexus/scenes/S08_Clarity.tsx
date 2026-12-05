import React from "react";
import { AbsoluteFill } from "remotion";
import { Grain, NightField, Vignette } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { lerp, tween } from "../../../engine/motion/interp";
import { drift } from "../../../engine/motion/noise";
import { useScene } from "../../../engine/scene/SceneContext";
import { useFormat } from "../../../engine/scene/format";
import { Words } from "../../../engine/typography/Words";
import { FONTS } from "../../../engine/typography/fonts";
import { NexusSymbol } from "../brand/NexusSymbol";
import { C } from "../brand/tokens";
import { MARGIN_X, sans, serif } from "../type";
import { Toast, ToolIcon } from "../ui/ForeignTools";

/**
 * S08 — "Less switching. Less noise. More clarity."
 * Three beats, three compositions, one idea: subtraction.
 *  1. An app switcher hunting between nine tools collapses into one Nexus tile.
 *  2. A stack of notifications dissolves one by one, leaving a single calm summary.
 *  3. The night lifts into a lavender dawn for "clarity" — the only bright frame in the film.
 */
const SEQ = [3, 0, 5, 1, 7, 2, 8, 4, 6, 1, 5, 0];
const STEPS = [0, 3, 6, 8, 10, 12, 14, 15, 16, 17, 18, 19];

const TOASTS = [
  { app: 4, title: "#launch · Ava", body: "@you which doc has the final beta list?" },
  { app: 1, title: "Calendr", body: "Beta go / no-go starts in 10 minutes" },
  { app: 5, title: "Mail · Noah", body: "Re: Re: Fwd: checkout load test results" },
  { app: 0, title: "Taskline", body: "3 issues are overdue" },
  { app: 2, title: "Metricly", body: "Weekly digest is ready" },
  { app: 8, title: "Video", body: "Recording available: Design review" },
];

export const S08Clarity: React.FC = () => {
  const { f, w, dur } = useScene();
  const less1 = w("s08_switching", "less");
  const sw = w("s08_switching", "switching");
  const less2 = w("s08_noise", "less");
  const noise = w("s08_noise", "noise");
  const more = w("s08_clarity", "more");
  const clarity = w("s08_clarity", "clarity");
  const { portrait: P, W, cx: FX } = useFormat();
  // the reel's read gives each beat ~2/3 of the landscape time: compress the choreography to match
  const T = less2 - sw < 36;

  /* ---------- beat 1: switching ---------- */
  const aIn = tween(f, 0, 10, 0, 1, ease.expoOut);
  const aOut = T ? tween(f, less2 - 14, less2 - 6, 0, 1, ease.expoIn) : tween(f, less2 - 12, less2 - 2, 0, 1, ease.expoIn);
  const step = STEPS.reduce((acc, s, i) => (f >= s ? i : acc), 0);
  const sel = SEQ[step];
  const merge = T ? tween(f, sw, sw + 12, 0, 1, ease.cinematic) : tween(f, sw + 2, sw + 20, 0, 1, ease.cinematic);
  const ICON = P ? 74 : 96, GAP = P ? 14 : 22, N = 9;
  const HUD_Y = P ? 600 : 300; // hud top
  const hudW = lerp(N * ICON + (N - 1) * GAP + 56, ICON + 56 + 40, merge);
  const nexusTile = T ? tween(f, sw + 6, sw + 16, 0, 1, ease.expoOut) : tween(f, sw + 12, sw + 26, 0, 1, ease.expoOut);

  /* ---------- beat 2: noise ---------- */
  const bIn = T ? tween(f, less2 - 8, less2 + 2, 0, 1, ease.expoOut) : tween(f, less2 - 14, less2 - 2, 0, 1, ease.expoOut);
  const bOut = T ? tween(f, more - 3, more + 6, 0, 1, ease.expoIn) : tween(f, more - 10, more, 0, 1, ease.expoIn);
  const calmAt = T ? noise + 2 : noise + 10;
  const calm = tween(f, calmAt, calmAt + 12, 0, 1, ease.expoOut);

  /* ---------- beat 3: clarity ---------- */
  const lift = tween(f, more - 6, clarity + 8, 0, 0.94, ease.cinematic) * (1 - tween(f, dur - 10, dur, 0, 1, ease.quadInOut));
  const cOut = tween(f, dur - 11, dur - 1, 0, 1, ease.exit);

  const ink = "#1A1028";
  return (
    <AbsoluteFill>
      <NightField intensity={0.7 + lift * 0.4} ember={0.55 * (1 - lift)} bloomX={0.5} emberX={0.12} seed={23} lift={lift} />
      {/* dawn bloom */}
      <AbsoluteFill style={{ background: `radial-gradient(70% 60% at 50% 55%, rgba(255,255,255,${0.75 * lift}) 0%, rgba(238,229,255,${0.4 * lift}) 45%, rgba(238,229,255,0) 80%)` }} />

      {/* beat 1 */}
      {aOut < 1 && (
        <AbsoluteFill style={{ opacity: aIn * (1 - aOut), filter: aOut > 0.01 ? `blur(${(aOut * 24).toFixed(2)}px)` : aIn < 1 ? `blur(${((1 - aIn) * 16).toFixed(2)}px)` : undefined }}>
          <div
            style={{
              position: "absolute",
              left: FX - hudW / 2,
              top: HUD_Y,
              width: hudW,
              height: ICON + 56,
              borderRadius: 34,
              background: "rgba(28,24,38,0.72)",
              border: "1px solid rgba(255,255,255,0.09)",
              boxShadow: "0 40px 100px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.07)",
              backdropFilter: "blur(20px)",
              transform: `scale(${lerp(0.96, 1, aIn)})`,
            }}
          />
          {Array.from({ length: N }, (_, i) => {
            const x0 = FX - (N * ICON + (N - 1) * GAP) / 2 + i * (ICON + GAP);
            const x = lerp(x0, FX - ICON / 2, merge);
            const isSel = i === sel && merge < 0.05;
            const o = 1 - tween(f, sw + (T ? 3 : 6) + Math.abs(i - 4) * 0.8, sw + (T ? 11 : 16) + Math.abs(i - 4) * 0.8, 0, 1, ease.quadInOut);
            return (
              <React.Fragment key={i}>
                {isSel && (
                  <div style={{ position: "absolute", left: x - 12, top: HUD_Y + 16, width: ICON + 24, height: ICON + 24, borderRadius: 28, background: "rgba(255,255,255,0.14)", border: "1px solid rgba(255,255,255,0.18)" }} />
                )}
                <div style={{ position: "absolute", left: x, top: HUD_Y + 28, opacity: o, transform: `scale(${lerp(1, 0.8, merge)})` }}>
                  <ToolIcon i={i} size={ICON} />
                </div>
              </React.Fragment>
            );
          })}
          {nexusTile > 0 && (
            <div
              style={{
                position: "absolute",
                left: FX - 64,
                top: HUD_Y + 28 + ICON / 2 - 64,
                width: 128,
                height: 128,
                borderRadius: 34,
                background: "linear-gradient(160deg, #241A3A, #120C1E)",
                border: "1.5px solid rgba(172,116,255,0.45)",
                boxShadow: `0 0 ${70 * nexusTile}px rgba(118,56,232,0.6)`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                opacity: nexusTile,
                transform: `scale(${lerp(0.7, 1, nexusTile)})`,
              }}
            >
              <NexusSymbol size={84} bg="#1B1430" idSuffix="s08" />
            </div>
          )}
          <div style={{ position: "absolute", left: 0, right: 0, top: P ? 860 : 600, display: "flex", justifyContent: "center" }}>
            <Words
              words={[
                { t: "Less", at: less1, style: sans(P ? 112 : 118, 300) },
                { t: "switching.", at: sw, style: { ...serif(P ? 136 : 140), color: C.soft } },
              ]}
              gap="0.28em"
            />
          </div>
        </AbsoluteFill>
      )}

      {/* beat 2 */}
      {bIn > 0 && bOut < 1 && (
        <AbsoluteFill style={{ opacity: bIn * (1 - bOut), filter: bOut > 0.01 ? `blur(${(bOut * 24).toFixed(2)}px)` : bIn < 1 ? `blur(${((1 - bIn) * 16).toFixed(2)}px)` : undefined }}>
          <div style={{ position: "absolute", left: P ? 90 : MARGIN_X, top: P ? 300 : 470 }}>
            <Words
              words={[
                { t: "Less", at: less2, style: sans(P ? 112 : 118, 300) },
                { t: "noise.", at: noise, style: { ...serif(P ? 136 : 140), color: C.soft } },
              ]}
              gap="0.28em"
            />
          </div>
          {TOASTS.map((t, k) => {
            const arrive = T ? tween(f, less2 - 8 + k * 1.5, less2 + 2 + k * 1.5, 0, 1, ease.expoOut) : tween(f, less2 - 14 + k * 2, less2 - 2 + k * 2, 0, 1, ease.expoOut);
            const d0 = T ? noise - 6 + k * 2 : noise - 4 + k * 3.5;
            const gone = tween(f, d0, d0 + 12, 0, 1, ease.cubicOut);
            if (gone >= 1) return null;
            return (
              <div
                key={k}
                style={{
                  position: "absolute",
                  left: P ? (W - 380 * 1.5) / 2 : 1080,
                  top: P ? 560 + k * 128 : 200 + k * 116,
                  transformOrigin: "0 0",
                  transform: `translate(${(1 - arrive) * 60 + drift(f, 90 + k, 0.03) * 2}px, ${-gone * 30}px) scale(1.5)`,
                  opacity: arrive * (1 - gone),
                  filter: gone > 0.01 ? `blur(${(gone * 14).toFixed(2)}px)` : undefined,
                }}
              >
                <Toast {...t} />
              </div>
            );
          })}
          {/* what remains */}
          <div
            style={{
              position: "absolute",
              left: P ? 90 : 1080,
              top: P ? 640 : 330,
              width: 600,
              transformOrigin: "0 0",
              padding: "30px 32px",
              borderRadius: 22,
              background: "linear-gradient(180deg, rgba(32,25,48,0.92), rgba(20,16,30,0.92))",
              border: "1px solid rgba(172,116,255,0.28)",
              boxShadow: "0 40px 100px rgba(0,0,0,0.5), 0 0 60px rgba(118,56,232,0.18)",
              opacity: calm,
              transform: `translateY(${(1 - calm) * 24}px)${P ? " scale(1.5)" : ""}`,
              filter: calm < 0.98 ? `blur(${((1 - calm) * 10).toFixed(2)}px)` : undefined,
              display: "flex",
              flexDirection: "column",
              gap: 20,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
              <NexusSymbol size={34} bg="#1E1730" idSuffix="s08b" />
              <span style={{ fontFamily: FONTS.ui, fontSize: 24, fontWeight: 620, color: C.appText }}>Today</span>
              <span style={{ fontFamily: FONTS.ui, fontSize: 18, fontWeight: 480, color: C.appMuted, marginLeft: "auto" }}>3 things need you</span>
            </div>
            {[
              ["Decide on beta go / no-go", "14:00"],
              ["Approve launch email", "Sam"],
              ["Review checkout load test", "Noah"],
            ].map(([a, b], i) => {
              const p = T ? tween(f, noise + 6 + i * 3, noise + 16 + i * 3, 0, 1, ease.expoOut) : tween(f, noise + 16 + i * 4, noise + 28 + i * 4, 0, 1, ease.expoOut);
              return (
                <div key={a} style={{ display: "flex", alignItems: "center", gap: 14, opacity: p, transform: `translateX(${(1 - p) * -16}px)` }}>
                  <div style={{ width: 24, height: 24, borderRadius: 7, border: "1.5px solid rgba(172,116,255,0.55)" }} />
                  <span style={{ fontFamily: FONTS.ui, fontSize: 21, fontWeight: 520, color: C.appText }}>{a}</span>
                  <span style={{ fontFamily: FONTS.ui, fontSize: 17, fontWeight: 500, color: C.appMuted, marginLeft: "auto" }}>{b}</span>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
      )}

      {/* beat 3 */}
      {f >= more - 6 && cOut < 1 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity: 1 - cOut, filter: cOut > 0.01 ? `blur(${(cOut * 20).toFixed(2)}px)` : undefined }}>
          <div style={{ transform: `scale(${1.04 - tween(f, more, dur, 0, 0.04, ease.linear)})` }}>
            <Words
              words={[
                { t: "More", at: more, style: sans(P ? 180 : 170, 300, ink) },
                { t: "clarity.", at: clarity, style: { ...serif(P ? 240 : 206, C.primary), paddingBottom: 12 } },
              ]}
              style={P ? { flexDirection: "column", alignItems: "center", marginTop: -170 } : undefined}
              enter={{ blur: 26, dur: 18 }}
              gap="0.26em"
            />
          </div>
        </AbsoluteFill>
      )}
      <Vignette strength={0.5 * (1 - lift * 0.7)} />
      <Grain opacity={0.06} blend={lift > 0.5 ? "multiply" : "overlay"} />
    </AbsoluteFill>
  );
};
