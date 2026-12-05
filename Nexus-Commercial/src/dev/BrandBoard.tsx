import { AbsoluteFill } from "remotion";
import { NightField, Grain } from "../engine/lighting/fields";
import { Lockup, NexusSymbol, Wordmark } from "../projects/nexus/brand/NexusSymbol";
import { FONTS } from "../engine/typography/fonts";
import { C } from "../projects/nexus/brand/tokens";

export const BrandBoard: React.FC = () => (
  <AbsoluteFill>
    <NightField />
    <div style={{ position: "absolute", left: 140, top: 150 }}><NexusSymbol size={360} /></div>
    <div style={{ position: "absolute", left: 620, top: 210 }}><Lockup size={120} /></div>
    <div style={{ position: "absolute", left: 640, top: 400, fontFamily: FONTS.serif, fontStyle: "italic", fontSize: 64, color: C.lavender }}>Work differently.</div>
    <div style={{ position: "absolute", left: 140, top: 640, width: 760, height: 300, background: "#F7F3FE", borderRadius: 18, display: "flex", alignItems: "center", gap: 40, padding: 50 }}>
      <NexusSymbol size={150} bg="#F7F3FE" idSuffix="l" />
      <Wordmark size={100} color={C.ink} />
    </div>
    <div style={{ position: "absolute", left: 980, top: 640, display: "flex", gap: 36, alignItems: "center" }}>
      <div style={{ width: 120, height: 120, borderRadius: 28, background: C.deepViolet, display: "flex", alignItems: "center", justifyContent: "center" }}><NexusSymbol size={84} bg={C.deepViolet} idSuffix="a" /></div>
      <div style={{ width: 64, height: 64, borderRadius: 16, background: C.primary, display: "flex", alignItems: "center", justifyContent: "center" }}><NexusSymbol size={44} mono="#fff" idSuffix="m" /></div>
      <NexusSymbol size={32} idSuffix="s" />
      <div style={{ fontFamily: FONTS.sans, fontWeight: 300, fontSize: 72, color: C.lavender, letterSpacing: "-0.035em" }}>Building <span style={{ fontFamily: FONTS.serif, fontStyle: "italic", fontWeight: 400 }}>great</span></div>
    </div>
    <Grain />
  </AbsoluteFill>
);
