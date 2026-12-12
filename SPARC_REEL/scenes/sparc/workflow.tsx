/**
 * Workflow-automation visuals: node cards (trigger -> AI step -> actions -> output), connectors that
 * carry data packets, a self-building report panel, and an approval stamp. The cards are drawn on
 * canvas textures (brand fonts are loaded before the first frame) and placed in 3D space.
 * Canvases are created once per element and redrawn only when what they show changes.
 */
import React, { useMemo } from "react";
import * as THREE from "three";
import { clamp } from "../engine/motion/interp";
import { C } from "./brand";
import { GlowTube, V3, mat, polyPoint } from "./three";

export type Kind = "trigger" | "ai" | "action" | "check" | "output";
export const KIND: Record<Kind, { tag: string; col: string }> = {
  trigger: { tag: "TRIGGER", col: C.magenta },
  ai: { tag: "AI STEP", col: C.neon },
  action: { tag: "ACTION", col: "#9C86FF" },
  check: { tag: "CHECK", col: C.neon },
  output: { tag: "OUTPUT", col: "#D9CCFF" },
};

type G = CanvasRenderingContext2D;

export function roundRect(g: G, x: number, y: number, w: number, h: number, r: number) {
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}

/** Small vector icons, so nothing depends on an emoji font. */
function glyph(g: G, kind: Kind, cx: number, cy: number, s: number) {
  g.save();
  g.translate(cx, cy);
  g.fillStyle = "#0B0718";
  g.strokeStyle = "#0B0718";
  g.lineWidth = s * 0.17;
  g.lineCap = "round";
  g.lineJoin = "round";
  if (kind === "trigger") {
    g.beginPath();
    g.moveTo(s * 0.12, -s * 0.55);
    g.lineTo(-s * 0.32, s * 0.08);
    g.lineTo(-s * 0.02, s * 0.08);
    g.lineTo(-s * 0.12, s * 0.55);
    g.lineTo(s * 0.32, -s * 0.08);
    g.lineTo(s * 0.02, -s * 0.08);
    g.closePath();
    g.fill();
  } else if (kind === "ai") {
    g.beginPath();
    for (let i = 0; i < 8; i++) {
      const a = (i * Math.PI) / 4 - Math.PI / 2;
      const r = i % 2 ? s * 0.16 : s * 0.55;
      g.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    g.closePath();
    g.fill();
  } else if (kind === "check") {
    g.beginPath();
    g.moveTo(-s * 0.32, 0);
    g.lineTo(-s * 0.08, s * 0.26);
    g.lineTo(s * 0.36, -s * 0.28);
    g.stroke();
  } else if (kind === "output") {
    [-0.3, 0, 0.3].forEach((x, i) => {
      const h = s * (0.35 + i * 0.22);
      g.fillRect(x * s - s * 0.1, s * 0.42 - h, s * 0.2, h);
    });
  } else {
    g.beginPath();
    g.moveTo(-s * 0.35, 0);
    g.lineTo(s * 0.3, 0);
    g.moveTo(s * 0.08, -s * 0.26);
    g.lineTo(s * 0.34, 0);
    g.lineTo(s * 0.08, s * 0.26);
    g.stroke();
  }
  g.restore();
}

export type CardOpts = { done?: boolean; lit?: number; tag?: string };

/** One workflow node card, drawn at (x, y) with size w x h (designed at 640 x 240). */
export function drawCard(g: G, x: number, y: number, w: number, h: number, kind: Kind, title: string, sub: string, o: CardOpts = {}) {
  const { done = false, lit = 0, tag } = o;
  const k = h / 240;
  const col = KIND[kind].col;
  g.save();
  if (lit > 0) {
    g.shadowColor = col;
    g.shadowBlur = 42 * k * lit;
  }
  const grd = g.createLinearGradient(x, y, x, y + h);
  grd.addColorStop(0, "#24185E");
  grd.addColorStop(1, "#140C36");
  roundRect(g, x, y, w, h, 26 * k);
  g.fillStyle = grd;
  g.fill();
  g.shadowBlur = 0;
  g.lineWidth = 3 * k;
  g.strokeStyle = lit > 0.05 ? col : "rgba(180,76,255,0.45)";
  g.stroke();
  const cx = x + 64 * k;
  const cy = y + h / 2;
  g.beginPath();
  g.arc(cx, cy, 37 * k, 0, Math.PI * 2);
  g.fillStyle = col;
  g.fill();
  glyph(g, done ? "check" : kind, cx, cy, 46 * k);
  g.textBaseline = "alphabetic";
  g.font = `600 ${22 * k}px 'JetBrains Mono'`;
  g.fillStyle = col;
  g.fillText(tag ?? KIND[kind].tag, x + 124 * k, y + 80 * k);
  g.font = `700 ${40 * k}px 'Space Grotesk'`;
  g.fillStyle = "#F5F3FF";
  g.fillText(title, x + 124 * k, y + 130 * k);
  g.font = `500 ${27 * k}px Manrope`;
  g.fillStyle = "rgba(245,243,255,0.64)";
  g.fillText(sub, x + 124 * k, y + 176 * k);
  if (done) {
    const pw = 96 * k, ph = 40 * k, px = x + w - pw - 22 * k, py = y + 22 * k;
    roundRect(g, px, py, pw, ph, 20 * k);
    g.fillStyle = "rgba(180,76,255,0.25)";
    g.fill();
    g.font = `700 ${21 * k}px 'JetBrains Mono'`;
    g.fillStyle = C.neon;
    g.fillText("DONE", px + 20 * k, py + 28 * k);
  }
  g.restore();
}

/** A canvas + texture created once; `draw` runs only when `key` changes. */
export function useCanvasTex(w: number, h: number, key: string, draw: (g: G) => void) {
  const { c, t } = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    return { c, t };
  }, [w, h]);
  useMemo(() => {
    const g = c.getContext("2d")!;
    g.clearRect(0, 0, w, h);
    draw(g);
    t.needsUpdate = true;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, c]);
  return t;
}

