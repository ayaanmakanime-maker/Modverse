/**
 * 2D typography and brand layer, composited crisply over the 3D render. Inter for statements, Cormorant Garamond
 * for the tagline. Motion is restrained: fades, a few pixels of rise, a soft focus pull and tracking that settles.
 * No typewriter, glitch or bounce. The wordmark is the original poster artwork, never re-typeset or distorted.
 */
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, COPY, EVENT, LOGOS, rgba, SAFE, SANS, SERIF, SHOT } from "../src/config/cfg";
import { ease, env, inv, lerp, smooth, tween } from "../src/lib/anim";

const fadeUp = (f: number, a: number, dur = 14, c = Infinity, d = Infinity): React.CSSProperties => {
  const k = env(f, a, a + dur, c, d, ease.out, ease.in);
  const inK = ease.out(inv(a, a + dur, f));
  return { opacity: k, transform: `translateY(${(1 - inK) * 18}px)`, filter: `blur(${(1 - inK) * 6}px)` };
};

const goldText: React.CSSProperties = {
  backgroundImage: `linear-gradient(180deg, #FFF6E5 0%, ${C.champagne} 45%, #E9BD6A 80%, ${C.gold} 100%)`,
  WebkitBackgroundClip: "text",
  backgroundClip: "text",
  color: "transparent",
};

const Wordmark: React.FC<{ width: number; style?: React.CSSProperties; sweep?: number }> = ({ width, style, sweep = -1 }) => {
  const h = (width * LOGOS.wordmark.h) / LOGOS.wordmark.w;
  return (
    <div style={{ position: "absolute", width, height: h, ...style }}>
      <Img src={staticFile(LOGOS.wordmark.src)} style={{ width, height: h, display: "block", filter: `drop-shadow(0 0 ${width * 0.03}px ${rgba(C.violet, 0.55)})` }} />
      {sweep >= 0 && sweep <= 1 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            WebkitMaskImage: `url(${staticFile(LOGOS.wordmark.mask)})`,
            WebkitMaskSize: "100% 100%",
            maskImage: `url(${staticFile(LOGOS.wordmark.mask)})`,
            maskSize: "100% 100%",
            background: `linear-gradient(100deg, transparent ${lerp(-30, 110, sweep) - 12}%, rgba(255,246,229,0.85) ${lerp(-30, 110, sweep)}%, transparent ${lerp(-30, 110, sweep) + 12}%)`,
            mixBlendMode: "screen",
          }}
        />
      )}
    </div>
  );
};

const Logo: React.FC<{ src: string; h: number; w0: number; h0: number; style?: React.CSSProperties }> = ({ src, h, w0, h0, style }) => (
  <Img src={staticFile(src)} style={{ height: h, width: (h * w0) / h0, objectFit: "contain", ...style }} />
);

const LogoRow: React.FC<{ y: number; scale?: number; opacity: number; cx: number }> = ({ y, scale = 1, opacity, cx }) => (
  <div style={{ position: "absolute", left: cx, top: y, transform: "translateX(-50%)", display: "flex", flexDirection: "column", alignItems: "center", gap: 22 * scale, opacity }}>
    <div style={{ display: "flex", alignItems: "center", gap: 34 * scale }}>
      <Logo src={LOGOS.sparc.src} h={104 * scale} w0={LOGOS.sparc.w} h0={LOGOS.sparc.h} />
      <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 30 * scale, color: rgba(C.lavender, 0.7) }}>×</div>
      <Logo src={LOGOS.shebuilds.src} h={92 * scale} w0={LOGOS.shebuilds.w} h0={LOGOS.shebuilds.h} />
    </div>
    <Logo src={LOGOS.nmims.src} h={62 * scale} w0={LOGOS.nmims.w} h0={LOGOS.nmims.h} style={{ borderRadius: 8 * scale }} />
  </div>
);

