/** Face-rig parameters shared by every character. */
export interface Face {
  eyeL: number; eyeR: number; // lid openness (1 = relaxed open, 0 = closed, 1.3 = wide)
  lookX: number; lookY: number; // iris offset -1..1 (x towards the screen right, y up)
  browL: number; browR: number; // brow raise -1..1
  browIn: number; // inner corners up (worry, sadness)
  browAng: number; // inner corners down (anger, focus)
  mOpen: number; // 0..1
  smile: number; // -1 (frown) .. 1
  mWide: number; // width factor
  squint: number; // lower lids up
  tears: number; // 0..1 welling, 1..2 running
  sneer: number; // asymmetric corner (forced smile)
  blush: number;
}
export const NEUTRAL: Face = {
  eyeL: 1, eyeR: 1, lookX: 0, lookY: 0, browL: 0, browR: 0, browIn: 0, browAng: 0,
  mOpen: 0, smile: 0, mWide: 1, squint: 0, tears: 0, sneer: 0, blush: 0,
};