const CW = 700, CH = 300; // card canvas incl. a margin for the glow

/** Card height in world units for a card of width w. */
export const cardH = (w: number) => (w * 240) / 640;

export const FlowCard: React.FC<{ pos: V3; rot?: V3; w?: number; kind: Kind; title: string; sub: string; p?: number; lit?: number; done?: boolean; tag?: string }> = ({
  pos, rot = [0, 0, 0], w = 1.5, kind, title, sub, p = 1, lit = 0, done = false, tag,
}) => {
  const q = Math.round(clamp(lit) * 8) / 8;
  const tex = useCanvasTex(CW, CH, `${kind}|${title}|${sub}|${done}|${q}|${tag}`, (g) => drawCard(g, 30, 30, 640, 240, kind, title, sub, { done, lit: q, tag }));
  const m = useMemo(() => new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, depthWrite: false, side: THREE.DoubleSide }), [tex]);
  m.opacity = clamp(p);
  if (p <= 0.002) return null;
  const W = (w * CW) / 640;
  return (
    <group position={pos} rotation={rot} scale={0.9 + 0.1 * clamp(p)}>
      <mesh material={m}><planeGeometry args={[W, (W * CH) / CW]} /></mesh>
    </group>
  );
};

/** Elbow connector from a (bottom port) to b (top port) for top-to-bottom flows. */
export function elbow(a: V3, b: V3): V3[] {
  const my = (a[1] + b[1]) / 2;
  if (Math.abs(a[0] - b[0]) < 1e-3) return [a, b];
  return [a, [a[0], my, a[2]], [b[0], my, b[2]], b];
}

const PACKET = new THREE.SphereGeometry(1, 14, 10);

/** Glowing connector that draws on with `p` and carries data packets once drawn. */
export const Wire: React.FC<{ pts: V3[]; p: number; f: number; packets?: number; speed?: number; color?: string; packetColor?: string; r?: number }> = ({
  pts, p, f, packets = 2, speed = 0.03, color = C.violet, packetColor = "#FFFFFF", r = 0.008,
}) => {
  const key = JSON.stringify(pts);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const P = useMemo(() => pts, [key]);
  const len = useMemo(() => P.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - P[i][0], q[1] - P[i][1], q[2] - P[i][2]), 0), [P]);
  const pm = useMemo(() => mat.glow(packetColor, 2.4), [packetColor]);
  const halo = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon).multiplyScalar(1.4), transparent: true, opacity: 0.28, toneMapped: false, depthWrite: false }), []);
  const show = clamp((p - 0.98) / 0.02);
  return (
    <group>
      <GlowTube pts={P} p={p} r={r} color={color} k={1.5} />
      {show > 0 &&
        Array.from({ length: packets }, (_, i) => {
          const u = (((f * speed) / Math.max(len, 0.1) + i / packets) % 1 + 1) % 1;
          const at = polyPoint(P, u);
          return (
            <group key={i} position={at}>
              <mesh geometry={PACKET} material={pm} scale={0.026} />
              <mesh geometry={PACKET} material={halo} scale={0.06} />
            </group>
          );
        })}
    </group>
  );
};

