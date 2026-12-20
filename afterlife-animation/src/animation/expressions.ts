/** The 14 required expressions (plus neutral), as face-rig parameters. Blendable: see mixFace. */
import { NEUTRAL, type Face } from "../characters/face";

export const EXPR: Record<string, Partial<Face>> = {
  neutral: {},
  confusion: { browL: 0.55, browR: -0.15, browIn: 0.3, eyeL: 1.08, eyeR: 0.88, mOpen: 0.1, smile: -0.12, lookX: 0.25, sneer: 0.2 },
  curiosity: { browL: 0.45, browR: 0.4, eyeL: 1.15, eyeR: 1.15, mOpen: 0.07, smile: 0.12, lookY: 0.12 },
  exhaustion: { eyeL: 0.42, eyeR: 0.46, browIn: 0.3, browL: -0.25, browR: -0.25, smile: -0.25, mOpen: 0.04, lookY: -0.25 },
  disappointment: { eyeL: 0.62, eyeR: 0.62, lookY: -0.7, browIn: 0.55, browL: -0.15, browR: -0.15, smile: -0.5 },
  forcedSmile: { smile: 0.45, sneer: 0.7, eyeL: 0.85, eyeR: 0.85, browIn: 0.4, squint: 0.15, lookX: -0.2 },
  disbelief: { browL: 0.75, browR: 0.7, eyeL: 1.25, eyeR: 1.25, mOpen: 0.28, smile: -0.12 },
  frustration: { browAng: 0.85, eyeL: 0.82, eyeR: 0.82, smile: -0.5, mWide: 1.08, squint: 0.25, lookY: -0.1 },
  vulnerability: { browIn: 0.85, eyeL: 1.05, eyeR: 1.05, lookY: -0.15, smile: -0.18, mOpen: 0.06, tears: 0.35 },
  regret: { browIn: 0.8, eyeL: 0.6, eyeR: 0.62, lookY: -0.7, lookX: 0.45, smile: -0.4, mOpen: 0.05 },
  shock: { browL: 1.0, browR: 1.0, eyeL: 1.4, eyeR: 1.4, mOpen: 0.75, mWide: 0.8 },
  realisation: { browL: 0.55, browR: 0.5, browIn: 0.35, eyeL: 1.2, eyeR: 1.2, mOpen: 0.2 },
  grief: { browIn: 1.0, eyeL: 0.5, eyeR: 0.55, squint: 0.3, smile: -0.6, mOpen: 0.16, tears: 1.6, lookY: -0.3 },
  relief: { eyeL: 0.4, eyeR: 0.44, browL: 0.15, browR: 0.15, browIn: 0.25, smile: 0.35, mOpen: 0.06 },
  gratitude: { eyeL: 0.82, eyeR: 0.82, smile: 0.55, browIn: 0.3, squint: 0.25, tears: 0.45, blush: 0.35 },
  // supporting looks for the cast
  warm: { smile: 0.7, squint: 0.3, eyeL: 0.85, eyeR: 0.85, browL: 0.15, browR: 0.15 },
  beam: { smile: 0.9, mOpen: 0.35, squint: 0.35, eyeL: 0.8, eyeR: 0.8, browL: 0.3, browR: 0.3 },
  closedSmile: { smile: 0.65, eyeL: 0.04, eyeR: 0.04, browL: 0.2, browR: 0.2 },
  concern: { browIn: 0.75, browL: 0.1, browR: 0.1, eyeL: 1.0, eyeR: 1.0, smile: -0.2 },
  sternDad: { browAng: 0.55, smile: -0.35, eyeL: 0.8, eyeR: 0.8, lookY: -0.1 },
  sneer: { browAng: 0.6, smile: 0.2, sneer: 1.0, eyeL: 0.75, eyeR: 0.85, squint: 0.3 },
  laugh: { smile: 1.0, mOpen: 0.55, squint: 0.45, eyeL: 0.35, eyeR: 0.35, browL: 0.35, browR: 0.35 },
  asleep: { eyeL: 0, eyeR: 0, smile: 0.05, mOpen: 0.04 },
  composed: { browIn: 0.55, smile: -0.25, eyeL: 0.85, eyeR: 0.85, squint: 0.15 },
};
export const REQUIRED14 = ["confusion", "curiosity", "exhaustion", "disappointment", "forcedSmile", "disbelief", "frustration", "vulnerability", "regret", "shock", "realisation", "grief", "relief", "gratitude"];
export const LABEL: Record<string, string> = { forcedSmile: "forced smile", gratitude: "quiet gratitude" };

const KEYS = Object.keys(NEUTRAL) as (keyof Face)[];
export function face(e: string | Partial<Face>): Face {
  return { ...NEUTRAL, ...(typeof e === "string" ? EXPR[e] : e) };
}
export function mixFace(a: string | Partial<Face>, b: string | Partial<Face>, t: number): Face {
  const A = face(a), B = face(b), out = { ...NEUTRAL };
  for (const k of KEYS) (out[k] as number) = (A[k] as number) + ((B[k] as number) - (A[k] as number)) * t;
  return out;
}
export function addFace(base: Partial<Face>, over: Partial<Face>): Partial<Face> {
  return { ...base, ...over };
}
