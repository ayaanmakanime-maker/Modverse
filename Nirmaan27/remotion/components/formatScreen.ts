/**
 * Laptop screen for the reference-format cut, at 2x resolution because the camera ends almost square-on to it:
 * the live editor + workflow graph, then the title, the tagline and the brand lockup, each settling in with a short
 * fade and a few pixels of rise.
 */
import { C, FMT, FS, LOGOS } from "../src/config/cfg";
import { ease, inv, smooth } from "../src/lib/anim";
import { img } from "../src/lib/fonts";
import { drawScreen, SCREEN_PX } from "./screenUI";

export const FORMAT_PX = { w: SCREEN_PX.w * 2, h: SCREEN_PX.h * 2 };
const SANS = "Inter";
const SERIF = "'Cormorant Garamond'";

/** Film frame whose editor/graph state the screen shows at format frame f (avoids the film's burst and flare). */
const filmFrame = (f: number) => (f < FS.orbit.from ? f - FS.macro.from + 10 : f < FS.laptop.from ? f : 300 + (f - FS.laptop.from));

/** A line made of a sans part and an italic-serif accent, centred on cx. */
function mixedLine(g: CanvasRenderingContext2D, cx: number, y: number, a: string, b: string, sa: number, sb: number, ca: string, cb: string, wa = 500) {
  g.font = `${wa} ${sa}px ${SANS}`;
  const wA = g.measureText(a).width;
  g.font = `italic 600 ${sb}px ${SERIF}`;
  const wB = g.measureText(b).width;
  let x = cx - (wA + wB) / 2;
  g.textAlign = "left";
  g.font = `${wa} ${sa}px ${SANS}`;
  g.fillStyle = ca;
  g.fillText(a, x, y);
  x += wA;
  g.font = `italic 600 ${sb}px ${SERIF}`;
  g.fillStyle = cb;
  g.fillText(b, x, y);
}

const rise = (f: number, a: number) => (1 - ease.out(inv(a, a + 14, f))) * 26;

export function drawFormatScreen(g: CanvasRenderingContext2D, f: number) {
  const { w, h } = FORMAT_PX;
  const cx = w / 2;
  g.save();
  g.scale(2, 2);
  drawScreen(g, filmFrame(f));
  g.restore();

  const L = FS.laptop.from;
  const dash = 1 - smooth(L + 30, L + 40, f);
  if (dash >= 1) return;
  // brand background: deep space with a soft violet bloom behind the type
  g.globalAlpha = 1 - dash;
  g.fillStyle = "#06040B";
  g.fillRect(0, 0, w, h);
  const glow = g.createRadialGradient(cx, h * 0.5, 0, cx, h * 0.5, w * 0.55);
  glow.addColorStop(0, "rgba(112,39,170,0.32)");
  glow.addColorStop(0.55, "rgba(53,16,93,0.16)");
  glow.addColorStop(1, "rgba(5,3,10,0)");
  g.fillStyle = glow;
  g.fillRect(0, 0, w, h);
  g.globalAlpha = 1;
  g.textBaseline = "alphabetic";

  /* title: 16.0 - 18.0 s */
  const aT = smooth(L + 32, L + 44, f) * (1 - smooth(L + 86, L + 94, f));
  if (aT > 0) {
    const [t1, t2, t3] = FMT.screenTitle;
    g.globalAlpha = aT;
    const y = 640 + rise(f, L + 32);
    g.font = `800 250px ${SANS}`;
    g.textAlign = "center";
    const gr = g.createLinearGradient(0, y - 220, 0, y);
    gr.addColorStop(0, "#FFFFFF");
    gr.addColorStop(1, "#E4D6FF");
    g.fillStyle = gr;
    (g as unknown as { letterSpacing: string }).letterSpacing = "-4px";
    g.fillText(t1, cx, y);
    (g as unknown as { letterSpacing: string }).letterSpacing = "0px";
    mixedLine(g, cx, y + 150 + rise(f, L + 38) * 0.5, t2 + " ", t3, 62, 80, "#D9D1E8", C.lavender);
    g.globalAlpha = 1;
  }

  /* tagline: 18.0 - 19.0 s */
  const aG = smooth(L + 90, L + 100, f) * (1 - smooth(L + 116, L + 124, f));
  if (aG > 0) {
    const [g1, g2] = FMT.screenTagline;
    g.globalAlpha = aG;
    g.textAlign = "center";
    g.font = `500 88px ${SANS}`;
    g.fillStyle = "#EDE8F5";
    g.fillText(g1, cx, 470 + rise(f, L + 90));
    g.font = `italic 600 320px ${SERIF}`;
    const y = 790 + rise(f, L + 94);
    const gr = g.createLinearGradient(cx - 600, 0, cx + 600, 0);
    gr.addColorStop(0, C.lavender);
    gr.addColorStop(0.6, "#B488F5");
    gr.addColorStop(1, C.champagne);
    g.fillStyle = gr;
    g.fillText(g2, cx, y);
    g.globalAlpha = 1;
  }

  /* lockup: 19.1 s on */
  const a0 = L + 122;
  const aL = smooth(a0, a0 + 12, f);
  if (aL > 0) {
    const lk = FMT.lockup;
    g.textAlign = "center";
    g.globalAlpha = aL;
    const wm = img(LOGOS.wordmark.src);
    if (wm) {
      const ww = 860, wh = (ww * LOGOS.wordmark.h) / LOGOS.wordmark.w;
      g.drawImage(wm, cx - ww / 2, 120 + rise(f, a0), ww, wh);
    }
    g.globalAlpha = aL * smooth(a0 + 4, a0 + 16, f);
    mixedLine(g, cx, 560 + rise(f, a0 + 4), lk.line + " ", lk.lineAccent, 54, 66, "#D9D1E8", C.lavender);
    g.globalAlpha = aL * smooth(a0 + 8, a0 + 20, f);
    g.font = `700 160px ${SANS}`;
    g.fillStyle = "#FFFFFF";
    g.fillText(lk.cta, cx, 770 + rise(f, a0 + 8));
    g.globalAlpha = aL * smooth(a0 + 12, a0 + 24, f);
    g.font = `500 62px ${SANS}`;
    g.fillStyle = C.lavender;
    g.fillText(lk.sub, cx, 880 + rise(f, a0 + 12));
    // organiser logos
    g.globalAlpha = aL * smooth(a0 + 16, a0 + 28, f) * 0.95;
    const sp = img(LOGOS.sparc.src), sb = img(LOGOS.shebuilds.src), nm = img(LOGOS.nmims.src);
    const y = 1080;
    const hs = 118, hb = 106, hn = 72;
    const ws = (hs * LOGOS.sparc.w) / LOGOS.sparc.h, wb = (hb * LOGOS.shebuilds.w) / LOGOS.shebuilds.h, wn = (hn * LOGOS.nmims.w) / LOGOS.nmims.h;
    const gap = 46, times = 40;
    const total = ws + gap + times + gap + wb + gap * 1.6 + wn;
    let x = cx - total / 2;
    if (sp) g.drawImage(sp, x, y - hs / 2, ws, hs);
    x += ws + gap;
    g.font = `500 44px ${SANS}`;
    g.fillStyle = "rgba(201,165,255,0.75)";
    g.fillText("×", x + times / 2, y + 15);
    x += times + gap;
    if (sb) g.drawImage(sb, x, y - hb / 2, wb, hb);
    x += wb + gap * 1.6;
    if (nm) g.drawImage(nm, x, y - hn / 2, wn, hn);
    g.globalAlpha = 1;
  }
}
