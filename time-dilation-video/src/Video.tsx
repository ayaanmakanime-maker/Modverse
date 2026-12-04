import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, getRemotionEnvironment } from "remotion";
import { TIMELINE, FPS } from "./lib/timeline";
import { clamp } from "./lib/math";
import { Captions } from "./components/Captions";
import { Vignette } from "./components/overlay";
import { Hook } from "./scenes/Hook";
import { Relative } from "./scenes/Relative";
import { LightClock } from "./scenes/LightClock";
import { MathScene } from "./scenes/MathScene";
import { Gravity } from "./scenes/Gravity";
import { Gps } from "./scenes/Gps";
import { Ending } from "./scenes/Ending";
import "./lib/fonts";

const SCENES: Record<string, React.FC> = {
  hook: Hook,
  relative: Relative,
  lightclock: LightClock,
  math: MathScene,
  gravity: Gravity,
  gps: Gps,
  ending: Ending,
};

/** Cross-fades each scene in over the previous one; first scene fades up from black. */
const SceneFrame: React.FC<{ children: React.ReactNode; durationFrames: number; first: boolean; last: boolean }> = ({ children, durationFrames, first, last }) => {
  const f = useCurrentFrame();
  const xf = TIMELINE.crossfade * FPS;
  const fadeIn = first ? clamp(f / (0.8 * FPS)) : clamp(f / xf);
  const fadeOut = last ? clamp((durationFrames - f) / (1.2 * FPS)) : 1;
  return <AbsoluteFill style={{ opacity: Math.min(fadeIn, fadeOut) }}>{children}</AbsoluteFill>;
};

/** Brief light flare at each scene boundary (paired with a whoosh in the sound design). */
const TransitionFlares: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  let a = 0;
  for (const s of TIMELINE.scenes.slice(1)) {
    const mid = s.start + TIMELINE.crossfade * 0.5;
    a = Math.max(a, Math.exp(-Math.pow((t - mid) / 0.22, 2)));
  }
  if (a < 0.01) return null;
  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        mixBlendMode: "screen",
        background: `radial-gradient(ellipse 120% 18% at 50% 50%, rgba(140,200,255,${0.32 * a}), rgba(255,200,120,${0.1 * a}) 40%, rgba(0,0,0,0) 70%)`,
      }}
    />
  );
};

export const TimeDilation: React.FC<{ withAudio?: boolean }> = ({ withAudio = true }) => {
  const env = getRemotionEnvironment();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {TIMELINE.scenes.map((s, i) => {
        const C = SCENES[s.id];
        return (
          <Sequence key={s.id} from={s.startFrame} durationInFrames={s.durationFrames} name={s.id}>
            <SceneFrame durationFrames={s.durationFrames} first={i === 0} last={i === TIMELINE.scenes.length - 1}>
              <C />
            </SceneFrame>
          </Sequence>
        );
      })}
      <TransitionFlares />
      <Vignette />
      <Captions />
      {withAudio && !env.isRendering && <Audio src={staticFile("audio/master.wav")} />}
    </AbsoluteFill>
  );
};
