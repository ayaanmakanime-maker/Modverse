/** Keyframe tracks for numbers, points, poses and faces, with per-key easing (anticipation/overshoot via ease.back). */
import { ease as E, clamp } from "../utilities/math";
import { POSES, type P2 } from "./poses";
import { mixFace, EXPR } from "./expressions";
import { REST2, mixPose2, type Pose2 } from "../characters/char2d";
import type { Face } from "../characters/face";

export type Ease = (t: number) => number;
export type K<T> = [number, T, Ease?];

function seg<T>(keys: K<T>[], t: number): [T, T, number] {
  if (t <= keys[0][0]) return [keys[0][1], keys[0][1], 0];
  const last = keys[keys.length - 1];
  if (t >= last[0]) return [last[1], last[1], 0];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i], [t1, v1, e] = keys[i + 1];
    if (t >= t0 && t <= t1) return [v0, v1, (e ?? E.inOut)(clamp((t - t0) / Math.max(1e-6, t1 - t0)))];
  }
  return [last[1], last[1], 0];
}
export const kn = (keys: K<number>[], t: number) => {
  const [a, b, u] = seg(keys, t);
  return a + (b - a) * u;
};
export const k2 = (keys: K<[number, number]>[], t: number): [number, number] => {
  const [a, b, u] = seg(keys, t);
  return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u];
};
export type PoseRef = string | P2 | (string | P2)[];
export const resolvePose = (p: PoseRef): P2 => {
  if (typeof p === "string") {
    const v = POSES[p];
    if (!v) throw new Error(`unknown pose ${p}`);
    return v;
  }
  if (Array.isArray(p)) return p.reduce<P2>((acc, x) => ({ ...acc, ...resolvePose(x) }), {});
  return p;
};
export const full = (p: PoseRef): Pose2 => ({ ...REST2, ...resolvePose(p) }) as Pose2;
export const kp = (keys: K<PoseRef>[], t: number): Pose2 => {
  const [a, b, u] = seg(keys, t);
  return mixPose2(full(a), full(b), u);
};
export type FaceRef = string | Partial<Face> | (string | Partial<Face>)[];
export const resolveFace = (f: FaceRef): Partial<Face> => {
  if (typeof f === "string") {
    const v = EXPR[f];
    if (!v) throw new Error(`unknown expression ${f}`);
    return v;
  }
  if (Array.isArray(f)) return f.reduce<Partial<Face>>((acc, x) => ({ ...acc, ...resolveFace(x) }), {});
  return f;
};
export const kf = (keys: K<FaceRef>[], t: number): Face => {
  const [a, b, u] = seg(keys, t);
  return mixFace(resolveFace(a), resolveFace(b), u);
};
export { E as ease };