export const Overlays: React.FC<{ extended: boolean }> = ({ extended }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const land = width > height;
  const L = SAFE.left, R = width - SAFE.right, T = SAFE.top, B = height - SAFE.bottom;
  const cx = land ? width / 2 : (L + R) / 2;

  /* 01 hook */
  const hookOn = f < SHOT.question.from;
  /* 02 question */
  const qOn = f >= SHOT.question.from && f < SHOT.reveal.from + 4;
  /* 05 collapse */
  const cOn = f >= SHOT.collapse.from && f < SHOT.celestial.from;
  /* 06 / 07 brand */
  const E0 = SHOT.celestial.from + 12;
  const wmIn = smooth(E0 + 36, E0 + 54, f);
  const toCta = ease.inOut(inv(SHOT.cta.from, SHOT.cta.from + 22, f));
  const toEnd = ease.inOut(inv(SHOT.endcard.from, SHOT.endcard.from + 24, f));
  const ctaOut = extended ? 1 - smooth(SHOT.endcard.from, SHOT.endcard.from + 14, f) : 1;
  const wmW = land ? lerp(lerp(880, 620, toCta), 520, toEnd) : lerp(lerp(800, 640, toCta), 540, toEnd);
  const wmH = (wmW * LOGOS.wordmark.h) / LOGOS.wordmark.w;
  const wmCy = land ? lerp(lerp(470, 300, toCta), 250, toEnd) : lerp(lerp(840, 420, toCta), 330, toEnd);
  const wmCx = land ? lerp(width / 2, width * 0.3, toCta) : cx;
  const tagY = wmCy + wmH / 2 + (land ? 50 : 62);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {hookOn && (
        <div style={{ position: "absolute", left: L, right: width - R, top: land ? height * 0.7 : 1300, textAlign: "center", ...fadeUp(f, 12, 16, SHOT.question.from - 10, SHOT.question.from - 1) }}>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: land ? 58 : 64, letterSpacing: `${lerp(0.3, 0.16, tween(f, 12, 60))}em`, color: C.white, textShadow: `0 0 30px ${rgba(C.space, 0.9)}` }}>
            CALLING ALL BUILDERS<span style={{ color: C.champagne }}>.</span>
          </div>
        </div>
      )}
      {qOn && (
        <div style={{ position: "absolute", left: land ? 140 : L + 16, top: land ? 150 : T + 70, textShadow: `0 0 40px ${rgba(C.space, 0.8)}` }}>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: land ? 64 : 74, letterSpacing: "0.04em", color: C.white, ...fadeUp(f, SHOT.question.from + 8, 16, SHOT.reveal.from - 6, SHOT.reveal.from + 2) }}>{COPY.question[0]}</div>
          <div style={{ display: "flex", alignItems: "baseline", gap: 22, marginTop: -6 }}>
            <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: land ? 64 : 74, letterSpacing: "0.04em", color: C.white, ...fadeUp(f, SHOT.question.from + 20, 16, SHOT.reveal.from - 6, SHOT.reveal.from + 2) }}>{COPY.question[1]}</span>
            <span style={{ fontFamily: SANS, fontWeight: 800, fontSize: land ? 150 : 168, letterSpacing: "-0.01em", lineHeight: 1, ...goldText, filter: `drop-shadow(0 0 24px ${rgba(C.gold, 0.35)})`, ...fadeUp(f, SHOT.question.from + 30, 18, SHOT.reveal.from - 6, SHOT.reveal.from + 2) }}>
              {COPY.question[2]}
              {COPY.question[3]}
            </span>
          </div>
        </div>
      )}
      {cOn && (
        <div style={{ position: "absolute", left: L, right: width - R, top: land ? 120 : T + 90, textAlign: "center", textShadow: `0 0 40px ${rgba(C.space, 0.9)}` }}>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: land ? 76 : 84, letterSpacing: "0.06em", color: C.white, ...fadeUp(f, SHOT.collapse.from + 12, 14, SHOT.celestial.from - 8, SHOT.celestial.from - 1) }}>{COPY.collapse[0]}</div>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: land ? 48 : 46, letterSpacing: "0.08em", marginTop: 10, ...goldText, ...fadeUp(f, SHOT.collapse.from + 22, 14, SHOT.celestial.from - 8, SHOT.celestial.from - 1) }}>{COPY.collapse[1]}</div>
        </div>
      )}
      {f >= E0 + 30 && (
        <>
          <div style={{ position: "absolute", left: wmCx - wmW / 2, top: wmCy - wmH / 2, opacity: wmIn, filter: `blur(${(1 - wmIn) * 10}px)` }}>
            <Wordmark width={wmW} sweep={inv(E0 + 44, E0 + 74, f) < 1 ? inv(E0 + 44, E0 + 74, f) : inv(SHOT.endcard.from + 20, SHOT.endcard.from + 50, f) % 1.0001} />
          </div>
          <div style={{ position: "absolute", left: wmCx - 500, width: 1000, top: tagY, textAlign: "center", fontFamily: SERIF, fontWeight: 600, fontSize: lerp(lerp(land ? 50 : 50, 38, toCta), 34, toEnd), letterSpacing: "0.2em", color: C.ivory, ...fadeUp(f, E0 + 52, 18) }}>
            {EVENT.tagline}
          </div>
        </>
      )}
      {/* 07 CTA */}
      {f >= SHOT.cta.from && ctaOut > 0 && (
        <div style={{ position: "absolute", inset: 0, opacity: ctaOut }}>
          <div style={{ position: "absolute", left: land ? width * 0.55 : L, width: land ? width * 0.4 : R - L, top: land ? 250 : 720, textAlign: land ? "left" : "center" }}>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: land ? 26 : 30, letterSpacing: "0.16em", color: C.lavender, lineHeight: 1.45, ...fadeUp(f, SHOT.cta.from + 8, 14) }}>
              <>NATIONAL-LEVEL<br />AI &amp; AUTOMATION HACKATHON</>
            </div>
            <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: land ? 92 : 104, letterSpacing: "0.01em", marginTop: 18, whiteSpace: "nowrap", ...goldText, ...fadeUp(f, SHOT.cta.from + 14, 16) }}>{COPY.cta.month}</div>
            <div style={{ display: "inline-block", marginTop: 34, padding: "18px 44px", border: `2px solid ${C.champagne}`, borderRadius: 999, background: rgba(C.gold, 0.12), fontFamily: SANS, fontWeight: 700, fontSize: 36, letterSpacing: "0.12em", color: C.ivory, ...fadeUp(f, SHOT.cta.from + 22, 16) }}>{COPY.cta.register}</div>
            <div style={{ marginTop: 28, fontFamily: SANS, fontWeight: 500, fontSize: 36, color: C.white, letterSpacing: "0.02em", ...fadeUp(f, SHOT.cta.from + 28, 16) }}>{COPY.cta.handle}</div>
          </div>
          <LogoRow y={land ? 760 : 1230} cx={land ? width * 0.3 : cx} scale={land ? 0.9 : 1} opacity={env(f, SHOT.cta.from + 26, SHOT.cta.from + 44)} />
        </div>
      )}
      {extended && f >= SHOT.endcard.from && <EndCard f={f} land={land} cx={cx} width={width} />}
    </AbsoluteFill>
  );
};

