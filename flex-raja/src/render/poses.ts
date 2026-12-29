/** Posture sheet: every body in the poses the episode needs. usage: tsx src/render/poses.ts <raghu|aai|bhau|pintya|pandit> [scale] */
import { at } from "../core/paint";
import { board } from "./board";
import { VIS } from "../cast/face";
import * as B from "../cast/body";
import { HP } from "../cast/hands";
import { stand, walk, type Pose } from "../cast/act";
const F = { burnt: "L" as const, blood: 1 };
const S: Record<string, [B.Costume, Pose[]]> = {
  raghu: [B.raghuC, [
    { face: { ...F, t: 0.1 } },
    { hip: [10, 4], neck: [0, -290], bend: 10, tilt: 5, hL: [-150, -60], eL: [1, 0], hR: [118, -10], eR: [1, 0.1], handR: HP.fist, face: { ...F, t: 0.3, m: { ...VIS.X, s: 0.6 } }, head: { r: 4 } },
    { neck: [-6, -296], bend: -8, hL: [-200, -470], hR: [70, -190], handR: HP.back, face: { ...F, t: 0.45, m: VIS.AA } },
    { hip: [-14, 8], neck: [30, -286], bend: 16, tilt: -6, hR: [250, -300], handR: HP.point, face: { ...F, t: 0.6 } },
    { hip: [0, 90], neck: [-34, -196], bend: 14, hL: [-210, -110], hR: [190, -90], fL: [-120, 0], fR: [110, 0], face: { ...F, t: 0.5, ll: 1.3, lr: 1.3 }, drag: 0.4 },
    { neck: [8, -290], hR: [104, -370], handR: HP.grip, eR: [0.6, 1], face: { ...F, t: -0.1 } },
    { ...walk(0.5, 90, 1), neck: [16, -282], hL: [40, -110], hR: [60, -60], face: { ...F, t: 0.6 }, w: 0.84 } ]],
  aai: [B.aaiC, [
    { face: { t: 0.1, paan: 0.9 } }, { hL: [40, -110], hR: [-44, -92], handL: HP.fist, handR: HP.fist, face: { t: -0.3, paan: 0.9, ll: 0.6, lr: 0.6 } }, { hL: [-170, -390], handL: HP.grip, hR: [130, -20], eR: [1, 0], handR: HP.fist, neck: [10, -250], bend: 8, face: { t: -0.4, m: VIS.A } }, { hL: [-150, -330], hR: [160, -330], handL: HP.open, handR: HP.open, face: { t: -0.3 } }, { hL: [-250, -220], handL: HP.grip, neck: [-34, -244], bend: -10, face: { t: -0.5 } } ]],
  bhau: [B.bhauC, [
    { face: { t: 0.1 } }, { hL: [-210, -360], handL: HP.open, hR: [90, -380], handR: HP.grip, face: { t: -0.1, bl: [0.7, -0.9], br: [0.7, -0.9] } }, { hL: [-40, 70], hR: [44, 66], neck: [0, -290], hip: [0, 20], face: { t: 0.2 } }, { hL: [-150, -40], eL: [1, 0], hR: [150, -40], eR: [1, 0], face: { t: 0.3 } } ]],
  pintya: [B.pintyaC, [
    { face: { t: 0.1 } }, { hR: [60, -330], handR: HP.grip, face: { t: 0.1 } }, { hL: [-250, -340], handL: HP.grip, face: { t: 0.2 } }, { ...walk(0.4, 90, 1), hL: [-120, -40], hR: [150, -120], face: { t: 0.5 } } ]],
  pandit: [B.panditC, [
    { face: { t: 0.1, glasses: 1 } }, { hL: [-40, -120], hR: [44, -126], handL: HP.pinch, handR: HP.pinch, face: { t: 0, p: 0.4 } }, { hR: [190, -330], handR: HP.pinch, hL: [-20, -110], neck: [16, -270], bend: 10, face: { t: 0.7, p: -0.4, glasses: 1 }, dir: 0.8 }, { neck: [-30, -262], bend: -14, hL: [-170, -380], hR: [150, -390], handL: HP.open, handR: HP.open, face: { t: 0.5, m: VIS.O, glasses: 1 } } ]],
};
for (const n of (process.argv[2] ?? "raghu").split(",")) { const [C, P] = S[n]; board(P.length * 640, 1260, Number(process.argv[3] ?? 0.42), `renders/pose_${n}.png`, (g) => P.forEach((p, i) => stand(g, C, { x: 320 + i * 640, y: 1200, ...p }))); }
void at;
