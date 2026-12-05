import React from "react";
import { AbsoluteFill } from "remotion";
import { Grain, NightField, Vignette } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { tween } from "../../../engine/motion/interp";
import { useScene } from "../../../engine/scene/SceneContext";
import { useFormat } from "../../../engine/scene/format";
import { Words } from "../../../engine/typography/Words";
import { litText, sans, serif } from "../type";
import { FragmentSpace } from "./FragmentSpace";

/**
 * S02 — "But managing everything around it shouldn't be. Your tasks. Your meetings. Your data. Your ideas."
 * A sober statement first, then the camera moves into a dark space where each tool arrives on its word.
 */
export const S02Problem: React.FC = () => {
  const { f, w, abs, seg } = useScene();
  const { portrait: P } = useFormat();
  const A = "s02_manage";
  // the reel's tighter read leaves ~6 frames before "tasks": clear the statement before the first tool lands
  const typeExit = Math.min(seg(A).end + 6, w("s02_tasks", "tasks") - 14);
  const spaceIn = tween(f, typeExit - 4, typeExit + 18, 0, 1, ease.cubicOut);
  return (
    <AbsoluteFill style={{ opacity: tween(f, 0, 12, 0, 1, ease.quadInOut) }}>
      <NightField intensity={0.62 + spaceIn * 0.18} ember={0.45} bloomX={0.74} emberX={0.18} seed={5} height={0.9} />
      {/* statement */}
      <AbsoluteFill style={{ transform: `scale(${1 + tween(f, 0, typeExit + 16, 0, 0.05, ease.linear)})` }}>
        <div style={{ position: "absolute", left: P ? 86 : 150, top: P ? 620 : 380 }}>
          <Words
            style={P ? { ...sans(100, 300), flexWrap: "wrap", width: 880, rowGap: 14 } : sans(84, 300)}
            words={[
              { t: "But", at: w(A, "but"), style: litText() },
              { t: "managing", at: w(A, "managing"), style: litText() },
              { t: "everything", at: w(A, "everything"), style: litText() },
              { t: "around", at: w(A, "around"), style: litText() },
              { t: "it", at: w(A, "it"), style: litText() },
            ]}
            enter={{ blur: 18, y: 0.12, dur: 13 }}
            exit={{ at: typeExit, dur: 16, mode: "trackOut", stagger: 1 }}
          />
          <div style={{ marginLeft: P ? 0 : 560, marginTop: P ? 34 : 6 }}>
            <Words
              style={serif(P ? 168 : 150)}
              words={[
                { t: "shouldn't", at: w(A, "shouldn't"), style: litText("#FFFFFF", "#C7A9FF") },
                { t: "be.", at: w(A, "be"), style: litText("#FFFFFF", "#C7A9FF") },
              ]}
              gap="0.2em"
              enter={{ blur: 24, y: 0.08, dur: 16 }}
              exit={{ at: typeExit + 3, dur: 16, mode: "defocus", blur: 24 }}
            />
          </div>
        </div>
      </AbsoluteFill>
      {spaceIn > 0 && (
        <AbsoluteFill style={{ opacity: spaceIn }}>
          <FragmentSpace abs={abs(f)} />
        </AbsoluteFill>
      )}
      <Vignette strength={0.55} />
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

/** S03 — "Scattered across countless tools, competing for your attention." Same space, overloaded, then collapsed. */
export const S03Overload: React.FC = () => {
  const { f, abs, dur } = useScene();
  const dim = tween(f, dur - 40, dur - 8, 0, 1, ease.quadInOut);
  return (
    <AbsoluteFill>
      <NightField intensity={0.8 * (1 - dim * 0.75)} ember={0.45 * (1 - dim)} bloomX={0.74} emberX={0.18} seed={5} height={0.9} />
      <FragmentSpace abs={abs(f)} />
      <Vignette strength={0.55 + dim * 0.3} />
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};
