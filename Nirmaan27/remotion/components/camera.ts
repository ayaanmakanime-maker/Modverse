/**
 * Camera choreography: one pure function of the frame per shot (positions, target, lens, focus distance, aperture).
 * Lenses are given in mm on a full-frame body (portrait: the 36 mm side is vertical), as in the brief.
 */
import { SHOT, ORBIT } from "../src/config/cfg";
import { clamp, ease, inv, lerp, noise1, tween, V3, v3lerp } from "../src/lib/anim";
import { GLASSES, HEAD, ORBIT_C, SCREEN_C, SCREEN_N, screenPoint } from "./layout";
import { orbitCamAzimuth } from "./orbit";

export type CamState = { pos: V3; at: V3; fov: number; roll: number; near: number; far: number; focus: number; aperture: number; maxblur: number; bloom: number; fade: number };

export const fovFor = (mm: number, aspect: number) => (2 * Math.atan((aspect < 1 ? 18 : 12) / mm) * 180) / Math.PI;
const dist = (a: V3, b: V3) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** Hand-held micro drift (sub-centimetre), seeded so it is identical every render. */
const drift = (f: number, amt: number): V3 => [noise1(f / 41, 1) * amt, noise1(f / 47, 2) * amt * 0.8, noise1(f / 53, 3) * amt * 0.5];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

/** Lens the camera sees in shot 01 (the student's left lens, on screen right). */
export const MACRO_LENS: V3 = [GLASSES.ipd / 2, GLASSES.y, GLASSES.z];

function base(o: Partial<CamState> & { pos: V3; at: V3; fov: number }): CamState {
  return { roll: 0, near: 0.02, far: 400, focus: dist(o.pos, o.at), aperture: 0, maxblur: 0.008, bloom: 1, fade: 1, ...o };
}

