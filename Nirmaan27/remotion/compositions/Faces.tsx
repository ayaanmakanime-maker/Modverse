/** Utility compositions: each panel face and the laptop screen as flat images (textures for the Blender previs scene). */
import React, { useEffect, useRef } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { drawPanel, PANEL_PX } from "../panels/drawPanel";
import { drawScreen, SCREEN_PX } from "../components/screenUI";

const CanvasFace: React.FC<{ w: number; h: number; draw: (g: CanvasRenderingContext2D) => void }> = ({ w, h, draw }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const handle = delayRender("face");
    document.fonts.ready.then(() => {
      const g = ref.current!.getContext("2d")!;
      draw(g);
      continueRender(handle);
    });
  }, [draw]);
  return <canvas ref={ref} width={w} height={h} style={{ width: w, height: h }} />;
};

export const PanelFace: React.FC<{ i: number }> = ({ i }) => (
  <AbsoluteFill style={{ backgroundColor: "#0E0720" }}>
    <CanvasFace w={PANEL_PX.w} h={PANEL_PX.h} draw={(g) => drawPanel(g, i, 90)} />
  </AbsoluteFill>
);
export const ScreenFace: React.FC = () => (
  <AbsoluteFill>
    <CanvasFace w={SCREEN_PX.w} h={SCREEN_PX.h} draw={(g) => drawScreen(g, 100)} />
  </AbsoluteFill>
);
