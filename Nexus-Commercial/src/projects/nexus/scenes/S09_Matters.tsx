import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Grain, NightField, Vignette } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { lerp, tween } from "../../../engine/motion/interp";
import { useScene } from "../../../engine/scene/SceneContext";
import { useFormat } from "../../../engine/scene/format";
import { Words } from "../../../engine/typography/Words";
import { C } from "../brand/tokens";
import { MARGIN_X, litText, sans, serif } from "../type";

/**
 * S09 — the thesis. Pure typography, the reference's most confident mode.
 *  "Because productivity isn't about doing more."  — "more." multiplies into outlined echoes, which
 *  then collapse back into one word (doing more is noise).
 *  "It's about making room"  — the line physically opens on "room".
 *  "for what actually matters." — the ember counter-light swells under the last word.
 */
const Echoes: React.FC<{ at: number; collapseAt: number; size: number; fast?: boolean }> = ({ at, collapseAt, size, fast }) => {
  const f = useCurrentFrame();
  const sp = fast ? 0.5 : 1; // the reel gives "more." ~14 frames before the next line
  const spread = tween(f, at + 2, at + 2 + 20 * sp, 0, 1, ease.expoOut) * (1 - tween(f, collapseAt, collapseAt + 12 * sp, 0, 1, ease.cinematic));
  return (
    <>
      {[1, 2, 3, 4, 5].map((k) => {
        const appear = tween(f, at + 2 + k * 2.4 * sp, at + 2 + (8 + k * 2.4) * sp, 0, 1, ease.cubicOut);
        const o = appear * (0.85 - k * 0.14) * Math.min(1, spread * 3);
        if (o <= 0.005) return null;
        return (
          <span
            key={k}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              ...serif(size),
              color: "transparent",
              WebkitTextStroke: `1.6px rgba(190,150,255,${0.95 - k * 0.12})`,
              transform: `translate(${k * 0.05 * size * spread}px, ${k * 0.78 * size * spread}px)`,
              filter: k > 2 ? `blur(${(k - 2) * 1.2}px)` : undefined,
              opacity: o,
              whiteSpace: "nowrap",
            }}
          >
            more.
          </span>
        );
      })}
    </>
  );
};

