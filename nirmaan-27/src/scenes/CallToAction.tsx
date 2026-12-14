/**
 * SCENE 8 — CALL TO ACTION (0:38–0:44, frames 2280–2639)
 * The poster's identity: silk violet/orange backdrop, institutional logos, the निर्माण ’27 wordmark, organiser and
 * collaborator, the registration details and the partner row. The QR code (generated from the exact registration
 * URL) is on screen, stationary and at full contrast, from the first frame to the last, layered above every effect.
 * Everything else settles within the first second so the whole call to action stays readable for the full 6 s.
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ease } from "../animations/easing";
import { clamp, inv, tween } from "../animations/interp";
import { FlowBackdrop } from "../components/FlowBackdrop";
import { gradText, Label, RevealLine } from "../components/Kinetic";
import { MetallicText } from "../components/MetallicText";
import { Flare, Grain, LightSweep, Logo, QR } from "../components/Overlays";
import { EVENT } from "../config/event";
import { SCENES } from "../config/timeline";
import { COLORS, FONTS } from "../config/theme";

const D = SCENES.cta.dur; // 360
const QR_X = 130, QR_Y = 972, QR_S = 424;

export const CallToAction: React.FC = () => {
  const f = useCurrentFrame();
  const inFlare = 1 - ease.out(inv(0, 26, f));
  const sweep = inv(D - 96, D - 40, f); // the closing light pass (QR is above it)
  const pulse = 0.5 + 0.5 * Math.sin((f / 60) * Math.PI * 2); // 1 Hz, on the 120 BPM half-beat grid
  const rise = (at: number, dur = 20) => {
    const p = ease.out(inv(at, at + dur, f));
    return { opacity: p, transform: `translateY(${(1 - p) * 22}px)` };
  };
  return (
    <AbsoluteFill style={{ background: COLORS.ink }}>
      <FlowBackdrop warm={1} cool={1} dim={0.85} zoom={1.05} shift={[0.15, 0.1]} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(16,9,31,0.62) 0%, rgba(16,9,31,0.35) 30%, rgba(16,9,31,0.55) 48%, rgba(16,9,31,0.82) 62%, rgba(16,9,31,0.9) 100%)" }} />

      {/* institution */}
      <div style={{ position: "absolute", top: 206, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 34 }}>
        <Logo id="nmimsMpstme" height={96} at={0} dur={18} glint={false} style={{ filter: "drop-shadow(0 8px 22px rgba(6,2,18,0.55))" }} />
      </div>

      {/* wordmark */}
      <div style={{ position: "absolute", top: 318, width: 1080, display: "flex", justifyContent: "center" }}>
        <RevealLine at={2} dur={26} blur={14}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
            <MetallicText text={EVENT.nameDevanagari} font={FONTS.devanagari} size={150} sweepAt={30} sweepDur={60} glow={0.55} lineHeight={1.45} />
            <MetallicText text="’27" font={FONTS.display} weight={600} size={86} sweepAt={42} sweepDur={50} glow={0.45} lineHeight={1.2} />
          </div>
        </RevealLine>
      </div>
      <div style={{ position: "absolute", top: 552, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}>
        <div style={{ fontFamily: FONTS.display, fontWeight: 600, fontSize: 50, letterSpacing: "0.12em", color: COLORS.white, ...rise(8) }}>NIRMAAN ’27</div>
        <Label text={EVENT.tagline} at={12} dur={22} size={30} track={0.14} weight={600} font={FONTS.display} color={COLORS.gold} />
      </div>
      <div style={{ position: "absolute", top: 686, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", ...rise(16) }}>
        <div style={{ fontFamily: FONTS.sans, fontWeight: 800, fontSize: 40, letterSpacing: "0.02em", color: COLORS.white, lineHeight: 1.18 }}>ONE HACKATHON.</div>
        <div style={{ fontFamily: FONTS.sans, fontWeight: 800, fontSize: 40, letterSpacing: "0.02em", lineHeight: 1.18, ...gradText("energy"), filter: "brightness(1.25)" }}>ENDLESS POSSIBILITIES.</div>
      </div>

      {/* organiser x collaborator */}
      <div style={{ position: "absolute", top: 812, width: 1080, display: "flex", justifyContent: "center", alignItems: "flex-end", gap: 70 }}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 600, fontSize: 18, letterSpacing: "0.3em", color: "rgba(248,245,255,0.75)", ...rise(18) }}>ORGANISED BY</div>
          <Logo id="sparc" height={104} at={14} dur={22} />
        </div>
        <div style={{ fontFamily: FONTS.display, fontSize: 40, color: COLORS.gold, paddingBottom: 30, opacity: tween(f, 18, 34) }}>×</div>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 600, fontSize: 18, letterSpacing: "0.3em", color: "rgba(248,245,255,0.75)", ...rise(20) }}>IN COLLABORATION WITH</div>
          <Logo id="shebuilds" height={104} at={18} dur={22} />
        </div>
      </div>

      {/* registration column (right of the QR) */}
      <div style={{ position: "absolute", left: QR_X + QR_S + 34, top: QR_Y + 10, width: 920 - (QR_X + QR_S + 34), display: "flex", flexDirection: "column", gap: 0 }}>
        <div style={{ alignSelf: "flex-start", display: "flex", alignItems: "center", gap: 12, padding: "9px 16px", borderRadius: 40, background: "rgba(255,135,79,0.16)", border: "1.5px solid rgba(255,135,79,0.75)", ...rise(4, 16) }}>
          <div style={{ width: 12, height: 12, borderRadius: 6, background: COLORS.orange, boxShadow: `0 0 ${6 + 10 * pulse}px ${COLORS.orange}` }} />
          <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 19, letterSpacing: "0.1em", color: "#FFD2B8" }}>REGISTRATIONS OPEN</div>
        </div>
        <div style={{ marginTop: 26, ...rise(8, 18) }}>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 800, fontSize: 38, lineHeight: 1.05, color: COLORS.white }}>REGISTER ON</div>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 900, fontSize: 60, lineHeight: 1.05, letterSpacing: "-0.01em", ...gradText("gold") }}>UNSTOP</div>
        </div>
        <div style={{ marginTop: 26, ...rise(12, 18) }}>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 700, fontSize: 22, letterSpacing: "0.16em", color: "rgba(255,192,154,0.95)" }}>DEADLINE:</div>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 800, fontSize: 31, color: COLORS.white, whiteSpace: "nowrap", marginTop: 4 }}>{EVENT.dates.deadline.when}</div>
        </div>
        <div style={{ marginTop: 30, fontFamily: FONTS.mono, fontWeight: 700, fontSize: 21, letterSpacing: "0.08em", color: COLORS.gold, ...rise(16, 18) }}>← SCAN TO REGISTER</div>
      </div>

      {/* partners */}
      <div style={{ position: "absolute", top: 1438, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", gap: 18, ...rise(20, 22) }}>
        <div style={{ fontFamily: FONTS.sans, fontWeight: 600, fontSize: 18, letterSpacing: "0.3em", color: "rgba(248,245,255,0.7)" }}>PARTNERS</div>
        <div style={{ display: "flex", alignItems: "center", gap: 26 }}>
          <Logo id="unstop" height={52} at={22} glint={false} />
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 4 }}>
            <Logo id="notion" height={50} at={24} glint={false} />
            <div style={{ fontFamily: FONTS.sans, fontWeight: 500, fontSize: 16, letterSpacing: "0.02em", color: "rgba(248,245,255,0.88)", whiteSpace: "nowrap", ...rise(26, 18) }}>(Documentation Partner)</div>
          </div>
          <Logo id="drrashel" height={42} at={26} glint={false} />
          <Logo id="ifoc" height={52} at={28} glint={false} />
        </div>
      </div>

      <Flare level={inFlare * 0.9} cy={700} color="#FFE3C0" />
      <LightSweep p={sweep} angle={110} color="255,222,176" />
      <Grain opacity={0.035} />

      {/* QR: stationary, full contrast, from frame 0 to the end, above all overlays */}
      <div style={{ position: "absolute", left: QR_X - 10, top: QR_Y - 10, width: QR_S + 20, height: QR_S + 20, borderRadius: 26,
        boxShadow: `0 0 40px rgba(255,170,110,${0.25 + 0.12 * clamp(pulse)}), 0 0 0 2px rgba(255,224,163,0.7)` }} />
      <div style={{ position: "absolute", left: QR_X, top: QR_Y }}>
        <QR url={EVENT.registrationUrl} size={QR_S} />
      </div>
    </AbsoluteFill>
  );
};