/* ----------------------------- a whole workflow ----------------------------- */

export type Node = { id: string; x: number; y: number; kind: Kind; title: string; sub: string; w?: number; tag?: string };
export type Flow = { nodes: Node[]; edges: [string, string][] };

/** Cards appear in order (each `stagger` frames after `at`), wires draw between them, a node lights
 * up when the first packet reaches it and stays softly lit. */
export const Workflow: React.FC<{ flow: Flow; f: number; at?: number; stagger?: number; origin?: V3; speed?: number; built?: boolean; packets?: number; doneAll?: boolean }> = ({
  flow, f, at = 0, stagger = 5, origin = [0, 0, 0], speed = 0.03, built = false, packets = 2, doneAll = false,
}) => {
  const order = Object.fromEntries(flow.nodes.map((n, i) => [n.id, i]));
  const byId = Object.fromEntries(flow.nodes.map((n) => [n.id, n]));
  const appear = (i: number) => (built ? 1 : clamp((f - at - i * stagger) / 8));
  const o = origin;
  return (
    <group position={o}>
      {flow.edges.map(([a, b]) => {
        const A = byId[a], B = byId[b];
        const ha = cardH(A.w ?? 1.5) / 2, hb = cardH(B.w ?? 1.5) / 2;
        const pts = elbow([A.x, A.y - ha, 0], [B.x, B.y + hb, 0]);
        const t0 = at + order[b] * stagger - 4;
        const p = built ? 1 : clamp((f - t0) / 8);
        return <Wire key={`${a}-${b}`} pts={pts} p={p} f={f} speed={speed} packets={packets} />;
      })}
      {flow.nodes.map((n, i) => {
        const t = at + i * stagger;
        const flash = built ? 0.45 : clamp((f - t - 6) / 4) * (0.45 + 0.55 * clamp(1 - (f - t - 10) / 14));
        return (
          <FlowCard key={n.id} pos={[n.x, n.y, 0]} w={n.w ?? 1.5} kind={n.kind} title={n.title} sub={n.sub} tag={n.tag} p={appear(i)} lit={flash} done={doneAll && n.kind !== "trigger"} />
        );
      })}
    </group>
  );
};

/** The hero workflow: a sign-up form handled end to end. */
export const MAIN_FLOW: Flow = {
  nodes: [
    { id: "t", x: 0, y: 3.0, kind: "trigger", title: "New form response", sub: "sign-up form · new entry" },
    { id: "a", x: 0, y: 2.15, kind: "ai", title: "Classify request", sub: "AI reads intent + priority" },
    { id: "s", x: -0.84, y: 1.27, kind: "action", title: "Update sheet", sub: "row added automatically" },
    { id: "n", x: 0.84, y: 1.27, kind: "action", title: "Notify team", sub: "message sent instantly" },
    { id: "r", x: 0, y: 0.4, kind: "output", title: "Weekly report", sub: "generated and shared" },
  ],
  edges: [["t", "a"], ["a", "s"], ["a", "n"], ["s", "r"], ["n", "r"]],
};

