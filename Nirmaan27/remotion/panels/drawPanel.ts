/**
 * Panel faces (600 x 920 px canvases, redrawn every frame). One design system: label, index, visual, headline,
 * subtitle, hairline footer. Each panel has its own mini animation driven by its local clock `t` (frames).
 * All copy comes from config/nirmaan27.json. The glass, gold edge and depth are added by the 3D panel itself.
 */
import { C, LOGOS, PANELS, rgba, SANS, SERIF } from "../src/config/cfg";
import { clamp, ease, hash, inv, lerp, smooth, tween } from "../src/lib/anim";
import { img } from "../src/lib/fonts";
import { roundRect } from "../components/screenUI";

export const PANEL_PX = { w: 600, h: 920 };
type P = (typeof PANELS)[number];
const VIS = { x: 40, y: 130, w: 520, h: 430 };

function chrome(g: CanvasRenderingContext2D, p: P, i: number, t: number) {
  const { w } = PANEL_PX;
  g.font = `600 22px ${SANS}`;
  g.fillStyle = C.champagne;
  (g as unknown as { letterSpacing: string }).letterSpacing = "5px";
  g.fillText(p.label, 44, 78);
  (g as unknown as { letterSpacing: string }).letterSpacing = "2px";
  g.font = `500 18px ${SANS}`;
  g.fillStyle = rgba(C.lavender, 0.55);
  g.textAlign = "right";
  g.fillText(`0${i + 1} / 06`, w - 44, 78);
  g.textAlign = "left";
  (g as unknown as { letterSpacing: string }).letterSpacing = "0px";
  // hairline under the label that draws in
  const k = tween(t, 0, 24, ease.out);
  const gr = g.createLinearGradient(44, 0, w - 44, 0);
  gr.addColorStop(0, rgba(C.gold, 0.8));
  gr.addColorStop(1, rgba(C.gold, 0));
  g.fillStyle = gr;
  g.fillRect(44, 98, (w - 88) * k, 1.5);
}

function headline(g: CanvasRenderingContext2D, p: P, t: number) {
  const { w } = PANEL_PX;
  const big = p.id === "prize";
  const size = big ? 104 : p.headline.length > 13 ? 66 : 74;
  g.font = `700 ${size}px ${SANS}`;
  (g as unknown as { letterSpacing: string }).letterSpacing = big ? "-2px" : "-1px";
  const y = big ? 690 : 676;
  if (big) {
    const tw = g.measureText(p.headline).width;
    const gr = g.createLinearGradient(44, y - 90, 44 + tw, y);
    gr.addColorStop(0, "#FFF2D2");
    gr.addColorStop(0.45, C.champagne);
    gr.addColorStop(1, C.gold);
    g.fillStyle = gr;
    g.fillText(p.headline, 44, y);
    // light sweep across the amount
    const sx = lerp(-200, tw + 200, ((t / 70) % 1 + 1) % 1);
    g.save();
    g.globalCompositeOperation = "source-atop";
    const sw = g.createLinearGradient(44 + sx - 80, 0, 44 + sx + 80, 0);
    sw.addColorStop(0, "rgba(255,255,255,0)");
    sw.addColorStop(0.5, "rgba(255,255,255,0.75)");
    sw.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = sw;
    g.fillRect(0, y - 110, w, 130);
    g.restore();
  } else {
    g.fillStyle = C.white;
    g.fillText(p.headline, 44, y);
  }
  (g as unknown as { letterSpacing: string }).letterSpacing = "0px";
  g.font = `500 30px ${SANS}`;
  g.fillStyle = rgba(C.white, 0.78);
  wrap(g, p.subtitle, 44, y + 58, w - 88, 40);
  // footer
  g.fillStyle = rgba(C.lavender, 0.18);
  g.fillRect(44, 846, w - 88, 1);
  g.font = `italic 500 24px ${SERIF}`;
  g.fillStyle = rgba(C.champagne, 0.7);
  g.fillText("Nirmaan ’27", 44, 882);
  g.font = `500 16px ${SANS}`;
  g.fillStyle = rgba(C.lavender, 0.5);
  g.textAlign = "right";
  (g as unknown as { letterSpacing: string }).letterSpacing = "3px";
  g.fillText("BUILD BEYOND BOUNDARIES", w - 44, 880);
  (g as unknown as { letterSpacing: string }).letterSpacing = "0px";
  g.textAlign = "left";
}

