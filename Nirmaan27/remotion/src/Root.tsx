/** Compositions: the 22 s reel, the 27 s registration cut (reel + end card) and the recomposed 16:9 version. */
import React from "react";
import { Composition } from "remotion";
import { Film } from "../compositions/Film";
import { Format } from "../compositions/Format";
import { PanelFace, ScreenFace } from "../compositions/Faces";
import { DURATION, DURATION_EXT, FPS, H, W, CFG, LOGOS } from "./config/cfg";
import { loadFonts, loadImages } from "./lib/fonts";

loadFonts();
loadImages([LOGOS.notion.src, LOGOS.unstop.src, LOGOS.wordmark.src, LOGOS.sparc.src, LOGOS.shebuilds.src, LOGOS.nmims.src]);

export const Root: React.FC = () => (
  <>
    <Composition id="Reel" component={Film} durationInFrames={DURATION} fps={FPS} width={W} height={H} defaultProps={{ extended: false }} />
    <Composition id="Extended" component={Film} durationInFrames={DURATION_EXT} fps={FPS} width={W} height={H} defaultProps={{ extended: true }} />
    <Composition id="Landscape" component={Film} durationInFrames={DURATION} fps={FPS} width={CFG.video.landscape.width} height={CFG.video.landscape.height} defaultProps={{ extended: false }} />
    {/* reference-format cut: 16:9 primary, 9:16 version, each with a registration (end card) cut */}
    <Composition id="Format" component={Format} durationInFrames={DURATION} fps={FPS} width={CFG.video.landscape.width} height={CFG.video.landscape.height} defaultProps={{ extended: false }} />
    <Composition id="FormatExtended" component={Format} durationInFrames={DURATION_EXT} fps={FPS} width={CFG.video.landscape.width} height={CFG.video.landscape.height} defaultProps={{ extended: true }} />
    <Composition id="FormatVertical" component={Format} durationInFrames={DURATION} fps={FPS} width={W} height={H} defaultProps={{ extended: false }} />
    <Composition id="FormatVerticalExtended" component={Format} durationInFrames={DURATION_EXT} fps={FPS} width={W} height={H} defaultProps={{ extended: true }} />
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <Composition key={i} id={`PanelFace${i}`} component={PanelFace} durationInFrames={1} fps={FPS} width={600} height={920} defaultProps={{ i }} />
    ))}
    <Composition id="ScreenFace" component={ScreenFace} durationInFrames={1} fps={FPS} width={1024} height={648} />
  </>
);
