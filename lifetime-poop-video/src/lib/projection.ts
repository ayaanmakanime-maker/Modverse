// Project 3D points to screen pixels with exactly the camera used by <CameraRig>,
// so 2D overlays (labels, clocks, signal lines) stay pinned to 3D objects.
import * as THREE from "three";
import { H, W } from "./timeline";

export type Cam = { position: [number, number, number]; lookAt: [number, number, number]; fov?: number; roll?: number };

export function makeProjector(cam: Cam) {
  const c = new THREE.PerspectiveCamera(cam.fov ?? 40, W / H, 0.1, 900);
  const roll = cam.roll ?? 0;
  c.position.set(...cam.position);
  c.up.set(Math.sin(roll), Math.cos(roll), 0);
  c.lookAt(...cam.lookAt);
  c.updateMatrixWorld();
  c.updateProjectionMatrix();
  const v = new THREE.Vector3();
  return (p: [number, number, number] | THREE.Vector3) => {
    if (p instanceof THREE.Vector3) v.copy(p);
    else v.set(...p);
    const camSpace = v.clone().applyMatrix4(c.matrixWorldInverse);
    v.project(c);
    return { x: ((v.x + 1) / 2) * W, y: ((1 - v.y) / 2) * H, visible: camSpace.z < 0, depth: -camSpace.z };
  };
}
