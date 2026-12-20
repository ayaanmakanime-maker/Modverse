/** The other locations, painted: office, apartment, bedroom, street, park + the tree, rooftop, chapel, stage, sky/ocean, paper. */
import { stroke, shape, shadeCol, mixCol, rgba, pathOf, smooth, type G, type Pt } from "../draw/brush";
import { painted, poly, grad, hatch, shaft, glow, texturize, mottle, radial, filt, leaf, LEAF, PI } from "../draw/paint";
import { hash, lerp, clamp, rng } from "../utilities/math";

export type RoomOpt = {
  wall: string; floor: string; ceil: string; vp: Pt; back: [number, number, number, number]; // x0,y0,x1,y1 of the back wall
  windows?: [number, number, number, number][]; door?: [number, number, number, number]; doorLight?: string; seed: number; skirting?: string; floorLines?: "boards" | "tiles" | "carpet";
};
/** A one-point-perspective room. Window glass is left transparent so a per-frame sky can show through. */
export function room(g: G, o: RoomOpt) {
  const [x0, y0, x1, y1] = o.back;
  const [vx, vy] = o.vp;
  const ext = (p: Pt, k: number): Pt => [vx + (p[0] - vx) * k, vy + (p[1] - vy) * k];
  const K = 6;
  // ceiling, side walls, floor
  painted(g, [ext([x0, y0], K), ext([x1, y0], K), [x1, y0], [x0, y0]], o.ceil, { line: null, seed: o.seed, mottle: 0.5, grad: 0.3 });
  painted(g, [ext([x0, y0], K), [x0, y0], [x0, y1], ext([x0, y1], K)], shadeCol(o.wall, 0.9), { line: null, seed: o.seed + 1, mottle: 0.6, grad: 0.3 });
  painted(g, [ext([x1, y0], K), [x1, y0], [x1, y1], ext([x1, y1], K)], shadeCol(o.wall, 0.8), { line: null, seed: o.seed + 2, mottle: 0.6, grad: 0.3 });
  painted(g, [[x0, y1], [x1, y1], ext([x1, y1], K), ext([x0, y1], K)], o.floor, { line: null, seed: o.seed + 3, mottle: 0.8, grad: 0 });
  grad(g, 0, y1, 0, 1920, [[0, rgba("#000000", 0.18)], [1, rgba("#000000", 0)]], [0, y1, 1080, 1920 - y1]);
  painted(g, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], o.wall, { line: null, seed: o.seed + 4, mottle: 0.7, grad: 0.2 });
  // corner lines
  for (const p of [[x0, y0], [x1, y0], [x0, y1], [x1, y1]] as Pt[]) stroke(g, [p, ext(p, K)], { w: 2.4, col: rgba("#1B120F", 0.35), seed: o.seed + p[0], boil: 0 });
  stroke(g, [[x0, y1], [x1, y1]], { w: 3, col: rgba("#1B120F", 0.4), seed: o.seed + 9, boil: 0 });
  if (o.skirting) poly(g, [[x0, y1 - 22], [x1, y1 - 22], [x1, y1], [x0, y1]], o.skirting);
  // floor pattern
  g.save();
  pathOf(g, [[x0, y1], [x1, y1], ext([x1, y1], K), ext([x0, y1], K)]); g.clip();
  if (o.floorLines === "boards" || o.floorLines === "tiles") {
    for (let i = -12; i <= 12; i++) {
      const xb = vx + i * 120;
      stroke(g, [[vx + (xb - vx) * ((y1 - vy) / (1920 - vy)), y1], [xb, 1920]], { w: 1.8, col: rgba(shadeCol(o.floor, 0.6), 0.6), seed: o.seed + 50 + i, boil: 0 });
    }
    if (o.floorLines === "tiles") { let y = y1 + 12, d = 14; while (y < 1920) { stroke(g, [[0, y], [1080, y]], { w: 1.6, col: rgba(shadeCol(o.floor, 0.6), 0.5), seed: o.seed + y, boil: 0 }); d *= 1.35; y += d; } }
  }
  g.restore();
  // door
  if (o.door) {
    const [dx0, dy0, dx1, dy1] = o.door;
    poly(g, [[dx0 - 10, dy0 - 10], [dx1 + 10, dy0 - 10], [dx1 + 10, dy1], [dx0 - 10, dy1]], shadeCol(o.wall, 0.75));
    poly(g, [[dx0, dy0], [dx1, dy0], [dx1, dy1], [dx0, dy1]], o.doorLight ?? "#4A3A2E");
  }
  // windows: frame then clear the glass
  for (const [wx0, wy0, wx1, wy1] of o.windows ?? []) {
    poly(g, [[wx0 - 14, wy0 - 14], [wx1 + 14, wy0 - 14], [wx1 + 14, wy1 + 22], [wx0 - 14, wy1 + 22]], shadeCol(o.wall, 0.7));
    g.save();
    g.globalCompositeOperation = "destination-out";
    g.fillStyle = "#000"; g.fillRect(wx0, wy0, wx1 - wx0, wy1 - wy0);
    g.restore();
  }
  texturize(g, 0, 0, 1080, 1920, 0.45);
}
/** Window mullions drawn over the sky (per frame cheap). */
export function mullions(g: G, w: [number, number, number, number], col: string, nx = 2, ny = 2) {
  const [x0, y0, x1, y1] = w;
  for (let i = 1; i < nx; i++) stroke(g, [[lerp(x0, x1, i / nx), y0], [lerp(x0, x1, i / nx), y1]], { w: 7, col, seed: 800 + i, boil: 0 });
  for (let i = 1; i < ny; i++) stroke(g, [[x0, lerp(y0, y1, i / ny)], [x1, lerp(y0, y1, i / ny)]], { w: 7, col, seed: 810 + i, boil: 0 });
  const fr: Pt[] = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
  for (let i = 0; i < 4; i++) stroke(g, [fr[i], fr[(i + 1) % 4]], { w: 6, col, seed: 820 + i, boil: 0 });
}
/** Sky by time of day h (0 night .. 0.5 noon .. 1 night), drawn into a rectangle. */
export function sky(g: G, r: [number, number, number, number], h: number, city = true) {
  const [x0, y0, x1, y1] = r;
  const day = Math.sin(clamp(h) * PI);
  const top = mixCol("#0E1626", "#7FB2DE", day), bot = mixCol("#1E2A3C", h < 0.5 ? "#F4D7A8" : "#F2B27A", day);
  grad(g, 0, y0, 0, y1, [[0, top], [1, bot]], [x0, y0, x1 - x0, y1 - y0]);
  if (city) {
    const r2 = rng(77);
    for (let x = x0; x < x1; x += 30 + r2() * 40) {
      const bh = 60 + r2() * 160;
      poly(g, [[x, y1], [x, y1 - bh], [x + 40 + r2() * 30, y1 - bh], [x + 40 + r2() * 30, y1]], mixCol("#18202C", "#7C8FA6", day * 0.7));
      if (day < 0.5) for (let k = 0; k < 6; k++) { g.fillStyle = rgba("#FFD58A", 0.7 * (1 - day * 2)); g.fillRect(x + 6 + r2() * 28, y1 - bh + 10 + r2() * (bh - 20), 5, 7); }
    }
  }
}

