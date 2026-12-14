/** Composition. The cover is the teaser's final frame, which is designed to work as a poster. */
import React from "react";
import { Composition } from "remotion";
import { loadFonts } from "./components/fonts";
import { DURATION, FPS, H, W } from "./config/timeline";
import { NirmaanTeaser } from "./NirmaanTeaser";

loadFonts();

export const Root: React.FC = () => (
  <>
    <Composition id="NirmaanTeaser" component={NirmaanTeaser} durationInFrames={DURATION} fps={FPS} width={W} height={H} defaultProps={{ withAudio: true }} />
  </>
);
