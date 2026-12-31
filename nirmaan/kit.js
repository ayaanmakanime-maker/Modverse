// Shared drawing helpers for the Nirmaan reels, lifted from teaser4.html: text, sprites, grid, the site's infinity loop,
// dot-matrix digits, and S9, the countdown poster.
const P = true, W = 1080, H = 1920, CX = W / 2;
const cv = document.getElementById('c'); cv.width = W; cv.height = H;
const main = cv.getContext('2d'); let ctx = main;
const INK = '#0f0a1a', INK2 = '#1b1330', PAPER = '#f4f0fb', BLUE = '#6b3df5', SOFT = '#a58bff', SIGNAL = '#a97bff', MUTED = '#aea6c2', GOLD = '#ffc46b';
const CLASH = '"Clash Display"', GEN = '"General Sans"', MONO = '"JetBrains Mono"';
let A = {};
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = x => 1 - Math.pow(1 - clamp(x), 3);
const io = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const back = x => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const seg = (t, a, b) => clamp((t - a) / (b - a));
function rnd(seed) { let s = (seed * 9301 + 49297) % 233280; return () => (s = (s * 9301 + 49297) % 233280) / 233280; }

let grain = [];
function makeGrain() {
  for (let k = 0; k < 6; k++) {
    const g = document.createElement('canvas'); g.width = W / 2; g.height = H / 2;
    const c = g.getContext('2d'), d = c.createImageData(g.width, g.height); let s = 1234567 + k * 7919;
    for (let i = 0; i < d.data.length; i += 4) { s = (s * 1103515245 + 12345) & 0x7fffffff; const v = (s >> 16) & 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
    c.putImageData(d, 0, 0); grain.push(g);
  }
}
function grainOver(t, a = .1, mode = 'overlay') { ctx.save(); ctx.globalAlpha = a; ctx.globalCompositeOperation = mode; ctx.imageSmoothingEnabled = false; ctx.drawImage(grain[Math.floor(t * 24) % 6], 0, 0, W, H); ctx.restore(); }
function bg(c) { ctx.fillStyle = c; ctx.fillRect(0, 0, W, H); }
function font(o) { ctx.font = `${o.w || 500} ${o.size}px ${o.f || GEN}, Inter, sans-serif`; ctx.letterSpacing = `${o.ls || 0}px`; ctx.wordSpacing = `${o.ws || 0}px`; }
function measure(s, o) { ctx.save(); font(o); const w = ctx.measureText(s).width; ctx.restore(); return w; }
const SPR = new Map();
function sprite(key, w, h, draw) { let c = SPR.get(key); if (!c) { if (SPR.size > 400) SPR.clear(); c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); const keep = ctx; ctx = c.getContext('2d'); draw(); ctx = keep; SPR.set(key, c); } return c; }
function text(s, x, y, o) {
  if (o.a != null && o.a <= 0) return;
  if (o.blur > .2) {
    const b = Math.round(o.blur * 2) / 2 || .5, q = { ...o, blur: 0, a: null, al: 'left', sx: 1 }, tw = measure(s, q), pad = 20 + b * 3, sx = o.sx || 1;
    const raw = sprite('r' + s + o.size + o.f + o.w + o.c + o.ls, tw + 2 * pad, o.size * 1.5 + 2 * pad, () => text(s, pad, pad + o.size * 1.05, q));
    const c = sprite('b' + b + s + o.size + o.f + o.w + o.c + o.ls, raw.width, raw.height, () => { ctx.filter = `blur(${b}px)`; ctx.drawImage(raw, 0, 0); });
    const ax = o.al === 'right' ? tw : o.al === 'center' ? tw / 2 : 0; ctx.save(); if (o.a != null) ctx.globalAlpha *= o.a; ctx.drawImage(c, x - (ax + pad) * sx, y - pad - o.size * 1.05, c.width * sx, c.height); ctx.restore(); return;
  }
  ctx.save(); font(o); ctx.fillStyle = o.c || '#fff'; ctx.textAlign = o.al || 'left'; ctx.textBaseline = o.base || 'alphabetic';
  if (o.a != null) ctx.globalAlpha *= o.a; if (o.blur > .2) ctx.filter = `blur(${o.blur}px)`;
  ctx.translate(x, y); if (o.sx || o.sy) ctx.scale(o.sx || 1, o.sy || 1);
  if (o.stroke) { ctx.lineWidth = o.stroke; ctx.strokeStyle = o.sc || '#fff'; ctx.lineJoin = 'round'; ctx.strokeText(s, 0, 0); if (o.outline) { ctx.restore(); return; } }
  ctx.fillText(s, 0, 0); ctx.restore();
}
function rr(x, y, w, h, r, fill, stroke, lw = 1.5) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.stroke(); } }
function grid(minor = 24, major = 120, a = 1, ox = 0, oy = 0, x0 = 0, y0 = 0, x1 = W, y1 = H) {   // the site's blueprint grid
  ctx.save(); ctx.lineWidth = 1;
  for (const [st, col] of [[minor, `rgba(124,82,255,${.085 * a})`], [major, `rgba(124,82,255,${.2 * a})`]]) {
    ctx.strokeStyle = col; ctx.beginPath();
    for (let x = Math.floor((x0 - ox) / st) * st + ox; x <= x1; x += st) { ctx.moveTo(x + .5, y0); ctx.lineTo(x + .5, y1); }
    for (let y = Math.floor((y0 - oy) / st) * st + oy; y <= y1; y += st) { ctx.moveTo(x0, y + .5); ctx.lineTo(x1, y + .5); }
    ctx.stroke();
  }
  ctx.restore();
}
function vignette(a) { const g = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * .4, W / 2, H / 2, Math.max(W, H) * .72); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(5,2,14,${a})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
const GLY = '#%0@&7$*+/=<>[]';
function scramble(s, t, dur) { // decode effect: characters settle left to right
  const r = rnd(Math.floor(t * 30) + 5), n = Math.floor(clamp(t / dur) * s.length + .001);
  return s.split('').map((c, i) => i < n || c === ' ' ? c : (i < n + 7 ? GLY[Math.floor(r() * GLY.length)] : '')).join('');
}

