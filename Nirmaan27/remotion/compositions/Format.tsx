/**
 * Reference-format cut: the shot order and timing of the user-supplied reference reel, told with NIRMAAN's own
 * content: keyboard macro -> product still life -> glasses macro -> locked-off wide while the panels circle the
 * student -> laptop close-up whose screen becomes the title, the tagline and the brand lockup.
 * Existing shots are re-timed by remapping the frame for their subtree (Sequence / Freeze); the screen keeps the
 * composition's real frame through RealFrame.
 */
import React from "react";
import { AbsoluteFill, Freeze, Sequence, useCurrentFrame, useVideoConfig } from "remotion";
import { Stage } from "../components/Stage";
import { camAt } from "../components/camera";
import { Room, useScreenTexture } from "../components/Room";
import { Student } from "../components/Student";
import { Panels } from "../panels/Panels";
import { Keyboard } from "../components/Keyboard";
import { Product } from "../components/Product";
import { FormatOverlays } from "../components/FormatOverlays";
import { MODE, RealFrame } from "../components/mode";
import { C, FS, fmtShot } from "../src/config/cfg";

const World: React.FC = () => {
  const f = useCurrentFrame();
  const shot = fmtShot(f);
  return (
    <RealFrame.Provider value={f}>
      <Inner shot={shot} />
    </RealFrame.Provider>
  );
};

const Inner: React.FC<{ shot: ReturnType<typeof fmtShot> }> = ({ shot }) => {
  const tex = useScreenTexture();
  return (
    <>
      <Keyboard visible={shot === "keys"} />
      <Product visible={shot === "product"} />
      {shot === "macro" && (
        <Sequence from={FS.macro.from - 10} layout="none">
          <Room visible />
          <Student screenTex={tex} visible />
        </Sequence>
      )}
      {shot === "orbit" && (
        <>
          <Room visible />
          <Student screenTex={tex} visible />
          <Panels visible />
        </>
      )}
      {shot === "laptop" && (
        <Freeze frame={440}>
          <Room visible />
        </Freeze>
      )}
    </>
  );
};

export const Format: React.FC<{ extended: boolean }> = ({ extended }) => {
  MODE.format = true;
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Stage width={width} height={height} cam={camAt} fx={{ bloom: 0.9, threshold: 0.92, radius: 0.6, vignette: 0.4, grain: 0.03 }} bg={C.space}>
        <World />
      </Stage>
      <FormatOverlays extended={extended} />
    </AbsoluteFill>
  );
};