function wrap(g: CanvasRenderingContext2D, text: string, x: number, y: number, maxW: number, lh: number) {
  const words = text.split(" ");
  let line = "";
  for (const wd of words) {
    const test = line ? `${line} ${wd}` : wd;
    if (g.measureText(test).width > maxW && line) {
      g.fillText(line, x, y);
      line = wd;
      y += lh;
    } else line = test;
  }
  g.fillText(line, x, y);
}

const glow = (g: CanvasRenderingContext2D, x: number, y: number, r: number, col: string, a: number) => {
  const gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, rgba(col, a));
  gr.addColorStop(1, rgba(col, 0));
  g.fillStyle = gr;
  g.fillRect(x - r, y - r, r * 2, r * 2);
};

/** Four-point star drawn as a path (no font dependency). */
function star(g: CanvasRenderingContext2D, x: number, y: number, r: number, col: string) {
  g.fillStyle = col;
  g.beginPath();
  for (let k = 0; k < 8; k++) {
    const a = (k * Math.PI) / 4 - Math.PI / 2, rr = k % 2 ? r * 0.32 : r;
    g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
  }
  g.closePath();
  g.fill();
}

/* ---------------------------------------------------------------- 1 prize: rays behind the 3D trophy */
function prize(g: CanvasRenderingContext2D, t: number) {
  const cx = 300, cy = 340;
  glow(g, cx, cy, 230, C.gold, 0.32);
  g.save();
  g.translate(cx, cy);
  g.rotate(t * 0.004);
  for (let k = 0; k < 24; k++) {
    g.rotate((Math.PI * 2) / 24);
    const gr = g.createLinearGradient(0, 0, 0, -230);
    gr.addColorStop(0, rgba(C.champagne, 0.22));
    gr.addColorStop(1, rgba(C.champagne, 0));
    g.fillStyle = gr;
    g.beginPath();
    g.moveTo(-3, 0);
    g.lineTo(3, 0);
    g.lineTo(10, -230);
    g.lineTo(-10, -230);
    g.fill();
  }
  g.restore();
  // pedestal ring (the trophy itself is a 3D object in front of the panel)
  g.strokeStyle = rgba(C.gold, 0.5);
  g.lineWidth = 2;
  g.beginPath();
  g.ellipse(cx, 520, 150, 22, 0, 0, Math.PI * 2);
  g.stroke();
  g.strokeStyle = rgba(C.gold, 0.22);
  g.beginPath();
  g.ellipse(cx, 520, 200, 30, 0, 0, Math.PI * 2);
  g.stroke();
}

