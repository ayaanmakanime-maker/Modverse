import React from "react";
import { AbsoluteFill } from "remotion";
import { Grain, NightField, Vignette } from "../../../engine/lighting/fields";
import { ease } from "../../../engine/motion/easing";
import { keys, lerp, tween } from "../../../engine/motion/interp";
import { useScene } from "../../../engine/scene/SceneContext";
import { useFormat } from "../../../engine/scene/format";
import { Stage3D, StudioRig } from "../../../engine/three/Stage3D";
import { MaskReveal, Words } from "../../../engine/typography/Words";
import { NexusSymbol3D } from "../brand/NexusSymbol3D";
import { Wordmark } from "../brand/NexusSymbol";
import { serif } from "../type";

/**
 * S10 — "Nexus. Work differently."
 * The 3D mark settles out of the ember light of S09; on "Nexus" a light passes across its surface
 * and the wordmark slides out from behind it. The tagline arrives word by word, then the frame holds
 * (the reference's long end hold) and fades to black.
 */
const PX_PER_UNIT = 1080 / (2 * 7 * Math.tan((15 * Math.PI) / 180));
const GEO = 1.3;
const L = { SYM_SCALE: 0.78, CY: 468 /* lockup optical centre */, SYM_CX: 697, SYM_CY: 468, WORD_X: 846 };
// portrait: stacked lockup — mark above, wordmark centred under it, tagline below
const PT = { SYM_SCALE: 1.05, CY: 1010, SYM_CX: 540, SYM_CY: 690, WORD_X: 0 };

export const S10EndCard: React.FC = () => {
  const { f, w, dur } = useScene();
  const { portrait: P, W, H } = useFormat();
  const { SYM_SCALE, CY, SYM_CX, SYM_CY, WORD_X } = P ? PT : L;
  const fov = P ? (2 * Math.atan(H / (2 * 7 * PX_PER_UNIT)) * 180) / Math.PI : 30;
  const nexus = w("s10_nexus", "nexus");
  const work = w("s10_tagline", "work");
  const diff = w("s10_tagline", "differently");

  const inP = tween(f, 0, 16, 0, 1, ease.cubicOut);
  const settle = tween(f, 0, nexus + 18, 0, 1, ease.cinematic);
  const rotY = lerp(-0.85, 0, settle) + Math.sin(f / 70) * 0.012;
  const rotX = lerp(0.22, 0, settle);
  const sc = SYM_SCALE * lerp(0.86, 1, settle);
  const sweepX = keys(f, [
    [nexus - 4, -3.5],
    [nexus + 30, 3.5, ease.cubicOut],
  ]);
  const sweepI = tween(f, nexus - 4, nexus + 4, 0, 14) * (1 - tween(f, nexus + 22, nexus + 36, 0, 1));
  const emissive = tween(f, nexus, nexus + 4, 0, 0.3) - tween(f, nexus + 4, nexus + 30, 0, 0.3, ease.cubicOut);
  const push = 1 + tween(f, 0, dur, 0, 0.035, ease.linear);
  const fadeOut = tween(f, dur - 16, dur - 1, 0, 1, ease.quadInOut);
  const glow = tween(f, nexus - 6, nexus + 20, 0, 1, ease.cubicOut);

  return (
    <AbsoluteFill style={{ background: "#050409" }}>
      <AbsoluteFill style={{ opacity: inP * (1 - fadeOut) }}>
        <NightField intensity={0.42 + glow * 0.18} ember={0.75 - glow * 0.25} bloomX={0.5} emberX={0.36} height={0.8} seed={41} />
        <AbsoluteFill style={{ transform: `scale(${push})`, filter: inP < 1 ? `blur(${((1 - inP) * 20).toFixed(2)}px)` : undefined }}>
          <AbsoluteFill style={{ background: `radial-gradient(${P ? "40% 22%" : "22% 30%"} at ${(SYM_CX / W) * 100}% ${(SYM_CY / H) * 100}%, rgba(118,56,232,${0.3 * glow}) 0%, rgba(118,56,232,0) 70%)` }} />
          <Stage3D camera={{ position: [0, 0, 7], fov }} envIntensity={1.0}>
            <StudioRig keyLight={1.2} rim={2.4} bounce={0.55} localKey={1.25} />
            <pointLight position={[(SYM_CX - W / 2) / PX_PER_UNIT + sweepX, 1.0 + (H / 2 - SYM_CY) / PX_PER_UNIT, 2.2]} intensity={sweepI} distance={5} decay={2} color="#FFFFFF" />
            <group position={[(SYM_CX - W / 2) / PX_PER_UNIT, (H / 2 - SYM_CY) / PX_PER_UNIT, 0]} scale={sc}>
              <NexusSymbol3D scale={GEO} rotation={[rotX, rotY, 0]} emissive={emissive} />
            </group>
          </Stage3D>
          <div style={P ? { position: "absolute", left: 0, right: 0, top: CY, transform: "translateY(-56%)", display: "flex", justifyContent: "center" } : { position: "absolute", left: WORD_X, top: CY, transform: "translateY(-56%)" }}>
            <MaskReveal at={nexus} dur={26} from={P ? "below" : "left"} blur={14} overscan="0.18em">
              <Wordmark size={P ? 190 : 172} color="#F1EAFF" />
            </MaskReveal>
          </div>
          <div style={{ position: "absolute", left: 0, right: 0, top: CY + (P ? 150 : 170), display: "flex", justifyContent: "center" }}>
            <Words
              words={[
                { t: "Work", at: work, style: serif(P ? 96 : 86, "rgba(238,229,255,0.9)") },
                { t: "differently.", at: diff, style: { ...serif(P ? 96 : 86, "#C9A9FF"), paddingRight: 8 } },
              ]}
              enter={{ blur: 18, dur: 18 }}
              gap="0.22em"
            />
          </div>
        </AbsoluteFill>
        <Vignette strength={0.55} />
        <Grain opacity={0.065} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
