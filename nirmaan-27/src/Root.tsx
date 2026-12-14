/** Compositions: the full reel, every scene on its own (independently previewable), and the cover. */
import React from "react";
import { Composition, Still } from "remotion";
import { loadFonts } from "./components/fonts";
import { DURATION, FPS, H, SCENES, W } from "./config/timeline";
import { NirmaanReel, SCENE_COMPONENTS } from "./NirmaanReel";
import { Cover } from "./scenes/Cover";

loadFonts();

export const Root: React.FC = () => (
  <>
    <Composition id="NirmaanReel" component={NirmaanReel} durationInFrames={DURATION} fps={FPS} width={W} height={H} />
    {Object.values(SCENES).map((s) => (
      <Composition key={s.id} id={`Scene-${s.name}`} component={SCENE_COMPONENTS[s.id]} durationInFrames={s.dur} fps={FPS} width={W} height={H} />
    ))}
    <Still id="Cover" component={Cover} width={W} height={H} />
  </>
);