// ---------------------------------------------------------------- props
export function desk(g: G, x: number, y: number, s: number, seed: number, glowA = 0.6) {
  const P = (u: number, v: number): Pt => [x + u * s, y + v * s];
  painted(g, [P(-1.3, 0), P(1.3, 0), P(1.4, 0.12), P(-1.4, 0.12)], "#8A7A66", { line: "#2B231C", lw: 2.6, seed, grad: 0.3 });
  for (const u of [-1.25, 1.2]) painted(g, [P(u, 0.12), P(u + 0.08, 0.12), P(u + 0.08, 1.0), P(u, 1.0)], "#4A4038", { line: "#2B231C", lw: 2, seed: seed + u * 10 });
  // monitor
  painted(g, [P(-0.6, -0.95), P(0.6, -0.95), P(0.6, -0.2), P(-0.6, -0.2)], "#262A30", { line: "#121418", lw: 2.6, seed: seed + 2, grad: 0.2 });
  poly(g, [P(-0.52, -0.88), P(0.52, -0.88), P(0.52, -0.27), P(-0.52, -0.27)], mixCol("#1E2A36", "#A9D0EC", glowA));
  for (let i = 0; i < 6; i++) stroke(g, [P(-0.45, -0.8 + i * 0.09), P(-0.45 + 0.5 + 0.35 * hash(seed + i), -0.8 + i * 0.09)], { w: 2, col: rgba("#E6F2FA", 0.5 * glowA), seed: seed + 10 + i, boil: 0 });
  poly(g, [P(-0.06, -0.2), P(0.06, -0.2), P(0.1, 0), P(-0.1, 0)], "#1A1C20");
  painted(g, [P(-0.45, -0.06), P(0.35, -0.06), P(0.4, 0), P(-0.5, 0)], "#3A3E44", { line: "#16181C", lw: 1.6, seed: seed + 3 });
  // papers and a mug
  painted(g, [P(0.55, -0.05), P(1.1, -0.07), P(1.15, 0), P(0.5, 0)], "#EDE8DC", { line: "#6B6458", lw: 1.6, seed: seed + 4 });
  painted(g, [P(-1.1, -0.2), P(-0.92, -0.2), P(-0.93, 0), P(-1.09, 0)], "#B0262B", { line: "#3A1414", lw: 1.8, seed: seed + 5, round: 0.5 });
}
export function wallClock(g: G, x: number, y: number, r: number, hours: number) {
  painted(g, Array.from({ length: 24 }, (_, i) => [x + Math.cos((i / 24) * 2 * PI) * r, y + Math.sin((i / 24) * 2 * PI) * r] as Pt), "#EDE8DC", { line: "#1B120F", lw: r * 0.09, seed: 9, round: 1, grad: 0.2 });
  for (let i = 0; i < 12; i++) { const a = (i / 12) * 2 * PI; stroke(g, [[x + Math.cos(a) * r * 0.8, y + Math.sin(a) * r * 0.8], [x + Math.cos(a) * r * 0.92, y + Math.sin(a) * r * 0.92]], { w: r * 0.05, col: "#1B120F", seed: 30 + i, boil: 0 }); }
  const ha = (hours / 12) * 2 * PI - PI / 2, ma = (hours % 1) * 2 * PI - PI / 2;
  stroke(g, [[x, y], [x + Math.cos(ha) * r * 0.5, y + Math.sin(ha) * r * 0.5]], { w: r * 0.08, col: "#1B120F", seed: 41, boil: 0 });
  stroke(g, [[x, y], [x + Math.cos(ma) * r * 0.78, y + Math.sin(ma) * r * 0.78]], { w: r * 0.05, col: "#1B120F", seed: 42, boil: 0 });
}
export function sofa(g: G, x: number, y: number, s: number, col: string, seed: number) {
  const P = (u: number, v: number): Pt => [x + u * s, y + v * s];
  painted(g, [P(-1.3, -0.75), P(1.3, -0.75), P(1.35, 0.05), P(-1.35, 0.05)], shadeCol(col, 0.85), { line: "#1B120F", lw: 2.6, seed, grad: 0.4, round: 0.4 });
  painted(g, [P(-1.2, -0.25), P(1.2, -0.25), P(1.22, 0.1), P(-1.22, 0.1)], col, { line: "#1B120F", lw: 2.6, seed: seed + 1, grad: 0.3, round: 0.4 });
  for (const u of [-1.45, 1.2]) painted(g, [P(u, -0.5), P(u + 0.25, -0.5), P(u + 0.25, 0.15), P(u, 0.15)], shadeCol(col, 0.78), { line: "#1B120F", lw: 2.6, seed: seed + 2 + u, round: 0.6 });
}
export function bed(g: G, x: number, y: number, s: number, sheet: string, seed: number) {
  const P = (u: number, v: number): Pt => [x + u * s, y + v * s];
  painted(g, [P(-1.4, -0.95), P(-1.25, -0.95), P(-1.25, 0.2), P(-1.4, 0.2)], "#6B4A32", { line: "#2B1D12", lw: 2.6, seed, grad: 0.3 });
  painted(g, [P(-1.3, -0.25), P(1.3, -0.25), P(1.32, 0.15), P(-1.3, 0.15)], "#EAE3D4", { line: "#4A4036", lw: 2.4, seed: seed + 1, grad: 0.3, round: 0.5 });
  painted(g, [P(-1.22, -0.5), P(-0.6, -0.52), P(-0.58, -0.22), P(-1.22, -0.22)], "#F2EDE2", { line: "#4A4036", lw: 2.4, seed: seed + 2, round: 0.9, grad: 0.3 });
  painted(g, [P(-0.55, -0.32), P(1.32, -0.3), P(1.36, 0.18), P(-0.5, 0.18)], sheet, { line: shadeCol(sheet, 0.4), lw: 2.4, seed: seed + 3, grad: 0.45, round: 0.6 });
  for (let i = 0; i < 4; i++) stroke(g, [P(-0.3 + i * 0.4, -0.28), P(-0.2 + i * 0.42, 0.15)], { w: 1.6, col: rgba(shadeCol(sheet, 0.6), 0.6), seed: seed + 10 + i, boil: 0 });
}
export function phoneProp(g: G, x: number, y: number, s: number, rot: number, lit: number, msg?: string) {
  g.save(); g.translate(x, y); g.rotate(rot);
  painted(g, [[-0.5 * s, -1 * s], [0.5 * s, -1 * s], [0.5 * s, 1 * s], [-0.5 * s, 1 * s]], "#1A1C20", { line: "#0B0C0E", lw: 2, seed: 61, round: 0.3, grad: 0.1 });
  poly(g, [[-0.42 * s, -0.9 * s], [0.42 * s, -0.9 * s], [0.42 * s, 0.9 * s], [-0.42 * s, 0.9 * s]], mixCol("#15181C", "#BFD8EC", lit));
  if (msg && lit > 0.3) {
    const lines = msg.split("\n"), lh = s * 0.15;
    const top = -0.5 * s, bot = top + lines.length * lh + 0.12 * s;
    painted(g, [[-0.37 * s, top], [0.37 * s, top], [0.37 * s, bot], [-0.37 * s, bot]], "#FFFFFF", { line: null, seed: 62, round: 0.3, grad: 0 });
    g.fillStyle = "#1B2A3A"; g.font = `${Math.round(s * 0.115)}px "Lora"`; g.textAlign = "center";
    lines.forEach((l, i) => { g.font = `${i === 0 ? "600 " : ""}${Math.round(s * 0.115)}px "${i === 0 ? "Lora SemiBold" : "Lora"}"`; g.fillText(l, 0, top + 0.1 * s + (i + 0.6) * lh); });
  }
  g.restore();
}

