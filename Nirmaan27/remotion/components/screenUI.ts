/**
 * The laptop's screen content, drawn on a 2D canvas every frame: a dark editor with code, and a workflow graph
 * (Input -> AI Model -> Decision -> Action) whose gold connectors carry travelling data. The same canvas feeds the
 * screen mesh and the reflections in the glasses.
 */
import { C, rgba, SANS, SHOT } from "../src/config/cfg";
import { clamp, hash, inv, smooth } from "../src/lib/anim";

export const SCREEN_PX = { w: 1024, h: 648 };

const CODE: [number, number, string][] = [
  // [indent, colourIndex, text]
  [0, 0, "import { workflow, agent } from \"./build\""],
  [0, 3, ""],
  [0, 1, "const pipeline = workflow(\"nirmaan\")"],
  [1, 2, ".input(stream)"],
  [1, 2, ".model(agent({ reason: true }))"],
  [1, 2, ".decide((x) => x.confidence > 0.9)"],
  [1, 2, ".act(automate)"],
  [0, 3, ""],
  [0, 1, "async function build(idea) {"],
  [1, 0, "const plan = await pipeline.run(idea)"],
  [1, 4, "// ship it"],
  [1, 0, "return plan.deploy()"],
  [0, 1, "}"],
  [0, 3, ""],
  [0, 0, "build(\"what will you build?\")"],
];
const PAL = ["#C9A5FF", "#F4D49A", "#E9DDFB", "#6E5A8C", "#7D6A99"];

