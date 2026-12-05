import React from "react";
import { AbsoluteFill } from "remotion";
import { Grain, NightField, Vignette } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { keys, lerp, tween } from "../../../engine/motion/interp";
import { useScene } from "../../../engine/scene/SceneContext";
import { Stage3D, StudioRig } from "../../../engine/three/Stage3D";
import { NexusSymbol3D } from "../brand/NexusSymbol3D";
import { s05Start } from "./S05_Workspace";
import { useFormat } from "../../../engine/scene/format";

/**
 * S04 — "Meet Nexus."
 * The point of light left by S03 becomes the construction site of the symbol: three bevelled parts
 * arrive from different depths (overlapping action, staggered) and lock together on the word "Nexus".
 * A light sweeps across the surface. The finished mark then travels to the exact screen position of
 * the app's sidebar logo — a match cut into the product.
 */
const PX_PER_UNIT = 1080 / (2 * 7 * Math.tan((15 * Math.PI) / 180));
const GEO = 1.3; // geometry scale (world units per 100 SVG units)

export const S04Meet: React.FC = () => {
  const { f, w, dur } = useScene();
  const { portrait: P, W, H } = useFormat();
  const S05_START = s05Start(P);
  // portrait keeps the landscape pixel scale: widen the vertical FOV so 1 world unit = PX_PER_UNIT px
  const fov = P ? (2 * Math.atan(H / (2 * 7 * PX_PER_UNIT)) * 180) / Math.PI : 30;
  const fMeet = w("s04_meet", "meet");
  const fNexus = w("s04_meet", "nexus");
  const lock = fNexus + 2;

  const part = (start: number, end: number, from: [number, number, number], rot: [number, number, number]) => {
    const p = tween(f, start, end, 0, 1, ease.cinematic);
    const o = tween(f, start, start + 8, 0, 1, ease.quadInOut);
    return { pos: from.map((v) => v * (1 - p)) as [number, number, number], rot: rot.map((v) => v * (1 - p)) as [number, number, number], opacity: o };
  };
  const left = part(fMeet - 12, lock - 2, [-2.6, -1.9, 2.2], [0.2, 1.1, -0.7]);
  const diag = part(fMeet - 8, lock, [0.6, 2.6, -3.4], [1.3, 0.2, 0.9]);
  const right = part(fMeet - 4, lock + 2, [2.8, 1.2, 2.6], [-0.6, -1.2, 0.5]);

  // match move to the app logo
  const mStart = dur - 30, mEnd = dur - 8;
  const m = tween(f, mStart, mEnd, 0, 1, ease.heavyInOut);
  const targetScale = (S05_START.logoPx / PX_PER_UNIT) / GEO;
  const tx = (S05_START.logo[0] - W / 2) / PX_PER_UNIT;
  const ty = (H / 2 - S05_START.logo[1]) / PX_PER_UNIT;
  const settle = tween(f, lock, lock + 40, 0, 1, ease.quintOut);
  const rotY = lerp(lerp(-0.75, -0.2, tween(f, 0, lock + 6, 0, 1, ease.cubicOut)), -0.08, settle * 0.6);
  const rotX = lerp(0.28, 0.06, tween(f, 0, lock + 20, 0, 1, ease.cubicOut));
  const groupRot: [number, number, number] = [lerp(rotX, 0, m), lerp(rotY, 0, m), 0];
  const scaleNow = lerp(1 + tween(f, lock, mStart, 0, 0.04, ease.linear), targetScale, m);

  // light sweep across the surface after the lock; brief emissive warmth on contact
  const sweepX = keys(f, [
    [lock - 2, -4.5],
    [lock + 34, 4.5, ease.cubicOut],
  ]);
  const emissive = tween(f, lock - 1, lock + 3, 0, 0.35, ease.quadInOut) - tween(f, lock + 3, lock + 26, 0, 0.35, ease.cubicOut);

  // the seed of light from S03, absorbed by the construction
  const seed = 1 - tween(f, fMeet - 10, lock, 0, 1, ease.cubicOut);
  const glow = tween(f, lock - 4, lock + 10, 0, 1, ease.expoOut) * (1 - m * 0.8);

  return (
    <AbsoluteFill style={{ background: "#050409" }}>
      <NightField intensity={0.35 + glow * 0.35} ember={0.5} bloomX={0.5} emberX={0.14} seed={8} height={0.85} />
      <AbsoluteFill
        style={{
          background: `radial-gradient(28% 34% at 50% 50%, rgba(118,56,232,${0.28 * glow}) 0%, rgba(118,56,232,0) 70%)`,
          transform: `translate(${lerp(0, S05_START.logo[0] - W / 2, m)}px, ${lerp(0, S05_START.logo[1] - H / 2, m)}px) scale(${lerp(1, 0.25, m)})`,
        }}
      />
      {seed > 0 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
          <div
            style={{
              width: 70,
              height: 70,
              borderRadius: 100,
              background: "radial-gradient(circle, rgba(255,255,255,1) 0%, rgba(196,160,255,0.9) 22%, rgba(118,56,232,0.45) 50%, rgba(118,56,232,0) 72%)",
              transform: `scale(${2.6 * seed + 0.2})`,
              opacity: seed,
            }}
          />
        </AbsoluteFill>
      )}
      <Stage3D camera={{ position: [0, 0, 7], fov }} envIntensity={1.0}>
        <StudioRig keyLight={1.2} rim={2.6} bounce={0.6} localKey={1.3} />
        <pointLight position={[sweepX, 1.2, 2.4]} intensity={tween(f, lock - 2, lock + 6, 0, 16) * (1 - tween(f, lock + 26, lock + 40, 0, 1))} distance={6} decay={2} color="#FFFFFF" />
        <group position={[lerp(0, tx, m), lerp(0, ty, m), 0]} scale={scaleNow}>
          <NexusSymbol3D scale={GEO} rotation={groupRot} parts={{ left, diag, right }} emissive={emissive} />
        </group>
      </Stage3D>
      <Vignette strength={0.55} />
      <Grain opacity={0.07} />
    </AbsoluteFill>
  );
};
