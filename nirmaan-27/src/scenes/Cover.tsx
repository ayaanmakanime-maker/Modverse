/**
 * Cover still (1080×1920; the centre 1080×1350 also works as a 4:5 grid crop): the poster identity with the
 * wordmark, tagline, event type and the key dates. Fully static, every element is drawn at rest.
 */
import React from "react";
import { AbsoluteFill } from "remotion";
import { FlowBackdrop } from "../components/FlowBackdrop";
import { gradText } from "../components/Kinetic";
import { MetallicText } from "../components/MetallicText";
import { Divider, Grain, Logo } from "../components/Overlays";
import { EVENT } from "../config/event";
import { COLORS, FONTS } from "../config/theme";

export const Cover: React.FC = () => (
  <AbsoluteFill style={{ background: COLORS.ink }}>
    <FlowBackdrop warm={1.1} cool={1} dim={1} zoom={1} shift={[0.05, 0.2]} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(16,9,31,0.6) 0%, rgba(16,9,31,0.2) 30%, rgba(16,9,31,0.25) 55%, rgba(16,9,31,0.85) 80%, rgba(16,9,31,0.92) 100%)" }} />
    <div style={{ position: "absolute", top: 230, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 34 }}>
      <Logo id="nmims" height={76} at={-100} glint={false} />
      <Divider height={66} at={-100} />
      <Logo id="mpstme" height={74} at={-100} glint={false} />
    </div>
    <div style={{ position: "absolute", top: 400, width: 1080, display: "flex", justifyContent: "center" }}>
      <div style={{ fontFamily: FONTS.sans, fontWeight: 600, fontSize: 28, letterSpacing: "0.5em", color: COLORS.gold }}>SPARC PRESENTS</div>
    </div>
    <div style={{ position: "absolute", top: 470, width: 1080, display: "flex", justifyContent: "center" }}>
      <div style={{ display: "flex", alignItems: "baseline", gap: 18 }}>
        <MetallicText text={EVENT.nameDevanagari} font={FONTS.devanagari} size={200} sweepAt={-1000} glow={0.65} lineHeight={1.45} />
        <MetallicText text="’27" font={FONTS.display} weight={600} size={114} sweepAt={-1000} glow={0.5} lineHeight={1.2} />
      </div>
    </div>
    <div style={{ position: "absolute", top: 790, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
      <div style={{ fontFamily: FONTS.display, fontWeight: 600, fontSize: 70, letterSpacing: "0.12em", color: COLORS.white, textShadow: "0 4px 24px rgba(10,4,24,0.8)" }}>NIRMAAN ’27</div>
      <div style={{ fontFamily: FONTS.display, fontWeight: 600, fontSize: 38, letterSpacing: "0.14em", color: COLORS.gold }}>{EVENT.tagline}</div>
    </div>
    <div style={{ position: "absolute", top: 1020, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      <div style={{ fontFamily: FONTS.sans, fontWeight: 800, fontSize: 40, color: COLORS.white, letterSpacing: "0.04em" }}>NATIONAL-LEVEL HACKATHON</div>
      <div style={{ fontFamily: FONTS.sans, fontWeight: 900, fontSize: 52, letterSpacing: "0.01em", ...gradText("energy"), filter: "brightness(1.25)" }}>AI × WORKFLOW AUTOMATION</div>
    </div>
    <div style={{ position: "absolute", top: 1230, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 46 }}>
      <Logo id="sparc" height={120} at={-100} glint={false} />
      <div style={{ fontFamily: FONTS.display, fontSize: 44, color: COLORS.gold }}>×</div>
      <Logo id="shebuilds" height={120} at={-100} glint={false} />
    </div>
    <div style={{ position: "absolute", top: 1430, width: 1080, display: "flex", justifyContent: "center" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "14px 30px", borderRadius: 50, background: "rgba(255,135,79,0.16)", border: "2px solid rgba(255,135,79,0.8)" }}>
        <div style={{ width: 14, height: 14, borderRadius: 7, background: COLORS.orange, boxShadow: `0 0 12px ${COLORS.orange}` }} />
        <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 28, letterSpacing: "0.1em", color: "#FFE0CC" }}>REGISTRATIONS OPEN · DEADLINE {EVENT.dates.deadline.when}</div>
      </div>
    </div>
    <Grain opacity={0.03} />
  </AbsoluteFill>
);
