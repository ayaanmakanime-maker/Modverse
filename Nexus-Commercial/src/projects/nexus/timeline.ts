import { createTimeline, TimelineJson } from "../../engine/audio/timeline";
import tlJson from "../../../projects/nexus/timeline.json";

/** Scene order and ranges, derived from the measured voiceover (projects/nexus/timeline.json). */
export const TL = createTimeline(tlJson as unknown as TimelineJson);

export const ORDER = ["S01", "S02", "S03", "S04", "S05", "S06", "S07", "S08", "S09", "S10"] as const;
export type SceneId = (typeof ORDER)[number];

export const SCENES = TL.scenes([...ORDER], { lead: 8, overlap: 12, leads: { S04: 14, S05: 10, S06: 10 } });