// ---------------------------------------------------------------- exteriors
/** Grass, hills, a path, under a sky; the big tree drawn separately (it animates). */
export function park(g: G, warm = 1) {
  grad(g, 0, 0, 0, 1100, [[0, mixCol("#9FC3E0", "#F2D9A8", 0.2 * warm)], [1, "#F6E7C4"]], [0, 0, 1080, 1200]);
  filt(g, "blur(10px)");
  for (let i = 0; i < 9; i++) { g.fillStyle = rgba("#FFFFFF", 0.6); g.beginPath(); g.ellipse(hash(i) * 1080, 150 + hash(i * 3) * 500, 120 + 80 * hash(i * 7), 30, 0, 0, 2 * PI); g.fill(); }
  filt(g, "none");
  painted(g, [[-50, 1150], [300, 1020], [650, 1080], [1130, 990], [1130, 1300], [-50, 1300]], "#8DAE72", { line: null, seed: 71, mottle: 0.8, grad: 0.2 });
  for (let i = 0; i < 7; i++) { const x = 60 + i * 160 + hash(i) * 60; painted(g, [[x - 60, 1110], [x, 980 - 60 * hash(i * 2)], [x + 60, 1110]], "#6F915C", { line: null, seed: 72 + i, round: 1, grad: 0.3 }); }
  painted(g, [[-50, 1220], [1130, 1180], [1130, 1990], [-50, 1990]], "#7FA35E", { line: null, seed: 73, mottle: 1, grad: 0 });
  painted(g, [[470, 1220], [610, 1220], [900, 1990], [200, 1990]], "#D8C49A", { line: null, seed: 74, mottle: 0.7, grad: 0 });
  for (let i = 0; i < 260; i++) {
    const x = hash(i * 1.3) * 1080, y = 1240 + hash(i * 2.9) * 700;
    if (x > 300 + (y - 1220) * -0.35 && x < 760 + (y - 1220) * 0.38) continue;
    stroke(g, [[x, y], [x + (hash(i) - 0.5) * 10, y - 14 - 14 * hash(i * 5)]], { w: 2, col: rgba(i % 2 ? "#5C7E45" : "#A4C27E", 0.8), seed: i, boil: 0, taper: [0, 0.9] });
  }
  texturize(g, 0, 0, 1080, 1920, 0.5);
}
/** The tree of the film: trunk, branches and clustered leaves. blue: 0..1 spreading from the trunk outwards. */
export function bigTree(g: G, x: number, y: number, s: number, t: number, blue: number, o: { breeze?: number; dim?: number } = {}) {
  const P = (u: number, v: number): Pt => [x + u * s, y + v * s];
  const bz = (o.breeze ?? 1) * Math.sin(t * 1.3);
  // trunk and limbs
  const trunk: Pt[] = [P(-0.16, 0), P(-0.12, -0.5), P(-0.2, -0.95), P(-0.5, -1.3), P(-0.4, -1.36), P(-0.08, -1.08), P(0.05, -1.45), P(0.14, -1.42), P(0.1, -1.05), P(0.45, -1.32), P(0.52, -1.25), P(0.16, -0.9), P(0.12, -0.5), P(0.2, 0)];
  shape(g, trunk, { fill: "#6B4E36", line: "#2B1D12", lw: s * 0.012, seed: 91, round: 0.6, boil: 0.3, shade: { col: "#4A3424", off: [s * 0.05, 0] } });
  for (let i = 0; i < 5; i++) stroke(g, [P(-0.05 + i * 0.03, -0.05), P(-0.03 + i * 0.03, -0.6 - 0.1 * hash(i))], { w: s * 0.004, col: rgba("#2B1D12", 0.5), seed: 92 + i, boil: 0.2 });
  // foliage: clusters of drawn leaves, painted back to front
  const cl: { c: Pt; r: number; d: number }[] = [];
  for (let i = 0; i < 40; i++) {
    const a = -PI / 2 + (hash(i * 3.1) - 0.5) * 2.9, rr = 0.2 + 0.72 * Math.sqrt(hash(i * 5.7));
    const c: Pt = [Math.cos(a) * rr * 1.12, -1.45 + Math.sin(a) * rr * 0.64];
    cl.push({ c, r: 0.15 + 0.1 * hash(i * 9.1), d: Math.hypot(c[0], c[1] + 1.2) });
  }
  cl.sort((a, b) => a.c[1] - b.c[1]);
  const green = "#5E8C4A";
  for (const [k, q] of cl.entries()) {
    const reach = clamp((blue * 1.6 - q.d * 0.9) * 2.2); // trunk outwards
    const col = mixCol(mixCol(green, "#3E7BD6", reach), "#20242C", o.dim ?? 0);
    const sw = bz * 0.012 * (1 + q.d);
    const pts: Pt[] = [];
    for (let j = 0; j < 12; j++) { const a = (j / 12) * 2 * PI; const rr = q.r * (0.85 + 0.3 * hash(k * 13 + j)); pts.push(P(q.c[0] + Math.cos(a) * rr + sw, q.c[1] + Math.sin(a) * rr * 0.8)); }
    shape(g, pts, { fill: col, line: shadeCol(col, 0.45), lw: s * 0.006, seed: 100 + k, round: 1, boil: 0.5, shade: { col: shadeCol(col, 0.7), off: [s * 0.03, s * 0.03] },
      extra: (gg) => {
        for (let j = 0; j < 7; j++) {
          const lp = P(q.c[0] + (hash(k * 7 + j) - 0.5) * q.r * 1.5 + sw, q.c[1] + (hash(k * 11 + j) - 0.6) * q.r);
          stroke(gg, [lp, [lp[0] + s * 0.03, lp[1] - s * 0.02]], { w: s * 0.012, col: rgba(mixCol(col, "#FFFFFF", 0.35), 0.8), seed: k * 20 + j, taper: [0.2, 0.9] });
        }
      } });
  }
}
/** A city street in perspective (flat facades). */
export function street(g: G, h: number) {
  sky(g, [0, 0, 1080, 900], h, false);
  const day = Math.sin(clamp(h) * PI);
  const r = rng(31);
  let x = -40;
  while (x < 1080) {
    const w = 160 + r() * 140, top = 260 + r() * 360;
    const col = mixCol(["#8C6E5A", "#A08A70", "#6E7A82", "#9A7C62"][Math.floor(r() * 4)], "#1C222C", 1 - day);
    painted(g, [[x, 1250], [x, top], [x + w, top], [x + w, 1250]], col, { line: shadeCol(col, 0.5), lw: 2.4, seed: Math.round(x), mottle: 0.6, grad: 0.3 });
    for (let yy = top + 40; yy < 1150; yy += 110) for (let xx = x + 24; xx < x + w - 40; xx += 70) poly(g, [[xx, yy], [xx + 36, yy], [xx + 36, yy + 60], [xx, yy + 60]], day > 0.4 ? mixCol("#BFD3E2", "#6E8AA0", r() * 0.5) : rgba("#FFD58A", 0.4 + 0.5 * r()));
    x += w + 4;
  }
  painted(g, [[-40, 1250], [1120, 1250], [1120, 1990], [-40, 1990]], mixCol("#3A3C40", "#8C8A84", day), { line: null, seed: 33, mottle: 0.8, grad: 0 });
  painted(g, [[-40, 1250], [1120, 1250], [1120, 1340], [-40, 1340]], mixCol("#4A4A48", "#B2ACA0", day), { line: null, seed: 34, grad: 0 });
  for (let i = 0; i < 4; i++) {
    const lx = 120 + i * 300;
    stroke(g, [[lx, 1330], [lx, 820], [lx + 50, 800]], { w: 9, col: "#22262C", seed: 35 + i, boil: 0 });
    if (day < 0.5) glow(g, lx + 50, 815, 160, "#FFD58A", 0.5 * (1 - day * 2));
  }
  texturize(g, 0, 0, 1080, 1920, 0.45);
}
/** Rooftop at sunset: big low sun, city, a ledge. */
export function rooftop(g: G) {
  grad(g, 0, 0, 0, 1300, [[0, "#3E4C7A"], [0.45, "#C77A6A"], [0.75, "#F2B27A"], [1, "#FBE0A8"]], [0, 0, 1080, 1300]);
  glow(g, 560, 1060, 520, "#FFE2A0", 0.8);
  g.fillStyle = "#FFF0C8"; g.beginPath(); g.arc(560, 1060, 120, 0, 2 * PI); g.fill();
  filt(g, "blur(6px)");
  for (let i = 0; i < 6; i++) { g.fillStyle = rgba("#E59A82", 0.6); g.beginPath(); g.ellipse(hash(i * 3) * 1080, 500 + i * 80, 260, 18, 0, 0, 2 * PI); g.fill(); }
  filt(g, "none");
  const r = rng(9);
  for (let x = -20; x < 1080; x += 50 + r() * 60) { const bh = 80 + r() * 300; poly(g, [[x, 1300], [x, 1300 - bh], [x + 60 + r() * 50, 1300 - bh], [x + 60 + r() * 50, 1300]], mixCol("#4A3048", "#7A4A58", r() * 0.5)); }
  painted(g, [[-40, 1300], [1120, 1300], [1120, 1990], [-40, 1990]], "#5A4A4A", { line: null, seed: 41, mottle: 0.8, grad: 0.2 });
  painted(g, [[-40, 1250], [1120, 1250], [1120, 1330], [-40, 1330]], "#7A6260", { line: "#2B1D1D", lw: 3, seed: 42, grad: 0.3 });
  texturize(g, 0, 0, 1080, 1920, 0.45);
}
/** A chapel for the funeral: cool tall windows, pews, an easel with his photo and blue flowers. */
export function chapel(g: G) {
  room(g, { wall: "#B8B4AA", floor: "#6E6458", ceil: "#8A857C", vp: [540, 980], back: [170, 260, 910, 1220], windows: [], seed: 51, floorLines: "tiles" });
  for (const wx of [250, 470, 690]) {
    const pts: Pt[] = [[wx, 1060], [wx, 560]];
    for (let i = 0; i <= 10; i++) pts.push([wx + 70 + Math.cos(PI + (i / 10) * PI) * 70, 560 + Math.sin(PI + (i / 10) * PI) * 70]);
    pts.push([wx + 140, 1060]);
    poly(g, pts, "#D8E4EC");
    stroke(g, pts, { w: 5, col: "#5A5850", seed: wx, boil: 0 });
    stroke(g, [[wx + 70, 500], [wx + 70, 1060]], { w: 4, col: "#5A5850", seed: wx + 1, boil: 0 });
    shaft(g, [[wx, 1060], [wx + 140, 1060], [wx + 260, 1700], [wx - 60, 1700]], "#DCE8F0", 0.22, 30);
  }
  texturize(g, 0, 0, 1080, 1920, 0.4);
}
export function pew(g: G, x0: number, x1: number, y: number, s: number, seed: number) {
  painted(g, [[x0, y - 0.9 * s], [x1, y - 0.9 * s], [x1, y - 0.75 * s], [x0, y - 0.75 * s]], "#4A3424", { line: "#1B120C", lw: 2.4, seed, grad: 0.3 });
  painted(g, [[x0, y - 0.75 * s], [x1, y - 0.75 * s], [x1, y], [x0, y]], "#5E4430", { line: "#1B120C", lw: 2.4, seed: seed + 1, grad: 0.4, mottle: 0.4 });
}
export function photoEasel(g: G, x: number, y: number, s: number, portrait: (g: G, x: number, y: number, w: number, h: number) => void) {
  stroke(g, [[x - 0.5 * s, y + 1.9 * s], [x, y - 0.2 * s], [x + 0.5 * s, y + 1.9 * s]], { w: s * 0.05, col: "#4A3424", seed: 70, boil: 0 });
  painted(g, [[x - 0.55 * s, y - 0.75 * s], [x + 0.55 * s, y - 0.75 * s], [x + 0.55 * s, y + 0.65 * s], [x - 0.55 * s, y + 0.65 * s]], "#2B241E", { line: "#0F0C0A", lw: 3, seed: 71, grad: 0.2 });
  g.save();
  g.beginPath(); g.rect(x - 0.45 * s, y - 0.65 * s, 0.9 * s, 1.2 * s); g.clip();
  portrait(g, x - 0.45 * s, y - 0.65 * s, 0.9 * s, 1.2 * s);
  g.restore();
  // blue flowers below
  for (let i = 0; i < 9; i++) {
    const fx = x + (i - 4) * s * 0.14, fy = y + 0.8 * s + Math.abs(i - 4) * s * 0.03;
    stroke(g, [[fx, fy + 0.5 * s], [fx + (i - 4) * 3, fy]], { w: 3, col: "#4E6B4A", seed: 72 + i, boil: 0 });
    for (let p = 0; p < 5; p++) { const a = (p / 5) * 2 * PI; g.fillStyle = p % 2 ? LEAF.col : "#5B8FE0"; g.beginPath(); g.ellipse(fx + Math.cos(a) * s * 0.04, fy + Math.sin(a) * s * 0.04, s * 0.04, s * 0.025, a, 0, 2 * PI); g.fill(); }
    g.fillStyle = "#F2D78A"; g.beginPath(); g.arc(fx, fy, s * 0.018, 0, 2 * PI); g.fill();
  }
}
/** The stage of a wealth fantasy: dark, gold curtains, spotlight. */
export function stage(g: G) {
  grad(g, 0, 0, 0, 1920, [[0, "#140E0A"], [1, "#2A1A10"]], [0, 0, 1080, 1920]);
  for (const sx of [-1, 1]) {
    const x0 = sx < 0 ? 0 : 1080;
    const pts: Pt[] = [[x0, 0], [x0 + sx * -330, 0], [x0 + sx * -260, 600], [x0 + sx * -300, 1300], [x0 + sx * -200, 1500], [x0, 1500]];
    painted(g, pts, "#8A6A1E", { line: "#2A1A06", lw: 3, seed: 80 + sx, grad: 0.5, mottle: 0.5 });
    for (let i = 0; i < 6; i++) stroke(g, [[x0 + sx * -(40 + i * 45), 0], [x0 + sx * -(30 + i * 40), 1480]], { w: 3, col: rgba("#3A2A08", 0.5), seed: 85 + i, boil: 0.2 });
  }
  painted(g, [[-20, 1480], [1100, 1480], [1100, 1990], [-20, 1990]], "#3A2414", { line: null, seed: 88, mottle: 0.6, grad: 0 });
  texturize(g, 0, 0, 1080, 1920, 0.4);
}
/** Sky and ocean, the "ancient shade of blue". k: 0 sky only .. 1 ocean rising. */
export function skyOcean(g: G, t: number, k: number) {
  grad(g, 0, 0, 0, 1920, [[0, "#1F3E7A"], [0.5, "#3E7BD6"], [1, "#A9C8F2"]], [0, 0, 1080, 1920]);
  // a haze of far cloud, then painted cumulus banks: shaded undersides, lit tops, drifting at their own depths
  filt(g, "blur(18px)");
  for (let i = 0; i < 7; i++) { g.fillStyle = rgba("#DCE8F6", 0.28); g.beginPath(); g.ellipse(((hash(i) * 1500 + t * 10) % 1500) - 200, 260 + hash(i * 5) * 700, 260, 34, 0, 0, 2 * PI); g.fill(); }
  filt(g, "none");
  for (let i = 0; i < 7; i++) {
    const depth = 0.6 + 0.4 * ((i * 0.37) % 1);
    const x = ((hash(i * 3 + 1) * 1800 + i * 520 + t * 26 * depth) % 1800) - 360, y = 260 + i * 200 + hash(i * 9) * 70;
    cloud(g, x, y, 210 * depth, 700 + i * 13);
  }
  texturize(g, 0, 0, 1080, 1920, 0.35);
  if (k > 0) {
    const hz = lerp(1920, 1050, k);
    grad(g, 0, hz, 0, 1920, [[0, "#2F5FB3"], [1, "#122A52"]], [0, hz, 1080, 1920 - hz]);
    for (let i = 0; i < 26; i++) {
      const y = hz + 20 + Math.pow(i / 26, 1.6) * (1920 - hz);
      const ph = t * (0.8 + hash(i)) + i;
      stroke(g, [[-20, y + Math.sin(ph) * 6], [300, y + Math.sin(ph + 1) * 6], [700, y + Math.sin(ph + 2) * 6], [1100, y + Math.sin(ph + 3) * 6]], { w: 2 + i * 0.25, col: rgba("#A9C8F2", 0.35), seed: 900 + i, boil: 0.3 });
    }
    glow(g, 540, hz, 600, "#A9C8F2", 0.35);
  }
}
/** One painted cumulus: a flat, shaded base and lit lobes stacked over it, outlined only where it meets the sky. */
export function cloud(g: G, x: number, y: number, s: number, seed: number) {
  const lobes = 5 + Math.floor(hash(seed) * 3);
  const base: Pt[] = [[x - 1.9 * s, y + 0.25 * s], [x + 1.9 * s, y + 0.25 * s], [x + 1.6 * s, y + 0.55 * s], [x - 1.6 * s, y + 0.55 * s]];
  painted(g, base, "#A9BEDD", { line: null, seed, round: 1, grad: 0.2 });
  for (let i = 0; i < lobes; i++) {
    const u = i / (lobes - 1);
    const lx = x + (u - 0.5) * 3.0 * s, r = s * (0.45 + 0.5 * Math.sin(u * PI)) * (0.8 + 0.3 * hash(seed + i));
    const ly = y + 0.3 * s - r * 0.75;
    const pts: Pt[] = Array.from({ length: 12 }, (_, k) => { const a = (k / 12) * 2 * PI; return [lx + Math.cos(a) * r, ly + Math.sin(a) * r * 0.82] as Pt; });
    painted(g, pts, i % 2 ? "#EEF3FA" : "#E4ECF7", { line: rgba("#7F9CC6", 0.35), lw: 2, seed: seed + 10 + i, round: 1, grad: 0.35 });
  }
  // the shadowed belly over the lobes' feet
  painted(g, [[x - 1.7 * s, y + 0.18 * s], [x + 1.7 * s, y + 0.18 * s], [x + 1.45 * s, y + 0.5 * s], [x - 1.45 * s, y + 0.5 * s]], rgba("#9DB3D6", 0.85), { line: null, seed: seed + 40, round: 1 });
}
/** Cut paper on a dark field. */
export function paperField(g: G) {
  grad(g, 0, 0, 0, 1920, [[0, "#1A1614"], [1, "#2A2220"]], [0, 0, 1080, 1920]);
  texturize(g, 0, 0, 1080, 1920, 0.8);
}
export { painted, poly, grad, hatch, shaft, glow, texturize, mottle, radial, filt, leaf, LEAF, smooth, pathOf };
