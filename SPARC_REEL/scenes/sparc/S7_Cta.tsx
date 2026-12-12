import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ease } from "../engine/motion/easing";
import { lerp, tween } from "../engine/motion/interp";
import { C, F, SCENES, hasMark, mark } from "./brand";
import { Backdrop, Flash, Grain, LogoCard, Title, Vignette } from "./kit";
import { InfinityTrail } from "./motifs";

const S = SCENES.S7.from;
const L = (k: string) => mark(k) - S;
const CARD_CY = 820;
/** "The future isn't something we wait for..." is narrated only in the long cut. */
const HAS_FUTURE = hasMark("s7_future");

/** A big infinity that keeps drawing, then contracts into the official logo's loops. */
const Motif: React.FC = () => {
  const f = useCurrentFrame();
  const logo = L("s7_logo");
  const k = tween(f, logo - 30, logo - 2, 0, 1, ease.heavyInOut);
  const cx = 540, cy = lerp(1060, CARD_CY - 115, k), a = lerp(500, 380, k);
  const breath = 1 + Math.sin(f / 18) * 0.01 * (1 - k);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
      <g transform={`translate(${cx} ${cy}) scale(${breath}) translate(${-cx} ${-cy})`}>
        <InfinityTrail at={0} dur={Math.max(20, Math.min(70, logo - 4))} cx={cx} cy={cy} a={a} width={lerp(12, 15, k)} fadeAt={logo + 4} tail={0.5} />
      </g>
    </svg>
  );
};

export const S7Cta: React.FC = () => {
  const f = useCurrentFrame();
  const end = SCENES.S7.durationInFrames;
  const create = HAS_FUTURE ? L("s7_create") : -999, logo = L("s7_logo"), cta = L("s7_cta");
  const words = [
    { t: "INNOVATE.", at: L("s7_innovate") },
    { t: "AUTOMATE.", at: L("s7_automate") },
    { t: "ELEVATE.", at: L("s7_elevate") },
  ];
  const nm = tween(f, logo + 12, logo + 26, 0, 1, ease.typeIn);
  const ctaP = tween(f, cta, cta + 12, 0, 1, ease.typeIn);
  const settle = 1 + tween(f, logo, end, 0.0, 0.035, ease.linear);
  return (
    <AbsoluteFill>
      <Backdrop glowY={0.48} intensity={0.85 + 0.35 * tween(f, logo - 6, logo + 10, 0, 1)} />
      <Motif />
      {HAS_FUTURE && <Title
        lines={[[{ t: "THE" }, { t: "FUTURE" }, { t: "ISN'T" }], [{ t: "SOMETHING" }, { t: "WE" }], [{ t: "WAIT" }, { t: "FOR." }]]}
        at={L("s7_future")}
        wordAt={[2, 4, 16, 22, 30, 34, 39].map((x) => x + L("s7_future"))}
        size={104}
        y={430}
        exitAt={create - 12}
        exitDur={10}
      />}
      {HAS_FUTURE && <Title
        lines={[[{ t: "IT'S" }, { t: "SOMETHING" }], [{ t: "WE" }, { t: "CREATE.", c: C.magenta }]]}
        at={create - 14}
        wordAt={[create - 14, create - 11, create - 5, create]}
        size={112}
        y={470}
        exitAt={logo - 8}
        exitDur={8}
      />}
      <AbsoluteFill style={{ transform: `scale(${settle})` }}>
        <LogoCard at={logo} cy={CARD_CY} width={900} />
        <div style={{ position: "absolute", top: 1166, width: "100%", textAlign: "center", fontFamily: F.display, fontWeight: 600, fontSize: 46, letterSpacing: "0.24em", color: C.white, opacity: nm, transform: `translateY(${(1 - nm) * 16}px)` }}>
          NMIMS <span style={{ color: C.neon }}>|</span> MPSTME
        </div>
        <div style={{ position: "absolute", top: 1246, width: "100%", display: "flex", justifyContent: "center", gap: 26 }}>
          {words.map((w) => {
            const p = tween(f, w.at - 2, w.at + 10, 0, 1, ease.typeIn);
            return (
              <div key={w.t} style={{ overflow: "hidden" }}>
                <div style={{ fontFamily: F.display, fontWeight: 700, fontSize: 52, letterSpacing: "0.02em", color: C.white, transform: `translateY(${(1 - p) * 100}%)`, opacity: p }}>
                  {w.t.slice(0, -1)}
                  <span style={{ color: C.neon }}>.</span>
                </div>
              </div>
            );
          })}
        </div>
        <div style={{ position: "absolute", top: 1338, width: "100%", display: "flex", justifyContent: "center", opacity: ctaP }}>
          <div
            style={{
              padding: "18px 40px", borderRadius: 60, fontFamily: F.display, fontWeight: 700, fontSize: 46, letterSpacing: "0.06em",
              color: C.white, background: `linear-gradient(90deg, ${C.violet}, ${C.magenta})`,
              boxShadow: `0 16px 50px rgba(242,27,96,${0.35 * ctaP})`, transform: `scale(${0.92 + 0.08 * ctaP})`,
            }}
          >
            BE PART OF WHAT&apos;S NEXT.
          </div>
        </div>
      </AbsoluteFill>
      {HAS_FUTURE && <Flash at={create} peak={0.18} color={C.magenta} />}
      <Flash at={cta} peak={0.22} color={C.neon} />
      <Vignette strength={0.45} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