export const EndCard: React.FC<{ f: number; land: boolean; cx: number; width: number }> = ({ f, land, cx, width }) => {
  const a = SHOT.endcard.from + 10;
  const qr = 400;
  const col = (label: string, val: string, delay: number) => (
    <div style={{ textAlign: "center", ...fadeUp(f, a + delay, 16) }}>
      <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 22, letterSpacing: "0.2em", color: C.lavender }}>{label.toUpperCase()}</div>
      <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 36, color: C.white, marginTop: 8 }}>{val}</div>
    </div>
  );
  const ec = COPY.endCard;
  const left = land ? width * 0.52 : cx;
  return (
    <>
      <div style={{ position: "absolute", left: left - (land ? 0 : 450), width: land ? 860 : 900, top: land ? 200 : 556, textAlign: "center" }}>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 104, lineHeight: 1, ...goldText, ...fadeUp(f, a, 16) }}>{ec.prize[0]}</div>
        <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 28, letterSpacing: "0.24em", color: C.ivory, marginTop: 10, ...fadeUp(f, a + 4, 16) }}>{ec.prize[1].toUpperCase()}</div>
        <div style={{ display: "flex", justifyContent: "center", gap: 70, marginTop: 40 }}>
          {col(ec.online[0], ec.online[1], 8)}
          <div style={{ width: 1, background: rgba(C.gold, 0.5), ...fadeUp(f, a + 10, 16) }} />
          {col(ec.offline[0], ec.offline[1], 12)}
        </div>
      </div>
      {/* the QR is stationary: it only fades in, never moves or scales */}
      <div style={{ position: "absolute", left: (land ? width * 0.3 : cx) - qr / 2 - 18, top: land ? 520 : 880, opacity: env(f, a + 14, a + 26) }}>
        <div style={{ padding: 18, background: "#FFFAF0", borderRadius: 26, boxShadow: `0 0 0 3px ${C.gold}, 0 0 60px ${rgba(C.gold, 0.25)}` }}>
          <Img src={staticFile(LOGOS.qr.src)} style={{ width: qr, height: qr, display: "block", imageRendering: "pixelated" }} />
        </div>
      </div>
      <div style={{ position: "absolute", left: land ? width * 0.52 : cx - 450, width: land ? 860 : 900, top: land ? 640 : 1336, textAlign: "center" }}>
        <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 26, color: rgba(C.white, 0.8), letterSpacing: "0.04em", ...fadeUp(f, a + 20, 14) }}>{ec.scan}</div>
        <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 30, marginTop: 26, ...fadeUp(f, a + 24, 14) }}>
          <div style={{ padding: "16px 46px", borderRadius: 999, background: `linear-gradient(100deg, #FFF2D2, ${C.champagne} 45%, ${C.gold})`, fontFamily: SANS, fontWeight: 800, fontSize: 36, letterSpacing: "0.08em", color: C.space }}>{ec.register.toUpperCase()}</div>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 32, color: C.white }}>{EVENT.instagram}</div>
        </div>
      </div>
      <LogoRowSmall f={f} a={a} land={land} cx={cx} width={width} />
    </>
  );
};

const LogoRowSmall: React.FC<{ f: number; a: number; land: boolean; cx: number; width: number }> = ({ f, a, land, cx, width }) => (
  <div style={{ position: "absolute", left: land ? width * 0.52 + 430 : cx, top: land ? 860 : 1478, transform: "translateX(-50%)" }}>
    <div style={{ display: "flex", alignItems: "center", gap: 26, ...fadeUp(f, a + 28, 14) }}>
      <Logo src={LOGOS.sparc.src} h={78} w0={LOGOS.sparc.w} h0={LOGOS.sparc.h} />
      <Logo src={LOGOS.shebuilds.src} h={70} w0={LOGOS.shebuilds.w} h0={LOGOS.shebuilds.h} />
      <Logo src={LOGOS.nmims.src} h={52} w0={LOGOS.nmims.w} h0={LOGOS.nmims.h} style={{ borderRadius: 7 }} />
    </div>
  </div>
);