/* ---------------------------------------------------------------- 2 challenge: workflow with travelling data */
function challenge(g: CanvasRenderingContext2D, t: number, p: P) {
  const flow = (p as { flow?: string[] }).flow ?? [];
  const nodes = [
    { x: 160, y: 190 }, { x: 440, y: 190 }, { x: 440, y: 470 }, { x: 160, y: 470 },
  ];
  const draw = tween(t, 4, 40, ease.inOut);
  for (let i = 0; i < 3; i++) {
    const a = nodes[i], b = nodes[i + 1];
    const k = clamp(draw * 3 - i);
    g.strokeStyle = rgba(C.gold, 0.55);
    g.lineWidth = 3;
    g.beginPath();
    g.moveTo(a.x, a.y);
    g.lineTo(lerp(a.x, b.x, k), lerp(a.y, b.y, k));
    g.stroke();
    // arrow head at the end of each finished connector
    if (k >= 1) {
      const ang = Math.atan2(b.y - a.y, b.x - a.x);
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      g.fillStyle = rgba(C.gold, 0.85);
      g.beginPath();
      g.moveTo(mx + Math.cos(ang) * 10, my + Math.sin(ang) * 10);
      g.lineTo(mx + Math.cos(ang + 2.5) * 10, my + Math.sin(ang + 2.5) * 10);
      g.lineTo(mx + Math.cos(ang - 2.5) * 10, my + Math.sin(ang - 2.5) * 10);
      g.fill();
    }
  }
  // data packets
  for (let d = 0; d < 3; d++) {
    const u = ((t / 50 + d / 3) % 1) * 3;
    const seg = Math.floor(u), s = u - seg;
    if (draw < 1) break;
    const a = nodes[seg], b = nodes[seg + 1];
    const x = lerp(a.x, b.x, ease.inOut(s)), y = lerp(a.y, b.y, ease.inOut(s));
    glow(g, x, y, 26, C.ivory, 0.9);
  }
  nodes.forEach((n, i) => {
    const on = 0.5 + 0.5 * Math.cos(((t / 50) * 3 - i) * Math.PI * 0.66);
    const vis = clamp(draw * 3 - i + 1);
    g.globalAlpha = vis;
    g.fillStyle = "#1D1036";
    g.strokeStyle = i === 1 ? C.champagne : rgba(C.lavender, 0.6 + 0.4 * on);
    g.lineWidth = i === 1 ? 3 : 2;
    roundRect(g, n.x - 112, n.y - 46, 224, 92, 22);
    g.fill();
    g.stroke();
    if (i === 1) glow(g, n.x, n.y, 120, C.gold, 0.18);
    g.font = `600 30px ${SANS}`;
    g.fillStyle = i === 1 ? C.champagne : C.white;
    g.textAlign = "center";
    g.fillText(flow[i] ?? "", n.x, n.y + 11);
    g.textAlign = "left";
    g.globalAlpha = 1;
  });
}

/* ---------------------------------------------------------------- 3 opportunity: document, portfolio, progress */
function opportunity(g: CanvasRenderingContext2D, t: number) {
  // document card
  const a = tween(t, 0, 26);
  g.globalAlpha = a;
  g.save();
  g.translate(70 + (1 - a) * -30, 160);
  g.rotate(-0.06);
  g.fillStyle = "#EDE4F7";
  roundRect(g, 0, 0, 220, 290, 14);
  g.fill();
  g.fillStyle = C.violet;
  g.beginPath();
  g.arc(44, 46, 22, 0, Math.PI * 2);
  g.fill();
  g.fillStyle = "#3B2A55";
  g.fillRect(80, 32, 110, 12);
  g.fillStyle = "#8C7AA8";
  g.fillRect(80, 52, 80, 9);
  for (let i = 0; i < 7; i++) {
    g.fillStyle = i % 3 === 0 ? "#3B2A55" : "#B6A7CC";
    g.fillRect(24, 100 + i * 24, i % 3 === 0 ? 120 : 172 - (i * 13) % 50, i % 3 === 0 ? 10 : 7);
  }
  g.restore();
  // portfolio tiles
  const b = tween(t, 8, 34);
  g.globalAlpha = b;
  for (let i = 0; i < 4; i++) {
    const x = 320 + (i % 2) * 116, y = 170 + Math.floor(i / 2) * 106 + (1 - b) * 30;
    g.fillStyle = i === 1 ? rgba(C.gold, 0.85) : rgba(C.lavender, 0.22 + i * 0.08);
    roundRect(g, x, y, 104, 94, 12);
    g.fill();
  }
  g.globalAlpha = 1;
  // progress chart climbing
  const c = tween(t, 14, 60, ease.inOut);
  const pts = [0, 0.18, 0.12, 0.38, 0.33, 0.62, 0.86].map((v, i, arr) => ({ x: 320 + (i / (arr.length - 1)) * 220, y: 540 - v * 150 }));
  g.strokeStyle = C.champagne;
  g.lineWidth = 4;
  g.lineJoin = "round";
  g.beginPath();
  const n = c * (pts.length - 1);
  pts.forEach((p, i) => {
    if (i > Math.ceil(n)) return;
    const q = i <= n ? p : { x: lerp(pts[i - 1].x, p.x, n - (i - 1)), y: lerp(pts[i - 1].y, p.y, n - (i - 1)) };
    if (i === 0) g.moveTo(q.x, q.y); else g.lineTo(q.x, q.y);
  });
  g.stroke();
  const last = pts[Math.min(pts.length - 1, Math.floor(n))];
  if (c > 0.95) glow(g, last.x, last.y, 30, C.ivory, 0.9);
  // progress bar
  g.fillStyle = rgba(C.white, 0.1);
  roundRect(g, 70, 500, 220, 10, 5);
  g.fill();
  g.fillStyle = C.gold;
  roundRect(g, 70, 500, 220 * c, 10, 5);
  g.fill();
}

