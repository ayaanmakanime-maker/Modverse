/** Character model sheets (2D): 8-view turnaround, 14 expressions, five ages, supporting cast. */
import { createCanvas } from "@napi-rs/canvas";
import { writeFileSync, mkdirSync } from "node:fs";
import { DS, W, H } from "../draw/brush";
import { drawChar, REST2, type Spec, type Pose2 } from "../characters/char2d";
import * as C from "../characters/cast";
import { EXPR, REQUIRED14, LABEL } from "../animation/expressions";
import type { Face } from "../characters/face";
import { FONT } from "./fonts";

const OUT = "storyboard/character_sheets";
mkdirSync(OUT, { recursive: true });

type Panel = { spec: Spec; pose?: Partial<Pose2>; face?: Partial<Face>; label: string; zoom: "head" | "bust" | "body"; dir?: number };
function panel(p: Panel, pw: number, ph: number) {
  const cv = createCanvas(pw, ph);
  const g = cv.getContext("2d");
  const grd = g.createLinearGradient(0, 0, 0, ph);
  grd.addColorStop(0, "#E9DFC8"); grd.addColorStop(1, "#CDBB98");
  g.fillStyle = grd; g.fillRect(0, 0, pw, ph);
  DS.light = [-0.55, -0.8];
  DS.drawing = 3;
  const sp = p.spec;
  const pose = { ...REST2, ...(p.pose ?? {}) } as Pose2;
  let k: number, x = pw / 2, y: number;
  if (p.zoom === "body") { k = (ph * 0.82) / 185; y = ph * 0.92; }
  else if (p.zoom === "bust") { k = (ph * 0.95) / (sp.height * 0.42); y = ph * 0.48 + sp.height * 0.86 * k; }
  else { k = (ph * 0.95) / (23 * sp.headScale * (sp.height / 176) * 1.75); y = ph * 0.42 + (sp.height - 23 * sp.headScale * sp.height / 176 * 0.45) * k; }
  if (p.zoom !== "body") {
    // measure where the head lands, then frame it
    const probe = createCanvas(4, 4).getContext("2d");
    const o = drawChar(probe, sp, pose, p.face ?? {}, { x, y, k }, { t: 0.6, dir: p.dir ?? 1, blink: false, flat: "#000" });
    const want = p.zoom === "head" ? ph * 0.47 : ph * 0.3;
    y += want - o.head[1];
    x += pw / 2 - o.head[0];
  }
  drawChar(g, sp, pose, p.face ?? {}, { x, y, k }, { t: 0.6, dir: p.dir ?? 1, rim: "#F4D9A0", blink: false });
  return cv;
}
function sheet(panels: Panel[], cols: number, file: string, title: string, pw = 360, ph = 640) {
  const rows = Math.ceil(panels.length / cols);
  const head = 70;
  const out = createCanvas(cols * pw, rows * (ph + 34) + head);
  const g = out.getContext("2d");
  g.fillStyle = "#14110F"; g.fillRect(0, 0, out.width, out.height);
  g.fillStyle = "#E9DFC8"; g.font = `30px ${FONT}`; g.fillText(title, 16, 46);
  panels.forEach((p, i) => {
    const x = (i % cols) * pw, y = head + Math.floor(i / cols) * (ph + 34);
    g.drawImage(panel(p, pw * 2, ph * 2), x, y, pw, ph);
    g.fillStyle = "#C9A45C"; g.font = `20px ${FONT}`;
    g.fillText(p.label, x + 10, y + ph + 25);
  });
  writeFileSync(`${OUT}/${file}`, out.toBuffer("image/png"));
  console.log("wrote", file);
}
const which = process.argv[2] ?? "all";
const ari = C.ARI;
const hunch: Partial<Pose2> = { bow: 0.15, neck: 4, shL: -0.5, shR: -0.5 };
if (which === "all" || which === "turn") {
  sheet([
    { spec: ari, pose: { ...hunch, view: 0 }, label: "front", zoom: "bust" },
    { spec: ari, pose: { ...hunch, view: 2 }, label: "back", zoom: "bust" },
    { spec: ari, pose: { ...hunch, view: 1 }, label: "left profile", zoom: "bust", dir: -1 },
    { spec: ari, pose: { ...hunch, view: 1 }, label: "right profile", zoom: "bust" },
    { spec: ari, pose: { ...hunch, view: 0.5 }, label: "three-quarter front", zoom: "bust" },
    { spec: ari, pose: { ...hunch, view: 1.5 }, label: "three-quarter back", zoom: "bust" },
    { spec: ari, pose: { ...hunch, view: 0.25, pitch: -0.8, neck: -6 }, face: { lookY: 0.7 }, label: "looking up", zoom: "bust" },
    { spec: ari, pose: { ...hunch, view: 0.25, pitch: 0.8, neck: 8 }, face: { lookY: -0.7, eyeL: 0.8, eyeR: 0.8 }, label: "looking down", zoom: "bust" },
  ], 4, "ari_turnaround_8_views.png", "ARI - turnaround (8 views)");
}
if (which === "all" || which === "body") {
  sheet([0, 0.5, 1, 2].map((v) => ({ spec: ari, pose: { ...hunch, view: v }, label: ["front", "3/4", "profile", "back"][[0, 0.5, 1, 2].indexOf(v)], zoom: "body" as const })), 4, "ari_fullbody_turnaround.png", "ARI - full body, resting hunch");
}
if (which === "all" || which === "expr") {
  // the head carries part of the acting: tilt, pitch and turn per expression
  const ACT: Record<string, Partial<Pose2>> = {
    confusion: { head: 9, view: 0.2 }, curiosity: { head: -5, view: 0.25, pitch: -0.15 }, exhaustion: { head: 4, pitch: 0.35, view: 0.15 },
    disappointment: { pitch: 0.45, view: 0.2 }, forcedSmile: { head: -4, view: 0.3 }, disbelief: { pitch: -0.12, view: 0.1, head: 2 },
    frustration: { pitch: 0.2, view: 0.3, head: -3 }, vulnerability: { pitch: 0.25, head: 6, view: 0.15 }, regret: { pitch: 0.35, view: 0.4 },
    shock: { pitch: -0.2, view: 0.08 }, realisation: { pitch: -0.1, view: 0.18, head: -2 }, grief: { pitch: 0.3, head: 5, view: 0.2 },
    relief: { pitch: -0.3, head: -3, view: 0.15 }, gratitude: { pitch: 0.12, head: 6, view: 0.2 },
  };
  sheet(REQUIRED14.map((e) => ({ spec: ari, pose: { view: 0.15, ...ACT[e] }, face: EXPR[e], label: LABEL[e] ?? e, zoom: "head" as const })), 7, "ari_expressions_14.png", "ARI - expressions (14)");
}
if (which === "all" || which === "ages") {
  const ages: [Spec, string][] = [[C.ARI_BABY, "baby"], [C.ARI_CHILD, "child (8)"], [C.ARI_TEEN, "teen (15)"], [C.ARI, "adult (27)"], [C.ARI_OLD, "old (78)"]];
  sheet(ages.map(([s, l]) => ({ spec: s, pose: { view: 0.2 }, label: l, zoom: "head" as const })), 5, "ari_ages.png", "ARI - the same face at five ages");
  sheet(ages.map(([s, l]) => ({ spec: s, pose: { view: 0.2 }, label: l, zoom: "body" as const })), 5, "ari_ages_body.png", "ARI - ages, full body (to scale)");
}
if (which === "all" || which === "cast") {
  const cast: [Spec, string, string][] = [[C.NOOR, "Elder Noor", "warm"], [C.OMA, "Brother Oma", "beam"], [C.SELA, "Sela", "closedSmile"], [C.SAM, "Sam (friend)", "laugh"],
    [C.MUM, "Mum", "warm"], [C.DAD, "Dad", "sternDad"], [C.MAYA, "Maya (partner)", "warm"], [C.KELL, "Mr Kell (boss)", "sneer"]];
  sheet(cast.map(([s, l, e]) => ({ spec: s, pose: { view: 0.2 }, face: EXPR[e], label: l, zoom: "bust" as const })), 4, "cast_faces.png", "Supporting cast");
  sheet(cast.map(([s, l]) => ({ spec: s, pose: { view: 0.2 }, label: l, zoom: "body" as const })), 4, "cast_bodies.png", "Supporting cast - full body");
}
void W; void H;
