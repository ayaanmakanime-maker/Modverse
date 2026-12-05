// The film: twelve scenes on the generated timeline, cross-faded, with subtitles and the
// mastered soundtrack (attached in Studio; the final MP4 gets it from FFmpeg at encode time).
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, getRemotionEnvironment } from "remotion";
import { fontsReady } from "./lib/fonts";
import { FPS, TIMELINE } from "./lib/timeline";
import { Captions } from "./components/Captions";
import { Vignette } from "./components/overlay";
import { Hook } from "./scenes/S01Hook";
import { Factory } from "./scenes/S02Factory";
import { Lab } from "./scenes/S03Lab";
import { Lifetime } from "./scenes/S04Lifetime";
import { Suvs } from "./scenes/S05Suvs";
import { Burgers } from "./scenes/S06Burgers";
import { Liquid } from "./scenes/S07Liquid";
import { Tankers } from "./scenes/S08Tankers";
import { Pool } from "./scenes/S09Pool";
import { Science } from "./scenes/S10Science";
import { Sewer } from "./scenes/S11Sewer";
import { Finale } from "./scenes/S12Finale";

const SCENES: Record<string, React.FC> = {
  hook: Hook, factory: Factory, lab: Lab, lifetime: Lifetime, suvs: Suvs, burgers: Burgers,
  liquid: Liquid, tankers: Tankers, pool: Pool, science: Science, sewer: Sewer, finale: Finale,
};

/** Renders children only once fonts are loaded (canvas sign textures need them). */
const FontGate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [ok, setOk] = useState(false);
  useEffect(() => { fontsReady.then(() => setOk(true)); }, []);
  return ok ? <>{children}</> : null;
};

const SceneFade: React.FC<{ index: number; children: React.ReactNode }> = ({ index, children }) => {
  const f = useCurrentFrame();
  const xf = Math.round(TIMELINE.crossfade * FPS);
  const sc = TIMELINE.scenes[index];
  const isLast = index === TIMELINE.scenes.length - 1;
  let o = index === 0 ? Math.min(1, f / 6) : Math.min(1, f / xf);
  if (isLast) o = Math.min(o, Math.min(1, (sc.durationFrames - f) / (0.9 * FPS)));
  return <AbsoluteFill style={{ opacity: Math.max(0, o) }}>{children}</AbsoluteFill>;
};

export const LifetimeVideo: React.FC<{ withAudio?: boolean }> = ({ withAudio = true }) => {
  const env = getRemotionEnvironment();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <FontGate>
        {TIMELINE.scenes.map((s, i) => {
          const C = SCENES[s.id];
          const next = TIMELINE.scenes[i + 1];
          const dur = next ? next.startFrame - s.startFrame + Math.round(TIMELINE.crossfade * FPS) : s.durationFrames;
          return (
            <Sequence key={s.id} from={s.startFrame} durationInFrames={dur} name={s.id}>
              <SceneFade index={i}>{C ? <C /> : null}</SceneFade>
            </Sequence>
          );
        })}
        <Vignette strength={0.38} />
        <Captions />
      </FontGate>
      {withAudio && !env.isRendering ? <Audio src={staticFile("audio/master.wav")} /> : null}
    </AbsoluteFill>
  );
};
