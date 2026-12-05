import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { SceneSlot } from "../../engine/scene/SceneContext";
import { C } from "./brand/tokens";
import { S01Opening } from "./scenes/S01_Opening";
import { S02Problem, S03Overload } from "./scenes/S02_S03_Problem";
import { S04Meet } from "./scenes/S04_Meet";
import { S05Workspace } from "./scenes/S05_Workspace";
import { S06AIAction } from "./scenes/S06_AIAction";
import { S07Connected } from "./scenes/S07_Connected";
import { S08Clarity } from "./scenes/S08_Clarity";
import { S09Matters } from "./scenes/S09_Matters";
import { S10EndCard } from "./scenes/S10_EndCard";
import { ORDER, SCENES, SceneId, TL } from "./timeline";

const REGISTRY: Partial<Record<SceneId, React.FC>> = {
  S01: S01Opening,
  S02: S02Problem,
  S03: S03Overload,
  S04: S04Meet,
  S05: S05Workspace,
  S06: S06AIAction,
  S07: S07Connected,
  S08: S08Clarity,
  S09: S09Matters,
  S10: S10EndCard,
};

/** Master timeline: scenes are placed from narration-derived ranges; later scenes overlap earlier ones. */
export const NexusCommercial: React.FC<{ only?: SceneId[]; mute?: boolean }> = ({ only, mute }) => (
  <AbsoluteFill style={{ background: C.nearBlack }}>
    {ORDER.filter((id) => !only || only.includes(id)).map((id) => {
      const Comp = REGISTRY[id];
      return Comp ? (
        <SceneSlot key={id} tl={TL} range={SCENES[id]} name={id}>
          <Comp />
        </SceneSlot>
      ) : null;
    })}
    {!mute && <Audio src={staticFile("audio/nexus/voiceover.wav")} />}
  </AbsoluteFill>
);

export const NEXUS_DURATION = TL.durationInFrames;
