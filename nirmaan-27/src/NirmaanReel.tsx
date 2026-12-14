/**
 * Master composition: eight scenes on one 2640-frame (44 s, 60 fps) timeline, plus the persistent SPARC mark.
 * Transitions live inside the scenes' own durations, so the total length never changes.
 */
import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { SparcBadge } from "./components/Overlays";
import { SceneId, SCENES } from "./config/timeline";
import { COLORS } from "./config/theme";
import { Hook } from "./scenes/Hook";
import { EventReveal } from "./scenes/EventReveal";
import { Hackathon } from "./scenes/Hackathon";
import { Challenge } from "./scenes/Challenge";
import { Rewards } from "./scenes/Rewards";
import { Timeline } from "./scenes/Timeline";
import { Eligibility } from "./scenes/Eligibility";
import { CallToAction } from "./scenes/CallToAction";

export const SCENE_COMPONENTS: Record<SceneId, React.FC> = {
  hook: Hook, reveal: EventReveal, hackathon: Hackathon, challenge: Challenge, rewards: Rewards, timeline: Timeline, eligibility: Eligibility, cta: CallToAction,
};

export const NirmaanReel: React.FC = () => (
  <AbsoluteFill style={{ background: COLORS.ink }}>
    {Object.values(SCENES).map((s) => {
      const C = SCENE_COMPONENTS[s.id];
      return (
        <Sequence key={s.id} from={s.from} durationInFrames={s.dur} name={s.name}>
          <C />
        </Sequence>
      );
    })}
    {/* SPARC stays subtly present from the hackathon scene to the end of eligibility (scenes 2 and 8 carry full branding) */}
    <SparcBadge from={SCENES.hackathon.from + 20} to={SCENES.eligibility.to - 6} />
  </AbsoluteFill>
);
