/** Flex01: shot list, voice cues and captions, in exact frames. */
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { setCues, type Shot, type Overlay } from "../../core/stage";
import { PART1 } from "./part1";
export const ROOT = join(dirname(fileURLToPath(import.meta.url)), "../../..");
const cp = join(ROOT, "data/ep01.cues.json"); const DATA = existsSync(cp) ? JSON.parse(readFileSync(cp, "utf8")) : { cues: [] };
setCues(DATA.cues.filter((c: { visemes?: unknown }) => c.visemes));
export const NAME = "Flex01", FRAMES = 1344;
export const SHOTS: Shot[] = [...PART1];
export const OVERLAY: Overlay | undefined = undefined;
