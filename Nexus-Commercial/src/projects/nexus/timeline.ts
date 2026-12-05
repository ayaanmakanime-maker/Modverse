import { createTimeline, TimelineJson } from "../../engine/audio/timeline";
import tlJson from "../../../projects/nexus/timeline.json";
import tlReelJson from "../../../projects/nexus-reel/timeline.json";

/**
 * Scene order and ranges, derived from the measured voiceover of each variant:
 *   landscape → projects/nexus/timeline.json       (cinematic baritone, 68 s)
 *   reel      → projects/nexus-reel/timeline.json  (reel presenter, ~41 s)
 * Scenes read the timeline from context (useScene().tl), never from a static import.
 */
export type Variant = "landscape" | "reel";
export const TL = createTimeline(tlJson as unknown as TimelineJson);
export const TL_REEL = createTimeline(tlReelJson as unknown as TimelineJson);

export const ORDER = ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10"] as const;
export type SceneId = (typeof ORDER)[number];

export const timelineFor = (v: Variant) => (v === "reel" ? TL_REEL : TL);
export const scenesFor = (v: Variant) =>
  timelineFor(v).scenes([...ORDER], v === "reel" ? { lead: 6, overlap: 10, leads: { S04: 12, S05: 8, S06: 8 } } : { lead: 8, overlap: 12, leads: { S04: 14, S05: 10, S06: 10 } });
export const SCENES = scenesFor("landscape");
