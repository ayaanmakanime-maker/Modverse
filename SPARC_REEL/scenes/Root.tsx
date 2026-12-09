import React from "react";
import { AbsoluteFill, Composition, Sequence } from "remotion";
import { loadFonts } from "./engine/typography/fonts";
import { C, FPS, H, SCENES, TOTAL, W } from "./sparc/brand";
import { S1S2 } from "./sparc/S1S2_Room";
import { S3Automation } from "./sparc/S3_Automation";
import { S4Intro } from "./sparc/S4_Intro";
import { S5WhatWeDo } from "./sparc/S5_WhatWeDo";
import { S6Benefits } from "./sparc/S6_Benefits";
import { S7Cta } from "./sparc/S7_Cta";

loadFonts();

/**
 * SPARC — Engineer the Future. Picture only (sound, subtitles and the persistent logo watermark are
 * composited after assembly: see scripts/stage14_assemble.sh / project_files/openfilm).
 */
export const Reel: React.FC = () => (
  <AbsoluteFill style={{ background: C.void }}>
    <Sequence durationInFrames={SCENES.S3.from} name="S1+S2 hook / smart room">
      <S1S2 />
    </Sequence>
    <Sequence from={SCENES.S3.from} durationInFrames={SCENES.S3.durationInFrames} name="S3 automation">
      <S3Automation />
    </Sequence>
    <Sequence from={SCENES.S4.from} durationInFrames={SCENES.S4.durationInFrames} name="S4 SPARC intro">
      <S4Intro />
    </Sequence>
    <Sequence from={SCENES.S5.from} durationInFrames={SCENES.S5.durationInFrames} name="S5 what we do">
      <S5WhatWeDo />
    </Sequence>
    <Sequence from={SCENES.S6.from} durationInFrames={SCENES.S6.durationInFrames} name="S6 benefits">
      <S6Benefits />
    </Sequence>
    <Sequence from={SCENES.S7.from} durationInFrames={SCENES.S7.durationInFrames} name="S7 CTA">
      <S7Cta />
    </Sequence>
  </AbsoluteFill>
);

export const Root: React.FC = () => (
  <>
    <Composition id="SPARC" component={Reel} durationInFrames={TOTAL} fps={FPS} width={W} height={H} />
  </>
);
