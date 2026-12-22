import { SCENE_CFG } from "../config";
import type { Scene, Draw } from "./base";
import * as A1 from "./act1";
import * as A2 from "./act2";
import * as A3 from "./act3";
import * as A4 from "./act4";
const ALL = { ...A1, ...A2, ...A3, ...A4 } as unknown as Record<string, Draw>;
export const SCENES: Scene[] = SCENE_CFG.map((s) => ({ id: s.id, start: s.start, end: s.end, draw: ALL[s.id] ?? ((c) => { c.g.fillStyle = "#444"; c.g.fillRect(0, 0, 1080, 1920); }) }));