/* ---------------------------------------------------------------- 4 team: three builders join a constellation */
function team(g: CanvasRenderingContext2D, t: number) {
  const cx = 300, cy = 345;
  const join = tween(t, 6, 42, ease.inOut);
  const tri = [0, 1, 2].map((k) => ({ x: cx + Math.cos(-Math.PI / 2 + (k * Math.PI * 2) / 3) * 135, y: cy + 15 + Math.sin(-Math.PI / 2 + (k * Math.PI * 2) / 3) * 135 }));
  const start = [{ x: 300, y: 330 }, { x: 640, y: 120 }, { x: -60, y: 560 }];
  const pos = tri.map((p, k) => (k === 0 ? { x: lerp(300, p.x, join), y: lerp(330, p.y, join) } : { x: lerp(start[k].x, p.x, join), y: lerp(start[k].y, p.y, join) }));
  // constellation lines
  const lines = smooth(0.7, 1, join);
  g.strokeStyle = rgba(C.champagne, 0.6 * lines);
  g.lineWidth = 2;
  g.beginPath();
  pos.forEach((p, k) => (k === 0 ? g.moveTo(p.x, p.y) : g.lineTo(p.x, p.y)));
  g.closePath();
  g.stroke();
  // faint stars
  for (let i = 0; i < 26; i++) {
    const x = 60 + hash(i * 3.7) * 480, y = 150 + hash(i * 9.1) * 400;
    g.fillStyle = rgba(C.white, 0.15 + 0.25 * (0.5 + 0.5 * Math.sin(t / 9 + i)));
    g.fillRect(x, y, 2, 2);
  }
  pos.forEach((p, k) => {
    glow(g, p.x, p.y, 80, k === 0 ? C.gold : C.violet, 0.35);
    g.fillStyle = "#1D1036";
    g.strokeStyle = k === 0 ? C.champagne : C.lavender;
    g.lineWidth = 3;
    g.beginPath();
    g.arc(p.x, p.y, 50, 0, Math.PI * 2);
    g.fill();
    g.stroke();
    // person glyph
    g.fillStyle = k === 0 ? C.champagne : C.lavender;
    g.beginPath();
    g.arc(p.x, p.y - 12, 13, 0, Math.PI * 2);
    g.fill();
    g.beginPath();
    g.arc(p.x, p.y + 30, 24, Math.PI, 0);
    g.fill();
  });
}

