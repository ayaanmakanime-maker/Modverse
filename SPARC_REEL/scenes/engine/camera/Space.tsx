import React, { createContext, useContext } from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { Camera, DEFAULT_CAMERA, dofBlur, project, Vec3, viewAngles } from "./camera25d";

type SpaceCtx = { cam: Camera; focus: number; aperture: number; maxBlur: number; W: number; H: number };
const Ctx = createContext<SpaceCtx>({ cam: DEFAULT_CAMERA, focus: 1000, aperture: 0.01, maxBlur: 14, W: 1920, H: 1080 });

export const useSpace = () => useContext(Ctx);

/** A 3D space viewed through a camera. Children are <Layer3D/> elements or overlays using useSpace(). */
export const Space: React.FC<{
  camera: Camera;
  focus?: number;
  aperture?: number;
  maxBlur?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ camera, focus = 1000, aperture = 0.01, maxBlur = 14, children, style }) => {
  const { width: W, height: H } = useVideoConfig();
  return (
    <Ctx.Provider value={{ cam: camera, focus, aperture, maxBlur, W, H }}>
      <AbsoluteFill style={{ overflow: "hidden", ...style }}>{children}</AbsoluteFill>
    </Ctx.Provider>
  );
};

/**
 * A planar layer positioned in world space. Rendered at its native pixel size and scaled by the
 * projection; local yaw/pitch are applied with a matching CSS perspective so the plane reads as a
 * real 3D surface. Depth sorting and depth-of-field are automatic.
 */
export const Layer3D: React.FC<{
  at: Vec3;
  w: number;
  h: number;
  yaw?: number;
  pitch?: number;
  roll?: number;
  opacity?: number;
  extraBlur?: number;
  noDof?: boolean;
  shadow?: boolean;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ at, w, h, yaw = 0, pitch = 0, roll = 0, opacity = 1, extraBlur = 0, noDof, children, style }) => {
  const { cam, focus, aperture, maxBlur, W, H } = useSpace();
  const p = project(cam, at, W, H);
  if (!p.visible || opacity <= 0.001) return null;
  const va = viewAngles(cam);
  const effYaw = yaw - (va.yaw * 180) / Math.PI;
  const effPitch = pitch + (va.pitch * 180) / Math.PI;
  const blur = Math.max(0, (noDof ? 0 : dofBlur(p.depth, focus, aperture, maxBlur)) + extraBlur);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: w,
        height: h,
        transformOrigin: "50% 50%",
        transform: `translate(${p.x - w / 2}px, ${p.y - h / 2}px) scale(${p.scale}) perspective(${1400}px) rotateY(${effYaw}deg) rotateX(${effPitch}deg) rotateZ(${roll}deg)`,
        zIndex: Math.round(100000 - p.depth),
        opacity,
        filter: blur > 0.25 ? `blur(${(blur / Math.max(0.35, p.scale)).toFixed(2)}px)` : undefined,
        ...style,
      }}
    >
      {children}
    </div>
  );
};
