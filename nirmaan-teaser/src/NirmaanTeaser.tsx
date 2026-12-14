/**
 * NIRMAAN ’27 - The Reveal. 16 s, 1080 x 1920, 60 fps, 960 frames. One continuous shot: the 3D world (ribbons,
 * fragments, particles, energy source) runs underneath the whole film; the four scenes add their typography and
 * light on top, each gated by story frame (see timeline.ts). Mystery -> curiosity -> suspense -> reveal -> anticipation.
 */
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { World } from "./components/World";
import { TitleLockup } from "./components/TitleLockup";
import { Grain, Vignette } from "./components/Overlays";
import { COLORS } from "./config/theme";
import { Atmosphere, Mystery } from "./scenes/Mystery";
import { BuildUp } from "./scenes/BuildUp";
import { NirmaanReveal } from "./scenes/NirmaanReveal";
import { JanuaryAnnouncement } from "./scenes/JanuaryAnnouncement";

export const NirmaanTeaser: React.FC<{ withAudio?: boolean }> = ({ withAudio = true }) => {
  useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: COLORS.ink, overflow: "hidden" }}>
      <World />
      <Atmosphere />
      <Vignette strength={0.55} />
      <Mystery />
      <BuildUp />
      <NirmaanReveal />
      <TitleLockup />
      <JanuaryAnnouncement />
      <Grain opacity={0.045} />
      {withAudio && <Audio src={staticFile("audio/teaser_mix.wav")} />}
    </AbsoluteFill>
  );
};
