/**
 * Scene 4 (6.50-10.00 s): January 2027. The title glides into its poster position (TitleLockup.tsx); COMING THIS /
 * JANUARY / 2027 rises beneath it, JANUARY in metallic champagne gold; the institution, the organiser and the
 * collaborator settle into the upper band and the partners into a compact row below. Everything is fully visible by
 * 7.3 s and holds, readable, to the last frame (which doubles as the poster / cover).
 */
import React from "react";
import { useCurrentFrame } from "remotion";
import { ease } from "../animations/easing";
import { inv } from "../animations/interp";
import { LAYOUT, LogoId, TEXT } from "../config/brand";
import { COLORS, CX, FONTS } from "../config/theme";
import { T } from "../config/timeline";
import { RevealLine } from "../components/Kinetic";
import { MetallicText } from "../components/MetallicText";
import { Logo } from "../components/Overlays";

const Row: React.FC<{ top: number; gap: number; children: React.ReactNode }> = ({ top, gap, children }) => (
  <div style={{ position: "absolute", left: 0, width: 2 * CX, top, display: "flex", justifyContent: "center", alignItems: "center", gap }}>{children}</div>
);

export const JanuaryAnnouncement: React.FC = () => {
  const f = useCurrentFrame();
  if (f < T.settle) return null;
  const A = LAYOUT.announce.top;
  const x = ease.out(inv(T.logosCollab + 8, T.logosCollab + 26, f));
  const rule = ease.out(inv(T.partners - 6, T.partners + 20, f));
  const partners: [LogoId, number][] = [["unstop", 48], ["notion", 48], ["drrashel", 40], ["ifoc", 48]];
  return (
    <>
      {/* institution */}
      <Row top={LAYOUT.institution.top} gap={0}>
        <Logo id="nmimsMpstme" height={LAYOUT.institution.height} at={T.logosTop} dur={22} glint={false} style={{ filter: "drop-shadow(0 8px 22px rgba(6,2,18,0.6))" }} />
      </Row>
      {/* organiser × collaborator */}
      <Row top={LAYOUT.organiser.top} gap={34}>
        <Logo id="sparc" height={LAYOUT.organiser.height} at={T.logosCollab} dur={22} />
        <div style={{ fontFamily: FONTS.sans, fontWeight: 300, fontSize: 30, color: COLORS.gold, opacity: x }}>×</div>
        <Logo id="shebuilds" height={LAYOUT.organiser.height} at={T.logosCollab + 4} dur={22} />
      </Row>

      {/* COMING THIS / JANUARY / 2027 */}
      <div style={{ position: "absolute", left: 0, width: 2 * CX, top: A, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <RevealLine at={T.coming} dur={22}>
          <div style={{ fontFamily: FONTS.sans, fontWeight: 500, fontSize: 30, letterSpacing: "0.5em", marginRight: "-0.5em", color: COLORS.white, opacity: 0.9, whiteSpace: "nowrap" }}>{TEXT.coming}</div>
        </RevealLine>
        <div style={{ marginTop: 4 }}>
          <RevealLine at={T.january} dur={26}>
            <MetallicText text={TEXT.month} font={FONTS.sans} size={120} weight={700} tracking="0.05em" sweepAt={T.january + 16} sweepDur={56} every={T.echo - 4 - (T.january + 16)} glow={0.6} depth={5} lineHeight={1.12} />
          </RevealLine>
        </div>
        <div style={{ marginTop: 2 }}>
          <RevealLine at={T.year} dur={22}>
            <div style={{ fontFamily: FONTS.sans, fontWeight: 300, fontSize: 60, letterSpacing: "0.52em", marginRight: "-0.52em", color: COLORS.white, whiteSpace: "nowrap", textShadow: "0 0 24px rgba(170,120,255,0.45)" }}>{TEXT.year}</div>
          </RevealLine>
        </div>
      </div>

      {/* partners */}
      <div style={{ position: "absolute", left: CX - 210 * rule, top: LAYOUT.partners.top - 38, width: 420 * rule, height: 1, background: "linear-gradient(90deg, rgba(255,224,163,0) 0%, rgba(255,224,163,0.55) 50%, rgba(255,224,163,0) 100%)" }} />
      <Row top={LAYOUT.partners.top} gap={LAYOUT.partners.gap}>
        {partners.map(([id, h], i) => (
          <Logo key={id} id={id} height={h} at={T.partners + i * 3} dur={18} glint={false} />
        ))}
      </Row>
    </>
  );
};