/* ---------------------------------------------------------------- 5 invitation: campuses across India (real coordinates, no border) */
const CITIES: [string, number, number][] = [
  ["Mumbai", 19.08, 72.88], ["Delhi", 28.61, 77.21], ["Bengaluru", 12.97, 77.59], ["Chennai", 13.08, 80.27], ["Kolkata", 22.57, 88.36],
  ["Hyderabad", 17.39, 78.49], ["Pune", 18.52, 73.86], ["Ahmedabad", 23.02, 72.57], ["Jaipur", 26.91, 75.79], ["Lucknow", 26.85, 80.95],
  ["Bhopal", 23.26, 77.41], ["Chandigarh", 30.73, 76.78], ["Guwahati", 26.14, 91.74], ["Bhubaneswar", 20.3, 85.82], ["Kochi", 9.93, 76.27],
  ["Indore", 22.72, 75.86], ["Nagpur", 21.15, 79.09], ["Patna", 25.59, 85.14], ["Coimbatore", 11.02, 76.96], ["Visakhapatnam", 17.69, 83.22],
  ["Dehradun", 30.32, 78.03], ["Srinagar", 34.08, 74.8], ["Thiruvananthapuram", 8.52, 76.94], ["Ranchi", 23.34, 85.31], ["Raipur", 21.25, 81.63],
  ["Goa", 15.49, 73.83], ["Surat", 21.17, 72.83], ["Varanasi", 25.32, 82.97], ["Amritsar", 31.63, 74.87], ["Mangaluru", 12.91, 74.86],
  ["Madurai", 9.93, 78.12], ["Vijayawada", 16.51, 80.65], ["Shillong", 25.58, 91.89], ["Jodhpur", 26.24, 73.02], ["Kanpur", 26.45, 80.33],
];
function invitation(g: CanvasRenderingContext2D, t: number) {
  // equirectangular projection of lat/lon into the visual box
  const lonA = 68, lonB = 97.5, latA = 7, latB = 35.5;
  const sc = Math.min(VIS.w / (lonB - lonA), (VIS.h + 20) / (latB - latA));
  const ox = VIS.x + (VIS.w - (lonB - lonA) * sc) / 2;
  const proj = (lat: number, lon: number) => ({ x: ox + (lon - lonA) * sc, y: VIS.y + (latB - lat) * sc });
  const hub = proj(CITIES[0][1], CITIES[0][2]);
  CITIES.forEach(([, la, lo], i) => {
    if (i === 0) return;
    const p = proj(la, lo);
    const k = tween(t, 4 + (i % 12) * 2, 30 + (i % 12) * 2, ease.inOut);
    g.strokeStyle = rgba(C.lavender, 0.16);
    g.lineWidth = 1.2;
    g.beginPath();
    g.moveTo(p.x, p.y);
    const qx = (p.x + hub.x) / 2 + (hub.y - p.y) * 0.15, qy = (p.y + hub.y) / 2 - Math.abs(hub.x - p.x) * 0.12;
    g.quadraticCurveTo(qx, qy, lerp(p.x, hub.x, k), lerp(p.y, hub.y, k));
    g.stroke();
    // pulse travelling to the host city
    const s = ((t / 45 + hash(i)) % 1);
    if (k >= 1) {
      const u = ease.inOut(s);
      const x = (1 - u) * (1 - u) * p.x + 2 * (1 - u) * u * qx + u * u * hub.x;
      const y = (1 - u) * (1 - u) * p.y + 2 * (1 - u) * u * qy + u * u * hub.y;
      glow(g, x, y, 9, C.champagne, 0.85);
    }
  });
  CITIES.forEach(([, la, lo], i) => {
    const p = proj(la, lo);
    const a = tween(t, (i % 12) * 2, 10 + (i % 12) * 2);
    g.fillStyle = rgba(i === 0 ? C.champagne : C.lavender, a * (i === 0 ? 1 : 0.85));
    g.beginPath();
    g.arc(p.x, p.y, i === 0 ? 7 : 4, 0, Math.PI * 2);
    g.fill();
  });
  glow(g, hub.x, hub.y, 50 + 8 * Math.sin(t / 8), C.gold, 0.55);
  g.font = `600 22px ${SANS}`;
  g.fillStyle = C.champagne;
  g.fillText("Mumbai", hub.x - 100, hub.y + 6);
}