export const S09Matters: React.FC = () => {
  const { f, w, dur } = useScene();
  const { portrait: P } = useFormat();
  const A = "s09_because", B = "s09_matters";
  const because = w(A, "because"), productivity = w(A, "productivity"), isnt = w(A, "isn't"), about1 = w(A, "about"), doing = w(A, "doing"), more = w(A, "more");
  const its = w(B, "it's"), about2 = w(B, "about"), making = w(B, "making"), room = w(B, "room"), forW = w(B, "for"), what = w(B, "what"), actually = w(B, "actually"), matters = w(B, "matters");

  const T = its - more < 30;
  const line1Exit = T ? more + 10 : its - 16;
  const line1Fade = T ? tween(f, more + 10, more + 20, 0, 1, ease.quadInOut) : 0;
  const line2Exit = dur - 26;
  const split = tween(f, room + 2, room + 26, 0, 1, ease.expoOut);
  const ember = tween(f, matters - 4, matters + 30, 0, 1, ease.cubicOut);
  const push1 = tween(f, 0, line1Exit + 16, 0, 0.035, ease.linear);
  const push2 = tween(f, its - 8, dur, 0, 0.04, ease.linear);
  const inP = tween(f, 0, 10, 0, 1, ease.quadInOut);
  const out = tween(f, dur - 18, dur, 0, 1, ease.expoIn);

  const S1 = P ? 112 : 108, SE = P ? 168 : 156;
  const LH = S1 * 1.22;
  const white = { ...litText() };
  return (
    <AbsoluteFill style={{ opacity: inP }}>
      <NightField intensity={0.62 + ember * 0.25} ember={0.5 + ember * 0.9} bloomX={0.58} emberX={lerp(0.2, 0.5, ember)} height={0.85 + ember * 0.25} seed={31} />
      {/* ember swell under the final word */}
      <AbsoluteFill style={{ background: `radial-gradient(42% 30% at ${P ? "50% 62%" : "58% 74%"}, rgba(196,92,58,${0.32 * ember}) 0%, rgba(184,71,42,0) 70%)` }} />

      {/* line 1 */}
      {f < line1Exit + 20 && (
        <AbsoluteFill style={{ transform: `scale(${1 + push1})`, transformOrigin: "30% 50%", opacity: 1 - line1Fade }}>
          <div style={{ position: "absolute", left: P ? 86 : MARGIN_X + 40, top: P ? 400 : 300 }}>
            <Words
              style={P ? { flexWrap: "wrap", width: 900, rowGap: LH - S1 - 16 } : undefined}
              words={[
                { t: "Because", at: because, style: { ...sans(S1, 300), ...white } },
                { t: "productivity", at: productivity, style: { ...sans(S1, 300), ...white } },
              ]}
              exit={{ at: line1Exit, mode: "trackOut", dur: 16, stagger: 1 }}
            />
          </div>
          {P && (
            <div style={{ position: "absolute", left: 86, top: 400 + 2 * LH }}>
              <Words
                words={[
                  { t: "isn't", at: isnt, style: { ...sans(S1, 300), ...white } },
                  { t: "about", at: about1, style: { ...sans(S1, 300), ...white } },
                ]}
                exit={{ at: line1Exit + 1, mode: "trackOut", dur: 16, stagger: 1 }}
              />
            </div>
          )}
          <div style={{ position: "absolute", left: P ? 86 : MARGIN_X + 40, top: P ? 400 + 3 * LH - (SE - S1) * 0.7 : 300 + S1 * 1.25, display: "flex", alignItems: "baseline" }}>
            <Words
              words={[
                ...(P
                  ? []
                  : [
                      { t: "isn't", at: isnt, style: { ...sans(S1, 300), ...white } },
                      { t: "about", at: about1, style: { ...sans(S1, 300), ...white } },
                    ]),
                { t: "doing", at: doing, style: { ...sans(S1, 300), ...white } },
              ]}
              exit={{ at: line1Exit + 2, mode: "trackOut", dur: 16, stagger: 1 }}
            />
            <div style={{ position: "relative", marginLeft: "0.26em", fontSize: S1 }}>
              <Echoes at={more} collapseAt={T ? more + 10 : more + 26} size={SE} fast={T} />
              <Words words={[{ t: "more.", at: more, style: { ...serif(SE, C.soft), paddingRight: 10 } }]} exit={{ at: line1Exit + 4, mode: "trackOut", dur: 16 }} />
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* line 2 */}
      {f >= its - 6 && (
        <AbsoluteFill style={{ transform: `scale(${1 + push2})`, opacity: 1 - out, filter: out > 0.01 ? `blur(${(out * 26).toFixed(2)}px)` : undefined }}>
          {/* portrait: "It's about" / "making ⟷ room" / "for what actually" / "matters." */}
          {P && (
            <div style={{ position: "absolute", left: 0, right: 0, top: 530, display: "flex", justifyContent: "center" }}>
              <Words
                words={[
                  { t: "It's", at: its, style: { ...sans(S1, 300), ...white } },
                  { t: "about", at: about2, style: { ...sans(S1, 300), ...white } },
                ]}
                exit={{ at: line2Exit, mode: "defocus", dur: 14 }}
              />
            </div>
          )}
          <div style={{ position: "absolute", left: 0, right: 0, top: P ? 530 + LH : 360, display: "flex", justifyContent: "center", alignItems: "baseline", gap: `${lerp(0.28, P ? 1.1 : 1.5, split)}em`, fontSize: S1 }}>
            <Words
              words={[
                ...(P
                  ? []
                  : [
                      { t: "It's", at: its, style: { ...sans(S1, 300), ...white } },
                      { t: "about", at: about2, style: { ...sans(S1, 300), ...white } },
                    ]),
                { t: "making", at: making, style: { ...sans(S1, 300), ...white } },
              ]}
              exit={{ at: line2Exit, mode: "defocus", dur: 14 }}
            />
            <Words words={[{ t: "room", at: room, style: { ...sans(S1, 300), ...white } }]} exit={{ at: line2Exit, mode: "defocus", dur: 14 }} />
          </div>
          <div style={{ position: "absolute", left: 0, right: 0, top: P ? 530 + 2 * LH + 50 : 540, display: "flex", justifyContent: "center" }}>
            <Words
              words={[
                { t: "for", at: forW, style: { ...sans(S1, 300), ...white } },
                { t: "what", at: what, style: { ...sans(S1, 300), ...white } },
                { t: "actually", at: actually, style: { ...sans(S1, 300), ...white } },
                ...(P ? [] : [{ t: "matters.", at: matters, dur: 22, style: { ...serif(196), ...litText("#FFFFFF", "#E7B8A2"), paddingRight: 14 } }]),
              ]}
              exit={{ at: line2Exit + 2, mode: "defocus", dur: 16 }}
            />
          </div>
          {P && (
            <div style={{ position: "absolute", left: 0, right: 0, top: 530 + 3 * LH + 60, display: "flex", justifyContent: "center" }}>
              <Words
                words={[{ t: "matters.", at: matters, dur: 22, style: { ...serif(250), ...litText("#FFFFFF", "#E7B8A2"), paddingRight: 14 } }]}
                exit={{ at: line2Exit + 2, mode: "defocus", dur: 16 }}
              />
            </div>
          )}
        </AbsoluteFill>
      )}
      <Vignette strength={0.55} />
      <Grain opacity={0.065} />
    </AbsoluteFill>
  );
};
