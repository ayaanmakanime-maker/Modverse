/**
 * Exports the film's camera path and panel transforms (the same functions the renderer uses) to JSON, so the Blender
 * previs scene is keyframed from the exact choreography.  npx tsx scripts/export-scene.ts
 */
import fs from "node:fs";
import path from "node:path";
import * as THREE from "three";
import { camAt } from "../components/camera";
import { N, panelState } from "../components/orbit";
import { ORBIT, SHOT } from "../src/config/cfg";
import { SCREEN_N } from "../components/layout";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const frames = [];
const aspect = 1080 / 1920;
for (let f = 0; f < SHOT.celestial.from; f++) {
  const k = camAt(f, aspect);
  const panels = [];
  for (let i = 0; i < N; i++) {
    const st = panelState(i, f);
    const pos = new THREE.Vector3(...st.pos);
    const toCam = new THREE.Vector3(...k.pos).sub(pos).normalize();
    const outward = new THREE.Vector3(st.pos[0] - ORBIT.center[0], 0, st.pos[2] - ORBIT.center[2]).normalize();
    const fwd = outward.clone().lerp(toCam, ORBIT.frontFacing).normalize();
    if (st.stream > 0) fwd.lerp(new THREE.Vector3(...SCREEN_N), st.stream).normalize();
    const m = new THREE.Matrix4().lookAt(new THREE.Vector3(), fwd.clone().negate(), new THREE.Vector3(0, 1, 0));
    const q = new THREE.Quaternion().setFromRotationMatrix(m).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(-st.fold * Math.PI * 0.5, st.fold * 0.6, 0)));
    panels.push({ pos: st.pos, quat: [q.x, q.y, q.z, q.w], scale: st.scale, visible: st.visible && st.opacity > 0.01 });
  }
  frames.push({ f, cam: { pos: k.pos, at: k.at, fov: k.fov, roll: k.roll, focus: k.focus }, panels });
}
const out = path.join(ROOT, "blender/scenes/scene_data.json");
fs.writeFileSync(out, JSON.stringify({ note: "Three.js world units (metres, Y up). Blender script converts to Z up.", fps: 30, frames }));
console.log(out, frames.length);