export function camAt(f: number, aspect: number): CamState {
  const land = aspect > 1;
  /* 01 HOOK: macro on the glasses; slow lateral slide so the reflections travel across the lens */
  if (f < SHOT.question.from) {
    const t = f / (SHOT.question.from - 1);
    const e = ease.sine(t);
    // above and in front of the lens: with the lens's pantoscopic tilt and the head looking down, the reflection
    // vector lands on the laptop screen, so the lens mirrors the code and the workflow graph
    const pos: V3 = add([MACRO_LENS[0] - lerp(0.075, 0.025, e), MACRO_LENS[1] + lerp(0.06, 0.045, e), MACRO_LENS[2] - lerp(0.24, 0.19, e)], drift(f, 0.0015));
    const at: V3 = [MACRO_LENS[0] + lerp(-0.012, 0.004, e), MACRO_LENS[1] - 0.002, MACRO_LENS[2]];
    return base({ pos, at, fov: fovFor(land ? 70 : 95, aspect), roll: lerp(-0.05, 0.02, e), focus: dist(pos, MACRO_LENS) + 0.004, aperture: 0.06, maxblur: 0.012, bloom: 0.45, fade: tween(f, 0, 9, ease.out) });
  }
  /* 02 QUESTION: match cut to the screen over the shoulder, then the camera pulls back to reveal the room */
  if (f < SHOT.reveal.from) {
    const t = inv(SHOT.question.from, SHOT.reveal.from, f);
    const e = ease.cinematic(t);
    const start: V3 = land ? [0.26, 1.33, 0.42] : [0.25, 1.36, 0.4];
    const end: V3 = land ? [0.85, 1.55, 1.45] : [0.52, 1.62, 1.42];
    const pos = add(v3lerp(start, end, e), drift(f, 0.004));
    const at = v3lerp([SCREEN_C[0], SCREEN_C[1] + 0.01, SCREEN_C[2]], [0, 1.02, -0.5], e);
    return base({ pos, at, fov: fovFor(lerp(44, 36, e), aspect), focus: dist(pos, SCREEN_C), aperture: 0.012, maxblur: 0.006 });
  }
  /* 03 REVEAL -> 04 ORBIT -> 05 COLLAPSE: camera on a circle around the ring, moving against the panels */
  const rc = (fr: number) => {
    const az = orbitCamAzimuth(fr);
    const r = land ? 3.55 : 3.35;
    const h = land ? 1.72 : 1.78;
    return [ORBIT_C[0] + Math.sin(az) * r, h, ORBIT_C[2] + Math.cos(az) * r] as V3;
  };
  // aim slightly right of the ring centre: the student sits left of frame, the hero panel fills the right
  const orbitAtF = (fr: number): V3 => {
    const az = orbitCamAzimuth(fr);
    return [ORBIT_C[0] + Math.cos(az) * 0.2, 1.03, ORBIT_C[2] - 0.05 - Math.sin(az) * 0.2];
  };
  const orbitAt = orbitAtF(f);
  const orbitFov = (mm: number) => fovFor(mm, aspect);
  if (f < SHOT.orbit.from) {
    // reveal: pull from the OTS end pose out to the orbit pose
    const t = ease.out(inv(SHOT.reveal.from, SHOT.orbit.from + 10, f));
    const from: V3 = land ? [0.85, 1.55, 1.45] : [0.52, 1.62, 1.42];
    const pos = add(v3lerp(from, rc(f), t), drift(f, 0.004));
    const at = v3lerp([0, 1.02, -0.5], orbitAt, t);
    return base({ pos, at, fov: orbitFov(lerp(36, ORBIT_MM, t)), focus: lerp(dist(pos, SCREEN_C), 2.2, t), aperture: 0.008, maxblur: 0.006, bloom: 1 });
  }
  if (f < SHOT.collapse.from) {
    const pos = add(rc(f), drift(f, 0.005));
    const tIn = ease.cinematic(inv(SHOT.orbit.from, SHOT.orbit.from + 20, f));
    const from: V3 = land ? [0.85, 1.55, 1.45] : [0.52, 1.62, 1.42];
    const p2 = tIn < 1 ? v3lerp(v3lerp(from, rc(f), ease.out(inv(SHOT.reveal.from, SHOT.orbit.from + 10, f))), pos, tIn) : pos;
    return base({ pos: p2, at: orbitAt, fov: orbitFov(ORBIT_MM), focus: heroFocus(f, p2), aperture: 0.02, maxblur: 0.012 });
  }
  /* 05 COLLAPSE: push from the orbit to the laptop as the panels stream into the screen */
  if (f < SHOT.celestial.from) {
    const t = inv(SHOT.collapse.from, SHOT.celestial.from, f);
    const a = ease.inOut(clamp(t / 0.62));
    const ots: V3 = land ? [0.02, 1.64, -0.04] : [0.0, 1.63, -0.05]; // above the student's forehead: the head stays out of frame
    const pos0 = rc(SHOT.collapse.from);
    let pos = v3lerp(pos0, ots, a);
    let at = v3lerp(orbitAtF(SHOT.collapse.from), SCREEN_C, a);
    // final push into the (now dark) screen
    const b = ease.inCubic(inv(0.66, 1.0, t));
    pos = v3lerp(pos, screenPoint(0.012), b);
    at = v3lerp(at, screenPoint(-0.4), b);
    return base({ pos: add(pos, drift(f, 0.003 * (1 - b))), at, fov: fovFor(lerp(ORBIT_MM, 50, a), aspect), focus: dist(pos, SCREEN_C), aperture: 0.03 * (1 - b), maxblur: 0.012, near: 0.005 });
  }
  /* 06 CELESTIAL / 07 CTA / END CARD: space. The galaxy sits at the origin of a separate group far from the room. */
  const t = inv(SHOT.celestial.from, SHOT.cta.from, f);
  const e = ease.out(t);
  const z = lerp(14, 6.2, e) - 0.35 * inv(SHOT.cta.from, SHOT.endcard.to, f);
  const pos: V3 = [SPACE[0] + lerp(0.6, 0, e), SPACE[1] + lerp(-0.4, 0.15, e), SPACE[2] + z];
  return base({ pos, at: [SPACE[0], SPACE[1] + 0.05, SPACE[2]], fov: fovFor(40, aspect), roll: lerp(0.08, 0, e), far: 800, bloom: 0.55, fade: 0.45 + 0.55 * tween(f, SHOT.celestial.from, SHOT.celestial.from + 8, ease.out) });
}

export const ORBIT_MM = 32;
/** Space scene origin, far away from the room so the two never overlap. */
export const SPACE: V3 = [0, 0, -300];

/** Focus racks to whichever panel is at the hero position; between panels it rests on the student. */
import { heroInfo } from "./orbit";
function heroFocus(f: number, camPos: V3) {
  const h = heroInfo(f);
  const dPanel = dist(camPos, h.pos);
  const dStudent = dist(camPos, [HEAD[0], 1.05, HEAD[2]]);
  return lerp(dStudent, dPanel, h.dwell);
}
void SCREEN_N;
void ORBIT;
