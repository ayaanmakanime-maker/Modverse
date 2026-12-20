import type { Scene } from "./base";
import { ACT1 } from "./act1";
import { ACT2 } from "./act2";
import { ACT3 } from "./act3";
import { ACT4 } from "./act4";
import { ACT5 } from "./act5";

export const SCENES: Scene[] = [...ACT1, ...ACT2, ...ACT3, ...ACT4, ...ACT5];
