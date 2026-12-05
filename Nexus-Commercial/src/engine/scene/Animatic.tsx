import React from "react";
import { AbsoluteFill, Audio, CalculateMetadataFunction, Sequence, staticFile, useCurrentFrame } from "remotion";
import type { TimelineJson } from "../audio/timeline";
import { createTimeline } from "../audio/timeline";
import { DayField, Grain, NightField, Vignette } from "../lighting/fields";
import { ease } from "../motion/easing";
import { tween } from "../motion/interp";
import { FONTS } from "../typography/fonts";
import { Words } from "../typography/Words";

/**
 * Storyboard animatic — the engine's topic-independent first cut.
 *
 * For any project that has a script, a voiceover timeline and a scenes.json (creative direction per
 * scene), this renders a timed animatic: each scene's direction card, with the narration words
 * landing on their measured frames, over the style profile's lighting world. It is the "storyboard
 * preview" of the pipeline; the bespoke, hand-directed composition replaces it scene by scene.
 */
export type SceneDirection = { id: string; title: string; intent?: string; visual?: string; camera?: string; transition?: string; world?: "night" | "day" };
export type AnimaticProps = { timeline: TimelineJson | null; scenes: SceneDirection[]; audio?: string; palette?: { primary?: string; soft?: string; text?: string } };

export const animaticMetadata: CalculateMetadataFunction<AnimaticProps> = ({ props }) => ({
  durationInFrames: props.timeline ? props.timeline.durationInFrames : 150,
  fps: props.timeline?.fps ?? 30,
});

const Card: React.FC<{ d: SceneDirection; segs: TimelineJson["segments"]; from: number; palette: Required<NonNullable<AnimaticProps["palette"]>> }> = ({ d, segs, from, palette }) => {
  const f = useCurrentFrame();
  const night = d.world !== "day";
  const ink = night ? palette.text : "#17121F";
  const inP = tween(f, 0, 12, 0, 1, ease.cubicOut);
  return (
    <AbsoluteFill style={{ opacity: inP }}>
      {night ? <NightField intensity={0.8} /> : <DayField />}
      <div style={{ position: "absolute", left: 140, top: 110, fontFamily: FONTS.mono, fontSize: 22, letterSpacing: "0.12em", color: palette.soft, textTransform: "uppercase" }}>
        {d.id} · {d.title}
      </div>
      <div style={{ position: "absolute", left: 140, right: 140, top: 160, display: "flex", flexDirection: "column", gap: 10, fontFamily: FONTS.ui, fontSize: 24, color: night ? "rgba(238,229,255,0.6)" : "#6F6880", lineHeight: 1.4 }}>
        {d.visual && <span>Visual — {d.visual}</span>}
        {d.camera && <span>Camera — {d.camera}</span>}
        {d.transition && <span>Transition — {d.transition}</span>}
      </div>
      <div style={{ position: "absolute", left: 140, right: 140, top: 560, display: "flex", flexDirection: "column", gap: 24 }}>
        {segs.map((s) => (
          <Words
            key={s.id}
            words={s.words.map((w) => ({ t: w.w, at: w.frame - from, style: { fontFamily: FONTS.sans, fontWeight: 300, fontSize: 76, letterSpacing: "-0.04em", color: ink } }))}
            style={{ flexWrap: "wrap" }}
          />
        ))}
      </div>
      <Vignette strength={night ? 0.5 : 0.15} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

export const Animatic: React.FC<AnimaticProps> = ({ timeline, scenes, audio, palette = {} }) => {
  if (!timeline) return <AbsoluteFill style={{ background: "#08070C" }} />;
  const tl = createTimeline(timeline);
  const order = scenes.map((s) => s.id).filter((id) => timeline.segments.some((s) => s.scene === id));
  const ranges = tl.scenes(order, { lead: 8, overlap: 0 });
  const pal = { primary: palette.primary ?? "#7638E8", soft: palette.soft ?? "#AC74FF", text: palette.text ?? "#EEE5FF" };
  return (
    <AbsoluteFill style={{ background: "#08070C" }}>
      {order.map((id) => {
        const r = ranges[id];
        const d = scenes.find((s) => s.id === id)!;
        return (
          <Sequence key={id} from={r.from} durationInFrames={r.duration} name={id}>
            <Card d={d} segs={timeline.segments.filter((s) => s.scene === id)} from={r.from} palette={pal} />
          </Sequence>
        );
      })}
      {audio && <Audio src={staticFile(audio)} />}
    </AbsoluteFill>
  );
};