/* ---------------------------------------------------------------- 6 rewards: illustrative merch + badge */
function rewards(g: CanvasRenderingContext2D, t: number, p: P) {
  const a = tween(t, 0, 30, ease.out);
  // tee (generic, unbranded)
  g.save();
  g.translate(170, 270 + (1 - a) * 30);
  g.rotate(-0.08 + Math.sin(t / 30) * 0.02);
  g.fillStyle = "#24173B";
  g.strokeStyle = rgba(C.lavender, 0.7);
  g.lineWidth = 2;
  g.beginPath();
  g.moveTo(-40, -90); g.quadraticCurveTo(0, -70, 40, -90); g.lineTo(100, -60); g.lineTo(80, -10); g.lineTo(60, -22);
  g.lineTo(60, 100); g.lineTo(-60, 100); g.lineTo(-60, -22); g.lineTo(-80, -10); g.lineTo(-100, -60); g.closePath();
  g.fill(); g.stroke();
  g.fillStyle = rgba(C.champagne, 0.9);
  g.font = `italic 600 30px ${SERIF}`;
  g.textAlign = "center";
  g.fillText("build.", 0, 20);
  g.restore();
  // stickers + notebook
  const b = tween(t, 6, 36, ease.out);
  g.globalAlpha = b;
  [[400, 200, 40, C.gold], [470, 280, 30, C.lavender], [390, 300, 26, C.violet]].forEach(([x, y, r, c], k) => {
    g.fillStyle = c as string;
    g.beginPath();
    g.arc(x as number, (y as number) + (1 - b) * 20, r as number, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#1D1036";
    g.font = `700 ${k === 0 ? 30 : 22}px ${SANS}`;
    g.textAlign = "center";
    if (k === 0) star(g, x as number, (y as number) + (1 - b) * 20, 20, "#1D1036");
    else g.fillText(["", "{ }", "AI"][k], x as number, (y as number) + (1 - b) * 20 + 8);
  });
  g.textAlign = "left";
  g.fillStyle = "#EDE4F7";
  roundRect(g, 340, 350, 170, 100, 10);
  g.fill();
  g.fillStyle = C.gold;
  g.fillRect(340, 350, 14, 100);
  g.globalAlpha = 1;
  // "from" logos (identifying who provides the swag)
  const ln = img(LOGOS.notion.src), lu = img(LOGOS.unstop.src);
  const c = tween(t, 12, 40);
  g.globalAlpha = c * 0.92;
  if (ln) g.drawImage(ln, 70, 395, 150, (150 * ln.height) / ln.width);
  if (lu) g.drawImage(lu, 70, 452, 132, (132 * lu.height) / lu.width);
  g.globalAlpha = 1;
  // badge
  const badge = (p as { badge?: string }).badge ?? "";
  const d = tween(t, 20, 46, ease.out);
  g.globalAlpha = d;
  g.font = `600 21px ${SANS}`;
  const bw = g.measureText(badge).width + 64;
  const bx = 300 - bw / 2, by = 518;
  g.fillStyle = rgba(C.gold, 0.14);
  g.strokeStyle = C.champagne;
  g.lineWidth = 2;
  roundRect(g, bx, by, bw, 46, 23);
  g.fill();
  g.stroke();
  star(g, bx + 27, by + 23, 11, C.champagne);
  g.fillStyle = C.ivory;
  g.fillText(badge, bx + 44, by + 30);
  g.globalAlpha = 1;
}

export function drawPanel(g: CanvasRenderingContext2D, i: number, t: number) {
  const p = PANELS[i];
  g.clearRect(0, 0, PANEL_PX.w, PANEL_PX.h);
  chrome(g, p, i, t);
  if (p.id === "prize") prize(g, t);
  if (p.id === "challenge") challenge(g, t, p);
  if (p.id === "opportunity") opportunity(g, t);
  if (p.id === "team") team(g, t);
  if (p.id === "invitation") invitation(g, t);
  if (p.id === "rewards") rewards(g, t, p);
  headline(g, p, t);
  void inv;
}
