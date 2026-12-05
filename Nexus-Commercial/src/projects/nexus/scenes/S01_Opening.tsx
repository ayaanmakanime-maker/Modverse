import React from "react";
import { AbsoluteFill } from "remotion";
import { Grain, NightField, Vignette } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { keys, tween } from "../../../engine/motion/interp";
import { drift } from "../../../engine/motion/noise";
import { useScene } from "../../../engine/scene/SceneContext";
import { useFormat } from "../../../engine/scene/format";
import { Words } from "../../../engine/typography/Words";
import { litText, sans, serif } from "../type";

/**
 * S01 — "Building something great is hard."
 * Darkness. Light rises from below. A hairline draws across the frame and the oversized word
 * "Building" rises from behind it (mask reveal). The camera pulls back — the giant word becomes the
 * first word of a composed line. "hard." lands in italic serif as the ember light swells.
 */
export const S01Opening: React.FC = () => {
  const { f, w, dur } = useScene();
  const S = "s01_hard";
  const fBuild = w(S, "building");
  const fSomething = w(S, "something");
  const fGreat = w(S, "great");
  const fIs = w(S, "is");
  const fHard = w(S, "hard");
  const { portrait } = useFormat();
  // keep "hard." on screen long enough to read even when the narration is fast (reel)
  const exitAt = Math.max(dur - 26, fHard + 14);

  // light comes up from below
  const light = tween(f, 0, 34, 0, 0.95, ease.cubicOut);
  const ember = 0.55 + tween(f, fHard, fHard + 26, 0, 0.9, ease.cubicOut) - tween(f, exitAt, dur, 0, 0.5);

  // hairline: draws from the left, then retracts to the right once the word has risen
  const lineIn = tween(f, 4, fBuild + 2, 0, 1, ease.cinematic);
  const lineOut = tween(f, fSomething - 4, fSomething + 14, 0, 1, ease.exit);

  // oversized → composed: one continuous camera pull-back on the whole line
  const big = portrait ? 2.1 : 2.75;
  const pull = keys(f, [
    [0, big],
    [fSomething - 6, big * 0.985],
    [fGreat + 4, 1, ease.heavyInOut],
  ]);
  const pullVel = Math.abs(keys(f + 1, [[0, big], [fSomething - 6, big * 0.985], [fGreat + 4, 1, ease.heavyInOut]]) - pull);
  // lateral truck while oversized (the word slides left under the lens)
  const truck = keys(f, [
    [0, 90],
    [fSomething - 6, 20],
    [fGreat + 4, 0, ease.heavyInOut],
  ]);
  const push = 1 + tween(f, fGreat + 4, dur, 0, 0.035, ease.linear);
  const dx = drift(f, 3, 0.02) * 4;

  // landscape: one line + stepped second line. portrait (9:16): three stacked lines in the safe area.
  const lineY = portrait ? 700 : 438;
  const X = portrait ? 86 : 150;
  const SZ = portrait ? 138 : 112;

  return (
    <AbsoluteFill style={{ background: "#050409" }}>
      <NightField intensity={light} ember={ember} bloomX={portrait ? 0.6 : 0.66} emberX={0.1} seed={2} height={portrait ? 0.75 : 1} />
      <AbsoluteFill style={{ transform: `scale(${push}) translateX(${dx}px)`, transformOrigin: "40% 50%" }}>
        {/* the composed line; scaled from the left edge of "Building" */}
        <div
          style={{
            position: "absolute",
            left: X,
            top: lineY,
            transformOrigin: "0% 100%",
            transform: `translateX(${truck}px) scale(${pull})`,
            filter: pullVel > 0.004 ? `blur(${Math.min(10, pullVel * 260).toFixed(2)}px)` : undefined,
          }}
        >
          <div style={{ position: "relative", display: "flex", alignItems: "flex-end" }}>
            {/* mask: "Building" rises from behind the hairline */}
            <div style={{ overflow: "hidden", paddingTop: 20, marginTop: -20, paddingRight: 12, marginRight: -12, paddingBottom: 30, marginBottom: -30 }}>
              <div
                style={{
                  ...sans(SZ, 300),
                  ...litText(),
                  transform: `translateY(${tween(f, fBuild - 2, fBuild + 16, 112, 0, ease.expoOut)}%)`,
                  filter: `blur(${tween(f, fBuild - 2, fBuild + 14, 6, 0, ease.cubicOut).toFixed(2)}px)`,
                }}
              >
                Building
              </div>
            </div>
            {!portrait && (
              <Words
                style={{ ...sans(112, 300), marginLeft: "0.24em" }}
                words={[
                  { t: "something", at: fSomething + 4, style: litText() },
                  { t: "great", at: fGreat + 2, style: litText() },
                ]}
                enter={{ blur: 18, y: 0.12, dur: 14 }}
                exit={{ at: exitAt, dur: 18, mode: "trackOut", stagger: 2 }}
              />
            )}
            {/* hairline horizon */}
            <div
              style={{
                position: "absolute",
                left: lineOut * 520,
                bottom: -30,
                height: 1.2,
                width: Math.max(0, lineIn * 560 - lineOut * 560),
                background: "linear-gradient(90deg, rgba(238,229,255,0.0), rgba(238,229,255,0.55) 20%, rgba(238,229,255,0.55) 80%, rgba(238,229,255,0))",
              }}
            />
          </div>
        </div>
        {portrait && (
          <div style={{ position: "absolute", left: X, top: lineY + 172 }}>
            <Words
              style={sans(104, 300)}
              words={[
                { t: "something", at: fSomething + 4, style: litText() },
                { t: "great", at: fGreat + 2, style: litText() },
              ]}
              enter={{ blur: 18, y: 0.12, dur: 12 }}
              exit={{ at: exitAt, dur: 18, mode: "trackOut", stagger: 2 }}
            />
          </div>
        )}
        {/* second line: stepped right — "is hard." (portrait: third line) */}
        <div style={{ position: "absolute", left: portrait ? X + 4 : X + 600, top: portrait ? lineY + 300 : lineY + 150, display: "flex", alignItems: "baseline", gap: 26 }}>
          <Words words={[{ t: "is", at: fIs }]} style={sans(portrait ? 104 : 112, 300)} enter={{ blur: 16, y: 0.1, dur: 12 }} exit={{ at: exitAt + 4, dur: 16, mode: "trackOut" }} />
          <Words
            words={[{ t: "hard.", at: fHard - 1, style: { ...litText("#FFFFFF", "#C7A9FF") } }]}
            style={serif(portrait ? 260 : 232)}
            enter={{ blur: 30, y: 0.06, dur: 20, scale: 1.06 }}
            exit={{ at: exitAt + 8, dur: 18, mode: "defocus", blur: 26 }}
          />
        </div>
      </AbsoluteFill>
      <Vignette strength={0.5} />
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};