/** Other everyday workflows, for the depth of the "any scale" shots. */
export const MORE_FLOWS: Flow[] = [
  {
    nodes: [
      { id: "t", x: 0, y: 3.0, kind: "trigger", title: "Invoice received", sub: "email attachment" },
      { id: "a", x: 0, y: 2.15, kind: "ai", title: "Extract fields", sub: "vendor · amount · date" },
      { id: "c", x: 0, y: 1.27, kind: "check", title: "Approve", sub: "rules matched" },
      { id: "r", x: 0, y: 0.4, kind: "action", title: "Schedule payment", sub: "queued for finance" },
    ],
    edges: [["t", "a"], ["a", "c"], ["c", "r"]],
  },
  {
    nodes: [
      { id: "t", x: 0, y: 3.0, kind: "trigger", title: "Ticket opened", sub: "help desk" },
      { id: "a", x: 0, y: 2.15, kind: "ai", title: "Triage", sub: "category + urgency" },
      { id: "c", x: 0, y: 1.27, kind: "action", title: "Assign owner", sub: "routed to the right team" },
      { id: "r", x: 0, y: 0.4, kind: "output", title: "Status update", sub: "requester informed" },
    ],
    edges: [["t", "a"], ["a", "c"], ["c", "r"]],
  },
  {
    nodes: [
      { id: "t", x: 0, y: 3.0, kind: "trigger", title: "Meeting ended", sub: "recording saved" },
      { id: "a", x: 0, y: 2.15, kind: "ai", title: "Summarise notes", sub: "decisions + owners" },
      { id: "c", x: 0, y: 1.27, kind: "action", title: "Create tasks", sub: "added to the board" },
      { id: "r", x: 0, y: 0.4, kind: "action", title: "Email action items", sub: "sent to attendees" },
    ],
    edges: [["t", "a"], ["a", "c"], ["c", "r"]],
  },
];

/* ------------------------------ report panel ------------------------------ */

/** Dashboard that builds itself: bars grow, a trend line draws, the "shared" tick lands. p 0..1. */
export function drawReport(g: G, w: number, h: number, p: number) {
  const k = w / 1100;
  roundRect(g, 8, 8, w - 16, h - 16, 30 * k);
  const grd = g.createLinearGradient(0, 0, 0, h);
  grd.addColorStop(0, "#1F1552");
  grd.addColorStop(1, "#110A2E");
  g.fillStyle = grd;
  g.fill();
  g.lineWidth = 3;
  g.strokeStyle = "rgba(180,76,255,0.6)";
  g.stroke();
  g.textBaseline = "alphabetic";
  g.font = `600 ${24 * k}px 'JetBrains Mono'`;
  g.fillStyle = C.neon;
  g.fillText("AUTO-GENERATED", 56 * k, 78 * k);
  g.font = `700 ${54 * k}px 'Space Grotesk'`;
  g.fillStyle = "#F5F3FF";
  g.fillText("Weekly report", 56 * k, 140 * k);
  // bars (no numbers: an illustration, not data)
  const bars = [0.42, 0.58, 0.5, 0.71, 0.64, 0.83, 0.92];
  const bx = 56 * k, by = h - 120 * k, bw = 70 * k, gap = 26 * k, bh = 300 * k;
  g.strokeStyle = "rgba(245,243,255,0.12)";
  g.lineWidth = 2;
  for (let i = 0; i < 4; i++) {
    g.beginPath();
    g.moveTo(bx, by - (i * bh) / 3);
    g.lineTo(bx + 7 * (bw + gap), by - (i * bh) / 3);
    g.stroke();
  }
  bars.forEach((v, i) => {
    const q = clamp((p * 1.6 - i * 0.08) / 0.5);
    const hh = v * bh * (1 - Math.pow(1 - q, 3));
    const gg = g.createLinearGradient(0, by - hh, 0, by);
    gg.addColorStop(0, i === bars.length - 1 ? C.magenta : C.neon);
    gg.addColorStop(1, C.violet);
    roundRect(g, bx + i * (bw + gap), by - hh, bw, Math.max(hh, 1), 10 * k);
    g.fillStyle = gg;
    g.fill();
  });
  // trend line
  const lp = clamp((p - 0.35) / 0.5);
  const lx = 760 * k, lw = 280 * k, ly = by, lh = 220 * k;
  const pts = [0.2, 0.35, 0.3, 0.5, 0.48, 0.66, 0.8].map((v, i, a) => [lx + (i / (a.length - 1)) * lw, ly - v * lh] as const);
  g.strokeStyle = "#F5F3FF";
  g.lineWidth = 5 * k;
  g.lineJoin = "round";
  g.beginPath();
  const n = Math.max(1, lp * (pts.length - 1));
  for (let i = 0; i <= Math.floor(n); i++) (i ? g.lineTo : g.moveTo).call(g, pts[i][0], pts[i][1]);
  const i0 = Math.floor(n), fr = n - i0;
  if (i0 < pts.length - 1) g.lineTo(pts[i0][0] + (pts[i0 + 1][0] - pts[i0][0]) * fr, pts[i0][1] + (pts[i0 + 1][1] - pts[i0][1]) * fr);
  if (lp > 0) g.stroke();
  g.font = `500 ${26 * k}px Manrope`;
  g.fillStyle = "rgba(245,243,255,0.6)";
  g.fillText("trend", lx, by - 240 * k);
  // shared pill
  const sp = clamp((p - 0.75) / 0.2);
  if (sp > 0) {
    g.globalAlpha = sp;
    const pw = 290 * k, ph = 58 * k, px = w - pw - 50 * k, py = 70 * k;
    roundRect(g, px, py, pw, ph, 29 * k);
    g.fillStyle = "rgba(180,76,255,0.25)";
    g.fill();
    g.strokeStyle = C.neon;
    g.lineWidth = 2.5;
    g.stroke();
    g.font = `700 ${26 * k}px 'JetBrains Mono'`;
    g.fillStyle = "#F5F3FF";
    g.fillText("✓ SHARED", px + 62 * k, py + 39 * k);
    g.globalAlpha = 1;
  }
}

