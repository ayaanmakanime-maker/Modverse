/** World layout in metres (Y up). The student sits at the origin facing -Z, toward the laptop. */
import * as THREE from "three";
import { ORBIT } from "../src/config/cfg";
import type { V3 } from "../src/lib/anim";

export const DESK = { y: 0.75, z: -0.46, w: 1.5, d: 0.72, t: 0.035 };
export const HEAD: V3 = [0, 1.215, 0.03];
/** Laptop: base on the desk, screen hinged at the back, leaning back by SCREEN_TILT. */
export const LAPTOP = { base: [0, DESK.y + 0.009, -0.4] as V3, w: 0.32, d: 0.22, t: 0.016, tilt: (16 * Math.PI) / 180 };
export const SCREEN = { w: 0.3, h: 0.19 };
const hingeZ = LAPTOP.base[2] - LAPTOP.d / 2;
const hingeY = LAPTOP.base[1] + LAPTOP.t / 2;
export const HINGE: V3 = [0, hingeY, hingeZ];
/** Screen centre and the unit normal it faces (toward the student). */
export const SCREEN_C: V3 = [0, hingeY + 0.012 + (SCREEN.h / 2 + 0.008) * Math.cos(LAPTOP.tilt), hingeZ - (SCREEN.h / 2 + 0.008) * Math.sin(LAPTOP.tilt)];
export const SCREEN_N: V3 = [0, Math.sin(LAPTOP.tilt), Math.cos(LAPTOP.tilt)];
export const screenPoint = (dist: number): V3 => [SCREEN_C[0] + SCREEN_N[0] * dist, SCREEN_C[1] + SCREEN_N[1] * dist, SCREEN_C[2] + SCREEN_N[2] * dist];

/** Glasses: lens centres (the student's right and left), facing -Z. */
export const GLASSES = { y: 1.236, z: HEAD[2] - 0.112, ipd: 0.064, lensW: 0.05, lensH: 0.037 };

export const ORBIT_C: V3 = ORBIT.center as V3;
export const PANEL_W = ORBIT.panelSize[0];
export const PANEL_H = ORBIT.panelSize[1];
export const WALL_Z = -2.75;

export const vec = (v: V3) => new THREE.Vector3(...v);