export function drawScreen(g: CanvasRenderingContext2D, f: number) {
  const { w, h } = SCREEN_PX;
  // the screen powers off for the collapse (17.2 s) and stays dark
  const off = smooth(SHOT.collapse.from + 46, SHOT.collapse.from + 52, f);
  const flare = Math.exp(-Math.pow((f - (SHOT.collapse.from + 38)) / 6, 2));
  const burst = Math.exp(-Math.pow((f - 129) / 8, 2)); // 4.3 s particles leave the screen
  g.fillStyle = C.space;
  g.fillRect(0, 0, w, h);
  if (off >= 1) return;
  g.save();
  g.globalAlpha = 1 - off;
  const bg = g.createLinearGradient(0, 0, w, h);
  bg.addColorStop(0, "#0E0820");
  bg.addColorStop(1, "#1A0D33");
  g.fillStyle = bg;
  g.fillRect(0, 0, w, h);
  // title bar
  g.fillStyle = "rgba(255,255,255,0.05)";
  g.fillRect(0, 0, w, 34);
  ["#FF5F57", "#FEBC2E", "#28C840"].forEach((c, i) => {
    g.fillStyle = rgba(c, 0.55);
    g.beginPath();
    g.arc(22 + i * 20, 17, 6, 0, Math.PI * 2);
    g.fill();
  });
  g.font = `500 15px ${SANS}`;
  g.fillStyle = "rgba(233,221,251,0.55)";
  g.fillText("nirmaan27 / pipeline.ts", 96, 23);
  // editor (left 52%)
  const typed = Math.max(0, (f + 8) * 2.2); // characters revealed so far
  let shown = typed;
  g.font = `500 19px ${SANS}`;
  CODE.forEach(([ind, ci, text], li) => {
    const y = 74 + li * 34;
    g.fillStyle = "rgba(201,165,255,0.28)";
    g.fillText(String(li + 1).padStart(2, " "), 18, y);
    const n = Math.max(0, Math.min(text.length, Math.floor(shown)));
    shown -= text.length + 4;
    g.fillStyle = PAL[ci];
    g.fillText(text.slice(0, n), 58 + ind * 26, y);
    if (n > 0 && n < text.length) {
      g.fillStyle = C.champagne;
      g.fillRect(58 + ind * 26 + g.measureText(text.slice(0, n)).width + 2, y - 17, 2, 22);
    }
  });
  // divider
  g.fillStyle = "rgba(201,165,255,0.12)";
  g.fillRect(w * 0.53, 34, 2, h - 34);
  // node graph (right)
  const nodes = [
    { x: 0.62, y: 0.25, t: "Input" },
    { x: 0.86, y: 0.25, t: "AI Model" },
    { x: 0.86, y: 0.62, t: "Decision" },
    { x: 0.62, y: 0.62, t: "Action" },
  ].map((n) => ({ ...n, x: n.x * w, y: n.y * h + 20 }));
  g.lineWidth = 3;
  for (let i = 0; i < nodes.length; i++) {
    const a = nodes[i], b = nodes[(i + 1) % nodes.length];
    g.strokeStyle = rgba(C.gold, 0.5);
    g.beginPath();
    g.moveTo(a.x, a.y);
    g.lineTo(b.x, b.y);
    g.stroke();
    const t = ((f / 22 + i * 0.25) % 1 + 1) % 1;
    const px = a.x + (b.x - a.x) * t, py = a.y + (b.y - a.y) * t;
    const gr = g.createRadialGradient(px, py, 0, px, py, 16);
    gr.addColorStop(0, rgba(C.ivory, 1));
    gr.addColorStop(1, rgba(C.champagne, 0));
    g.fillStyle = gr;
    g.fillRect(px - 16, py - 16, 32, 32);
  }
  nodes.forEach((n, i) => {
    const pulse = 0.5 + 0.5 * Math.sin(f / 7 + i * 1.3);
    g.fillStyle = "#1C1033";
    g.strokeStyle = rgba(i === 1 ? C.champagne : C.lavender, 0.55 + 0.35 * pulse);
    g.lineWidth = 2.5;
    roundRect(g, n.x - 78, n.y - 30, 156, 60, 14);
    g.fill();
    g.stroke();
    g.font = `600 19px ${SANS}`;
    g.fillStyle = i === 1 ? C.champagne : "#E9DDFB";
    g.textAlign = "center";
    g.fillText(n.t, n.x, n.y + 7);
    g.textAlign = "left";
  });
  // gold progress line + status
  const prog = clamp(inv(0, 140, f));
  g.fillStyle = "rgba(255,255,255,0.08)";
  g.fillRect(w * 0.57, h - 66, w * 0.37, 4);
  g.fillStyle = C.gold;
  g.fillRect(w * 0.57, h - 66, w * 0.37 * prog, 4);
  g.font = `500 15px ${SANS}`;
  g.fillStyle = "rgba(244,212,154,0.75)";
  g.fillText(prog < 1 ? "building…" : "ready", w * 0.57, h - 80);
  // sparkle dust drifting up from the graph (fine detail for the reflection)
  for (let i = 0; i < 40; i++) {
    const s = hash(i * 3.1);
    const x = w * (0.55 + 0.42 * hash(i * 7.7));
    const y = (h * (1 - ((f * (0.004 + 0.004 * s) + hash(i)) % 1)));
    g.fillStyle = rgba(i % 3 ? C.lavender : C.champagne, 0.25 + 0.4 * s);
    g.fillRect(x, y, 2, 2);
  }
  g.restore();
  // bright burst when the particles leave, flare as the panels stream back in
  const b = Math.max(burst * 0.55, flare * 0.9) * (1 - off);
  if (b > 0.01) {
    const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w * 0.6);
    gr.addColorStop(0, rgba(C.ivory, b));
    gr.addColorStop(0.5, rgba(C.lavender, b * 0.5));
    gr.addColorStop(1, rgba(C.violet, 0));
    g.fillStyle = gr;
    g.fillRect(0, 0, w, h);
  }
}

export function roundRect(g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}

/** Brightness of the screen as a light source (drives the key light on the student). */
export function screenLight(f: number) {
  const off = smooth(SHOT.collapse.from + 46, SHOT.collapse.from + 52, f);
  const flare = Math.exp(-Math.pow((f - (SHOT.collapse.from + 38)) / 6, 2));
  const burst = Math.exp(-Math.pow((f - 129) / 8, 2));
  return (1 + burst * 0.8 + flare * 2.5) * (1 - off);
}
