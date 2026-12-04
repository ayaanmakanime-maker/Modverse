import React from "react";
import { Composition } from "remotion";
import { TimeDilation } from "./Video";
import { TIMELINE } from "./lib/timeline";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="TimeDilation"
      component={TimeDilation}
      durationInFrames={TIMELINE.durationFrames}
      fps={TIMELINE.fps}
      width={TIMELINE.width}
      height={TIMELINE.height}
      defaultProps={{ withAudio: true }}
    />
  </>
);
