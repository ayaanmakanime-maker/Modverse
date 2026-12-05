import React from "react";
import { Composition } from "remotion";
import { LifetimeVideo } from "./Video";
import { TIMELINE } from "./lib/timeline";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="LifetimePoop"
    component={LifetimeVideo}
    durationInFrames={TIMELINE.durationFrames}
    fps={TIMELINE.fps}
    width={TIMELINE.width}
    height={TIMELINE.height}
    defaultProps={{ withAudio: true }}
  />
);