export const ReportPanel: React.FC<{ pos: V3; rot?: V3; w?: number; p: number; opacity?: number }> = ({ pos, rot = [0, 0, 0], w = 2.2, p, opacity = 1 }) => {
  const q = Math.round(clamp(p) * 60) / 60;
  const tex = useCanvasTex(1100, 700, `${q}`, (g) => drawReport(g, 1100, 700, q));
  const m = useMemo(() => new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, depthWrite: false, side: THREE.DoubleSide }), [tex]);
  m.opacity = opacity;
  return (
    <mesh position={pos} rotation={rot} material={m}>
      <planeGeometry args={[w, (w * 700) / 1100]} />
    </mesh>
  );
};

/** "APPROVED" stamp: lands with a slight overshoot. */
export const Stamp: React.FC<{ pos: V3; p: number; w?: number }> = ({ pos, p, w = 1.25 }) => {
  const tex = useCanvasTex(640, 220, "approved", (g) => {
    g.save();
    roundRect(g, 14, 14, 612, 192, 34);
    g.fillStyle = "rgba(242,27,96,0.16)";
    g.fill();
    g.lineWidth = 10;
    g.strokeStyle = C.magenta;
    g.stroke();
    g.font = "700 112px 'Space Grotesk'";
    g.fillStyle = C.magenta;
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("APPROVED", 320, 118);
    g.restore();
  });
  const m = useMemo(() => new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, depthWrite: false, depthTest: false }), [tex]);
  const q = clamp(p);
  if (q <= 0) return null;
  m.opacity = clamp(q * 2.5);
  const s = 1 + 0.6 * Math.pow(1 - q, 2) - 0.06 * Math.sin(q * Math.PI);
  return (
    <mesh position={pos} rotation={[0, 0, 0.16]} scale={s} material={m} renderOrder={10}>
      <planeGeometry args={[w, (w * 220) / 640]} />
    </mesh>
  );
};

/** Dark reflective floor with a faint glowing grid, for the workflow space. */
export const FlowFloor: React.FC<{ y?: number }> = ({ y = -0.25 }) => {
  const floor = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#0C0720", roughness: 0.3, metalness: 0.2, clearcoat: 0.7 }), []);
  const line = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.violet).multiplyScalar(0.9), transparent: true, opacity: 0.35, toneMapped: false }), []);
  return (
    <group position={[0, y, 0]}>
      <mesh material={floor} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -10]}><planeGeometry args={[60, 60]} /></mesh>
      {Array.from({ length: 31 }, (_, i) => (
        <mesh key={`x${i}`} material={line} rotation={[-Math.PI / 2, 0, 0]} position={[-15 + i, 0.002, -10]}><planeGeometry args={[0.01, 40]} /></mesh>
      ))}
      {Array.from({ length: 31 }, (_, i) => (
        <mesh key={`z${i}`} material={line} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.002, 6 - i]}><planeGeometry args={[30, 0.01]} /></mesh>
      ))}
    </group>
  );
};