// ---------- the site's infinity loop, as a slowly turning wireframe tube ----------
function infinity(cx, cy, R, t, o = {}) {
  const nu = o.icon ? 30 : 56, nv = o.icon ? 7 : 8, tube = R * .2, yaw = -.32 + Math.sin(t * .8) * .16, pit = .34 + Math.sin(t * .6 + 1) * .08, roll = -.16;
  const pt = u => { const d = 1 + Math.sin(u) ** 2; return [R * Math.cos(u) / d * 1.12, R * 1.12 * Math.sin(u) * Math.cos(u) / d * 1.15, R * .2 * Math.sin(u)]; };
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const nrm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
  const rot = ([x, y, z]) => { let X = x * Math.cos(yaw) + z * Math.sin(yaw), Z = -x * Math.sin(yaw) + z * Math.cos(yaw), Y = y * Math.cos(pit) - Z * Math.sin(pit); Z = y * Math.sin(pit) + Z * Math.cos(pit); const x2 = X * Math.cos(roll) - Y * Math.sin(roll), y2 = X * Math.sin(roll) + Y * Math.cos(roll), k = R * 4 / (R * 4 - Z); return [cx + x2 * k, cy + y2 * k, Z]; };
  const ring = []; for (let i = 0; i <= nu; i++) { const u = i / nu * Math.PI * 2, p = pt(u), q = pt(u + .01), T = nrm([q[0] - p[0], q[1] - p[1], q[2] - p[2]]), N = nrm(cross(T, [0, 0, 1])), B = cross(T, N); const row = []; for (let j = 0; j < nv; j++) { const a = j / nv * Math.PI * 2; row.push(rot([0, 1, 2].map(k => p[k] + tube * (Math.cos(a) * N[k] + Math.sin(a) * B[k])))); } ring.push(row); }
  const quads = [], lim = nu * (o.reveal == null ? 1 : o.reveal);
  for (let i = 0; i < nu && i < lim; i++) for (let j = 0; j < nv; j++) { const q = [ring[i][j], ring[i + 1][j], ring[i + 1][(j + 1) % nv], ring[i][(j + 1) % nv]]; quads.push([(q[0][2] + q[1][2] + q[2][2] + q[3][2]) / 4, i, q]); }
  quads.sort((a, b) => a[0] - b[0]); ctx.save(); ctx.globalAlpha *= o.a == null ? 1 : o.a; ctx.lineJoin = 'round';
  const head = (t * 9) % nu;
  for (const [z, i, q] of quads) {
    const d = clamp((z / R + .5) / 1), dist = Math.min(Math.abs(i - head), nu - Math.abs(i - head)), glow = Math.max(0, 1 - dist / 5) * (o.glow == null ? 1 : o.glow);
    ctx.beginPath(); q.forEach((p, k) => k ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath();
    if (o.icon) { ctx.fillStyle = `rgb(${88 + 50 * d + 40 * glow},${48 + 52 * d + 50 * glow},${214 + 34 * d})`; ctx.fill(); ctx.strokeStyle = `rgba(232,222,255,${.45 + .4 * d})`; ctx.lineWidth = o.lw; ctx.stroke(); continue; }
    ctx.fillStyle = o.paper ? 'rgba(107,61,245,.035)' : `rgba(${60 + 50 * d + 40 * glow},${34 + 26 * d + 30 * glow},${150 + 70 * d},${.16 + .1 * d + .2 * glow})`; ctx.fill();
    ctx.strokeStyle = o.paper ? `rgba(90,43,214,${.1 + .16 * d})` : `rgba(${130 + 60 * glow},${100 + 80 * glow},255,${.18 + .5 * d + .3 * glow})`; ctx.lineWidth = (o.lw || 1.3); ctx.stroke();
  }
  ctx.restore();
}

// ---------- dot-matrix text, as in the site's countdown ----------
const DM = {};
function dots(s, cx, cy, pitch, o = {}) {
  if (!DM[s]) { const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = 400; c.height = 40; g.font = '800 23px "JetBrains Mono"'; g.fillStyle = '#fff'; g.textBaseline = 'alphabetic'; let gx = 2; for (const ch of s) { g.fillText(ch, gx, 28); gx += ch === ' ' ? 8 : 14; } const w = gx + 4, d = g.getImageData(0, 0, w, 40).data, L = []; let y0 = 40, y1 = 0, x0 = w, x1 = 0; for (let y = 0; y < 40; y++) for (let x = 0; x < w; x++) { const v = d[(y * w + x) * 4 + 3] / 255; if (v > .14) { L.push([x, y, v]); y0 = Math.min(y0, y); y1 = Math.max(y1, y); x0 = Math.min(x0, x); x1 = Math.max(x1, x); } } DM[s] = { L, x0: 2, x1: gx - 1, y0, y1 }; }
  const { L, x0, x1, y0, y1 } = DM[s], w = (x1 - x0) * pitch, h = (y1 - y0) * pitch, r = rnd(17);
  ctx.save(); ctx.globalAlpha *= o.a == null ? 1 : o.a;
  for (const [x, y, v] of L) { const k = clamp((o.on == null ? 1 : o.on) * 1.6 - r() * .6); if (k <= 0) continue; ctx.fillStyle = o.c || '#f4f0fb'; ctx.beginPath(); ctx.arc(cx - w / 2 + (x - x0) * pitch, cy - h / 2 + (y - y0) * pitch, pitch * .47 * Math.sqrt(v) * k, 0, 7); ctx.fill(); }
  ctx.restore(); return { w, h };
}

function name(cx, y, size, t, a = 1) { // NIRMAAN in paper white, '27 in signal purple, like the site's hero
  const s = scramble("NIRMAAN ’27", t, .34), A1 = s.slice(0, 7), B1 = s.slice(8), o = { size, w: 600, f: CLASH, ls: -size * .012 }, w1 = measure('NIRMAAN ', o), w2 = measure('’27', o), x = cx - (w1 + w2) / 2;
  text(A1, x, y, { ...o, c: PAPER, a }); text(B1, x + w1, y, { ...o, c: SIGNAL, a });
}
function chip(s, x, y, f, a, hot) { const o = { size: 25 * f, w: 500 }, w = measure(s, o) + 48 * f; if (a > 0) { ctx.save(); ctx.globalAlpha = a; rr(x, y, w, 56 * f, 28 * f, hot ? SIGNAL : 'rgba(27,19,48,.85)', hot ? null : 'rgba(165,139,255,.45)', 1.5); text(s, x + 24 * f, y + 37 * f, { ...o, c: hot ? INK : PAPER }); ctx.restore(); } return w; }
function S9(t, left = 2) {            // left = days shown when the roll stops
  bg(INK); const T9 = .91, m = io((t - T9) / .5);                          // 0 = title alone, 1 = launch card
  grid(P ? 27 : 24, P ? 135 : 120, 1); infinity(W / 2, lerp(H / 2, P ? 900 : 560, m), P ? 560 : 830, t + .4, { reveal: ease(t / .9), a: lerp(.95, .55, m), lw: 1.5 }); vignette(.55);
  const k = i => ease((t - T9 - .22 - i * .09) / .36), up = i => (1 - k(i)) * 24;
  const tt = t - T9 - .42;                                       // countdown rolls 9 → left
  const d = Math.max(left, 9 - Math.floor(clamp(tt / .62) * (9 - left + .001))), label = d + (d === 1 ? ' DAY' : ' DAYS');
  if (P) {
    name(W / 2, lerp(H / 2 + 45, 800, m), lerp(150, 158, m), t);
    logos(W / 2, 270, 1.12, k(0)); const w = 500, h = w * A.wm.height / A.wm.width; ctx.save(); ctx.globalAlpha = k(1); ctx.drawImage(A.wm, W / 2 - w / 2, 470 + up(1), w, h); ctx.restore();
    text('AI & WORKFLOW AUTOMATION HACKATHON', W / 2, 880 + up(2), { size: 34, f: MONO, w: 500, al: 'center', c: MUTED, a: k(2) });
    text('LAUNCHING IN', W / 2, 1060 + up(3), { size: 40, f: MONO, w: 600, al: 'center', c: GOLD, a: k(3), ls: 8 }); if (tt > 0) dots(label, W / 2, 1200, 11.6, { on: ease(tt / .25) });
    text('1 JAN 2027 · 12:00 PM IST', W / 2, 1380 + up(4), { size: 38, f: MONO, w: 600, al: 'center', c: PAPER, a: k(4) });
    chipsRow([['₹20,000 prize pool'], ['Teams of 1–3']], 1450, 1.32, k(5)); chipsRow([['Open to all colleges'], ['Register on Unstop', 1]], 1545, 1.32, k(6));
  } else {
    name(W / 2, lerp(H / 2 + 70, 452, m), lerp(230, 168, m), t);
    logos(W / 2, 62, 1, k(0)); const w = 330, h = w * A.wm.height / A.wm.width; ctx.save(); ctx.globalAlpha = k(1); ctx.drawImage(A.wm, W / 2 - w / 2, 196 + up(1), w, h); ctx.restore();
    text('AI & WORKFLOW AUTOMATION HACKATHON', W / 2, 516 + up(2), { size: 28, f: MONO, w: 500, al: 'center', c: MUTED, a: k(2), ls: 1 });
    text('LAUNCHING IN', W / 2, 610 + up(3), { size: 30, f: MONO, w: 600, al: 'center', c: GOLD, a: k(3), ls: 8 }); if (tt > 0) dots(label, W / 2, 728, 10.6, { on: ease(tt / .25) });
    text('1 JAN 2027 · 12:00 PM IST', W / 2, 890 + up(4), { size: 30, f: MONO, w: 600, al: 'center', c: PAPER, a: k(4), ls: 1 });
    chipsRow([['₹20,000 prize pool'], ['Teams of 1–3'], ['Open to all colleges'], ['Register on Unstop', 1]], 938, 1.08, k(5));
  }
  grainOver(t, .05, 'screen');
}
function chipsRow(list, y, f, a) { const g = 18 * f, ws = list.map(([s]) => measure(s, { size: 25 * f, w: 500 }) + 48 * f); let x = W / 2 - (ws.reduce((p, q) => p + q, 0) + g * (list.length - 1)) / 2; list.forEach(([s, hot], i) => { chip(s, x, y + (1 - a) * 24, f, a, hot); x += ws[i] + g; }); }
function logos(cx, y, f, a) { // NMIMS lockup from the poster, SPARC and SheBuilds from the site
  const nh = 62 * f, nw = nh * A.nmims.width / A.nmims.height, sh = 96 * f, sw = sh * A.sparc.width / A.sparc.height, bh = 88 * f, bw = bh * A.she.width / A.she.height, g = 58 * f, tot = nw + sw + bw + 2 * g; let x = cx - tot / 2; ctx.save(); ctx.globalAlpha = a; ctx.drawImage(A.nmims, x, y + (sh - nh) / 2 - 4 * f, nw, nh); x += nw + g; ctx.drawImage(A.sparc, x, y, sw, sh); x += sw + g; ctx.drawImage(A.she, x, y + 2, bw, bh); ctx.restore();
}

// ---------- small tools ----------
const outq = (x, p = 3) => 1 - Math.pow(1 - clamp(x), p), inq = (x, p = 3) => Math.pow(clamp(x), p);
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), css = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
const spring = (x, f = 2.4, d = 5) => x <= 0 ? 0 : 1 - Math.cos(x * f * Math.PI * 2) * Math.exp(-x * d);   // overshoots, then settles on 1
function dot(x, y, r, c = '#fff', glow = 1, gc = [255, 196, 107]) {
  if (r <= 0) return; if (glow > 0) { const g = ctx.createRadialGradient(x, y, r * .5, x, y, r * 5); g.addColorStop(0, css(gc, .55 * glow)); g.addColorStop(.35, css(gc, .16 * glow)); g.addColorStop(1, css(gc, 0)); ctx.fillStyle = g; ctx.fillRect(x - r * 5, y - r * 5, r * 10, r * 10); }
  ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
}
function track(keys, t) { // smooth path through [t, x, y, r] keys
  if (t <= keys[0][0]) return keys[0].slice(1); const n = keys.length; if (t >= keys[n - 1][0]) return keys[n - 1].slice(1);
  let i = 0; while (t > keys[i + 1][0]) i++; const p1 = keys[i], p2 = keys[i + 1], p0 = keys[i - 1] || p1, p3 = keys[i + 2] || p2, h = p2[0] - p1[0], u = (t - p1[0]) / h, u2 = u * u, u3 = u2 * u;
  return [1, 2, 3].map(k => { const m1 = (p2[k] - p0[k]) / ((p2[0] - p0[0]) || 1) * h, m2 = (p3[k] - p1[k]) / ((p3[0] - p1[0]) || 1) * h; return (2 * u3 - 3 * u2 + 1) * p1[k] + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * p2[k] + (u3 - u2) * m2; });
}
function spans(s, cx, o) { const w = measure(s, o), x0 = cx - w / 2; return { w, x0, x1: x0 + w, L: s.split('').map((c, i) => ({ c, x: x0 + measure(s.slice(0, i), o), w: measure(c, o) })) }; }
function letters(S, y, o, fn) { S.L.forEach((l, i) => { if (l.c === ' ') return; const f = fn(i, l); if (!f || f.a === 0) return; ctx.save(); ctx.translate(l.x + l.w / 2 + (f.dx || 0), y + (f.dy || 0)); if (f.rot) ctx.rotate(f.rot); text(l.c, 0, 0, { ...o, al: 'center', a: f.a, c: f.c || o.c, sx: f.sx || 1, sy: f.sy || 1 }); ctx.restore(); }); }
function warm(k = 1) { // night sky with a warm glow above
  bg('#1c0a2e'); const g = ctx.createRadialGradient(CX, -420, 120, CX, -420, 1640); g.addColorStop(0, css([255, 132, 72], k)); g.addColorStop(.25, css([214, 78, 58], .92 * k)); g.addColorStop(.42, css([124, 48, 66], .8 * k)); g.addColorStop(.68, css([66, 26, 72], .6 * k)); g.addColorStop(1, css([28, 10, 46], 0)); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

