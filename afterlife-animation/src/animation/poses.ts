/** Hand-authored 2D key poses (partial Pose2 overrides, degrees / cm) and procedural cycles. */
import type { Pose2 } from "../characters/char2d";

export type P2 = Partial<Pose2>;
export const POSES: Record<string, P2> = {
  stand: {},
  // Ari's resting posture: slight hunch, head forward, shoulders rolled
  hunch: { bow: 0.12, neck: 5, shL: -0.6, shR: -0.6, armL: [4, 14, 0], armR: [4, 14, 0] },
  slump: { bow: 0.3, neck: 10, head: 3, pitch: 0.45, shL: -1.4, shR: -1.4, armL: [2, 6, 0], armR: [2, 6, 0] },
  upright: { bow: 0, neck: -2, shL: 0.3, shR: 0.3 },
  lookUp: { pitch: -0.6, neck: -6 },
  lookDown: { pitch: 0.7, neck: 8 },
  // seated, front view (thighs foreshortened towards us)
  sitFront: { y: 50, legL: [88, 88, 0], legR: [88, 88, 0], legAbL: 9, legAbR: 9, armL: [22, 55, 0], armR: [22, 55, 0], twL: 35, twR: 35 },
  // seated, side view
  sitSide: { y: 50, legL: [86, 88, 0], legR: [80, 94, 0], armL: [22, 45, 0], armR: [16, 50, 0], bow: 0.08 },
  sitSlump: { y: 52, legL: [84, 84, 0], legR: [78, 90, 0], armL: [30, 50, 0], armR: [24, 55, 0], bow: 0.35, neck: 10, pitch: 0.4 },
  type: { y: 50, legL: [86, 88, 0], legR: [80, 94, 0], armL: [42, 55, 0], armR: [38, 60, 0], twL: 12, twR: 12, frontL: 1, frontR: 1, handL: "flat", handR: "flat", bow: 0.22, neck: 6 },
  // kneeling on one knee (side view)
  kneel: { y: 44, legL: [-12, 108, 0], legR: [86, 92, 0], bow: 0.12, neck: 4 },
  crouch: { y: 52, legL: [110, 140, 0], legR: [104, 146, 0], bow: 0.4, neck: -8 },
  // gestures (front view unless noted)
  welcome: { armL: [15, 35, 0], armR: [15, 35, 0], abL: 42, abR: 42, twL: -80, twR: -80, handL: "open", handR: "open", neck: -2 },
  clasp: { armL: [22, 112, 0], armR: [22, 112, 0], abL: 12, abR: 12, twL: 72, twR: 72, frontL: 1, frontR: 1, handL: "fist", handR: "fist", shL: 0.6, shR: 0.6 },
  handHeart: { armR: [20, 122, 50], abR: 14, twR: 78, frontR: 1, handR: "open" },
  handMouth: { armR: [30, 148, 0], abR: 22, twR: 52, frontR: 1, handR: "open", head: 3 },
  palmUp: { armL: [22, 85, 0], abL: 14, twL: 20, frontL: 1, handL: "palm" },
  dismiss: { armR: [28, 70, 0], abR: 24, twR: -30, handR: "open", frontR: 1 },
  phone: { armR: [18, 128, 0], abR: 10, twR: 48, frontR: 1, handR: "hold", pitch: 0.6, neck: 8 },
  wave: { armR: [8, 95, 0], abR: 88, twR: -90, handR: "wave" },
  shrug: { shL: 2.2, shR: 2.2, armL: [22, 90, 0], armR: [22, 90, 0], abL: 22, abR: 22, twL: -45, twR: -45, handL: "open", handR: "open", head: -4 },
  handsFall: { armL: [1, 2, 0], armR: [1, 2, 0], abL: 3, abR: 3, twL: 0, twR: 0, shL: -1.6, shR: -1.6, handL: "relax", handR: "relax" },
  // side-view arm poses
  reachSide: { armR: [72, 8, 0], frontR: 1, handR: "open", bow: 0.1 },
  armsBack: { armL: [-18, 8, 0], armR: [-14, 8, 0] },
};

/** Walk cycle (side view). phase in cycles; stride 0..1. Contact-down-pass-up with arm counter-swing. */
export function walk(phase: number, stride = 1): P2 {
  const p = phase * 2 * Math.PI;
  const s = Math.sin(p), c = Math.cos(p);
  const leg = (ph: number): [number, number, number] => {
    const sw = Math.sin(ph);
    const knee = Math.max(0, Math.sin(ph + 1.1)) * 42 + 6;
    return [sw * 24 * stride, knee * stride, -sw * 8];
  };
  return {
    legL: leg(p), legR: leg(p + Math.PI),
    armL: [-s * 18 * stride, 18 + 8 * Math.max(0, -s), 0], armR: [s * 18 * stride, 18 + 8 * Math.max(0, s), 0],
    y: -Math.abs(c) * 2.2 * stride + 1.5, lean: 3 * stride, head: -s * 1.2,
  };
}
/** Run cycle (side view). */
export function run(phase: number): P2 {
  const p = phase * 2 * Math.PI;
  const s = Math.sin(p);
  const leg = (ph: number): [number, number, number] => [Math.sin(ph) * 42, Math.max(0, Math.sin(ph + 1.3)) * 95 + 10, -Math.sin(ph) * 12];
  return {
    legL: leg(p), legR: leg(p + Math.PI), armL: [-s * 40, 85, 0], armR: [s * 40, 85, 0],
    y: -Math.abs(Math.cos(p)) * 6 + 3, lean: 9, head: -3,
  };
}
