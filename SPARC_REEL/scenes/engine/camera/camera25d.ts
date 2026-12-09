/**
 * Cinematic camera system (2.5D).
 *
 * A real perspective camera (position, target, fov, roll) projects world-space points to the screen.
 * HTML layers (interfaces, cards, type) are placed by projection, so they get true perspective
 * scaling, parallax and depth ordering, and the same projection drives SVG overlays (connection
 * lines), so lines and cards always agree. Depth of field is computed per layer from its distance
 * to the focal plane.
 *
 * World units are pixels: with the default camera (z = -1000, fov ≈ 56.7°) a layer at z = 0 renders
 * at 1:1 scale on a 1920×1080 frame.
 */
export type Vec3 = [number, number, number];
export type Camera = { pos: Vec3; target: Vec3; fov: number; roll?: number };

export const DEFAULT_CAMERA: Camera = { pos: [0, 0, -1000], target: [0, 0, 0], fov: 56.7 };

const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: Vec3, b: Vec3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: Vec3, b: Vec3): Vec3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a: Vec3): Vec3 => {
  const l = Math.hypot(a[0], a[1], a[2]) || 1;
  return [a[0] / l, a[1] / l, a[2] / l];
};

export type Projected = { x: number; y: number; scale: number; depth: number; visible: boolean };

export function basis(cam: Camera) {
  const fwd = norm(sub(cam.target, cam.pos));
  // screen-space y grows downward, world y grows downward too (matches CSS)
  const worldUp: Vec3 = [0, -1, 0];
  let right = norm(cross(fwd, worldUp)); // (0,0,1)×(0,-1,0) = (1,0,0)
  let up = cross(right, fwd); // (1,0,0)×(0,0,1) = (0,-1,0): screen-up is world -y
  if (cam.roll) {
    const c = Math.cos(cam.roll), s = Math.sin(cam.roll);
    const r2: Vec3 = [right[0] * c + up[0] * s, right[1] * c + up[1] * s, right[2] * c + up[2] * s];
    const u2: Vec3 = [up[0] * c - right[0] * s, up[1] * c - right[1] * s, up[2] * c - right[2] * s];
    right = r2;
    up = u2;
  }
  return { fwd, right, up };
}

export function project(cam: Camera, p: Vec3, W = 1920, H = 1080): Projected {
  const { fwd, right, up } = basis(cam);
  const d = sub(p, cam.pos);
  const z = dot(d, fwd);
  const focal = H / 2 / Math.tan((cam.fov * Math.PI) / 360);
  if (z <= 1) return { x: 0, y: 0, scale: 0, depth: z, visible: false };
  const x = dot(d, right);
  const y = dot(d, up);
  return { x: W / 2 + (x * focal) / z, y: H / 2 - (y * focal) / z, scale: focal / z, depth: z, visible: true };
}

/** Camera-relative yaw/pitch of the view direction, for tilting billboard layers consistently. */
export function viewAngles(cam: Camera) {
  const { fwd } = basis(cam);
  return { yaw: Math.atan2(fwd[0], fwd[2]), pitch: Math.asin(-fwd[1]) };
}

/** Depth-of-field blur radius (px) for a layer at `depth`, given focus distance and aperture. */
export function dofBlur(depth: number, focus: number, aperture = 0.012, max = 16) {
  return Math.min(max, Math.abs(depth - focus) * aperture);
}

export function lerpCam(a: Camera, b: Camera, t: number): Camera {
  const l = (x: number, y: number) => x + (y - x) * t;
  const lv = (x: Vec3, y: Vec3): Vec3 => [l(x[0], y[0]), l(x[1], y[1]), l(x[2], y[2])];
  return { pos: lv(a.pos, b.pos), target: lv(a.target, b.target), fov: l(a.fov, b.fov), roll: l(a.roll ?? 0, b.roll ?? 0) };
}
