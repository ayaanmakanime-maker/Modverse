/** The film: one 3D world (room + student + panels, then space) under a crisp 2D typography layer. */
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Stage } from "../components/Stage";
import { camAt } from "../components/camera";
import { Room, useScreenTexture } from "../components/Room";
import { Student } from "../components/Student";
import { Panels } from "../panels/Panels";
import { Celestial } from "../components/Celestial";
import { Overlays } from "../components/Overlays";
import { C, SHOT } from "../src/config/cfg";
import { OUTLINE } from "../components/orbit";

const World: React.FC = () => {
  const f = useCurrentFrame();
  const tex = useScreenTexture();
  const inRoom = f < SHOT.celestial.from;
  return (
    <>
      <Room visible={inRoom} />
      <Student screenTex={tex} visible={inRoom} />
      <Panels visible={inRoom && f >= OUTLINE.form - 6} />
      <Celestial visible={!inRoom} />
    </>
  );
};

export const Film: React.FC<{ extended: boolean }> = ({ extended }) => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: C.space }}>
      <Stage width={width} height={height} cam={camAt} fx={{ bloom: 0.9, threshold: 0.92, radius: 0.6, vignette: 0.42, grain: 0.03 }} bg={C.space}>
        <World />
      </Stage>
      <Overlays extended={extended} />
    </AbsoluteFill>
  );
};
