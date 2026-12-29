/** Flex01: shot list, voice cues and captions, in exact frames. Lengths live in data/ep01.shots.json. */
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { setCues, type Shot, type Overlay } from "../../core/stage";
import { DRAW1 } from "./part1";
import { DRAW2 } from "./part2";
import { DRAW3 } from "./part3";
import { DRAW4 } from "./part4";
import { DRAW5 } from "./part5";
import { captions, type Cap } from "./captions";
export const ROOT = join(dirname(fileURLToPath(import.meta.url)), "../../..");
const read = (p: string) => JSON.parse(readFileSync(join(ROOT, p), "utf8")), cp = join(ROOT, "data/ep01.cues.json"), DATA = existsSync(cp) ? read("data/ep01.cues.json") : { cues: [] };
setCues(DATA.cues.filter((c: { visemes?: unknown }) => c.visemes));
const DRAW: Record<string, Shot["draw"]> = { ...DRAW1, ...DRAW2, ...DRAW3, ...DRAW4, ...DRAW5 };
type Row = { id: string; frames: number; action: string }; const rows: Row[] = read("data/ep01.shots.json").shots; let at0 = 0;
export const SHOTS: Shot[] = rows.map((r) => { const s = { id: r.id, from: at0, to: at0 + r.frames, action: r.action, draw: DRAW[r.id] }; if (!s.draw) s.draw = () => { throw new Error(`no drawing for ${r.id}`); }; at0 = s.to; return s; });
export const NAME = "Flex01", FRAMES = at0;
export const OVERLAY: Overlay = captions(DATA.cues.flatMap((c: { captions: Cap[] }) => c.captions));
