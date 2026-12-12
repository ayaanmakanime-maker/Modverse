import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../engine/motion/easing";
import { clamp, tween } from "../engine/motion/interp";
import { C, F, SCENES, mark } from "./brand";
import { Grain, Vignette } from "./kit";
import { CamKey, CircuitBoard, DetectBox, GlowTube, Mannequin, Stage, V3, camAt, makeBoard, mat } from "./three";
import { Kind, drawCard, roundRect, useCanvasTex } from "./workflow";

const S = SCENES.S5.from;
const L = (k: string) => mark(k) - S;

const CODE = [
  ["# auto_approve.py · form → AI → sheet → team", "#8F84B8"],
  ["def on_new_request(req):", C.neon],
  ["    label = ai.classify(req.text)", C.white],
  ["    if label == \"routine\":", C.white],
  ["        sheet.append(req)", C.white],
  ["        notify(\"team\", \"approved\")", C.white],
  ["    else:", C.white],
  ["        route_to(\"reviewer\", req)", C.white],
  ["", C.white],
  ["schedule.every(\"monday\")", C.neon],
  ["    .do(send_weekly_report)", C.white],
] as const;

/** Laptop screen: code typed in over time (canvas texture, redrawn per visible character count). */
function useCodeTexture(chars: number) {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 1024;
    c.height = 640;
    const g = c.getContext("2d")!;
    g.fillStyle = "#0B0718";
    g.fillRect(0, 0, 1024, 640);
    g.fillStyle = "#170D45";
    g.fillRect(0, 0, 1024, 44);
    ["#F21B60", "#B44CFF", "#7028D9"].forEach((col, i) => {
      g.fillStyle = col;
      g.beginPath();
      g.arc(26 + i * 24, 22, 7, 0, Math.PI * 2);
      g.fill();
    });
    g.font = "500 22px 'JetBrains Mono'";
    g.fillStyle = "#8F84B8";
    g.fillText("auto_approve.py", 110, 29);
    g.font = "500 30px 'JetBrains Mono'";
    let left = chars;
    CODE.forEach(([line, col], i) => {
      const show = line.slice(0, Math.max(0, left));
      left -= line.length + 1;
      g.fillStyle = "#4A4170";
      g.fillText(String(i + 1).padStart(2, " "), 18, 92 + i * 48);
      g.fillStyle = col;
      g.fillText(show, 78, 92 + i * 48);
      if (left < 0 && left > -line.length - 2 && show.length === Math.max(0, line.length + left + 1)) {
        g.fillStyle = C.neon;
        g.fillRect(78 + g.measureText(show).width + 2, 68 + i * 48, 14, 32);
      }
    });
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [chars]);
}

/** Holographic mini workflow (three linked nodes) that resolves from wireframe to solid: idea -> reality. */
const HoloFlow: React.FC<{ pos: V3; solid: number; spin: number; scale?: number }> = ({ pos, solid, spin, scale = 1 }) => {
  const body = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#E9E6F4", roughness: 0.35, clearcoat: 0.6, transparent: true }), []);
  const wire = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon).multiplyScalar(1.6), wireframe: true, transparent: true, toneMapped: false }), []);
  const dotM = useMemo(() => [C.magenta, C.neon, "#9C86FF"].map((c) => mat.glow(c, 2)), []);
  body.opacity = solid;
  wire.opacity = (1 - solid) * 0.9;
  const nodes: V3[] = [[0, 0.3, 0], [-0.13, 0.15, 0.02], [0.13, 0.15, 0.02]];
  const parts = (m: THREE.Material) => (
    <>
      {nodes.map((n, i) => (
        <group key={i} position={n}>
          <mesh material={m}><boxGeometry args={[0.16, 0.07, 0.02]} /></mesh>
          {solid > 0.5 && <mesh material={dotM[i]} position={[-0.055, 0, 0.012]}><circleGeometry args={[0.016, 16]} /></mesh>}
        </group>
      ))}
    </>
  );
  return (
    <group position={pos} scale={scale} rotation={[0, spin, 0]}>
      {solid > 0.01 && parts(body)}
      {solid < 0.99 && parts(wire)}
      <GlowTube pts={[[0, 0.265, 0], [0, 0.225, 0], [-0.13, 0.225, 0.01], [-0.13, 0.185, 0.02]]} p={1} r={0.0035} color={C.neon} k={1.6} />
      <GlowTube pts={[[0, 0.225, 0], [0.13, 0.225, 0.01], [0.13, 0.185, 0.02]]} p={1} r={0.0035} color={C.neon} k={1.6} />
    </group>
  );
};

/** Monitor screen: a workflow being built in a visual editor, then running (canvas redrawn per frame). */
const FLOW_UI: { x: number; y: number; kind: Kind; title: string; sub: string }[] = [
  { x: 330, y: 70, kind: "trigger", title: "New form response", sub: "sign-up form" },
  { x: 330, y: 250, kind: "ai", title: "Classify request", sub: "AI · intent + priority" },
  { x: 90, y: 440, kind: "action", title: "Update sheet", sub: "row added" },
  { x: 570, y: 440, kind: "action", title: "Notify team", sub: "message sent" },
];
const FLOW_EDGES: [number, number][] = [[0, 1], [1, 2], [1, 3]];

function drawEditor(g: CanvasRenderingContext2D, t: number) {
  const W = 1024, H = 640;
  g.fillStyle = "#0B0718";
  g.fillRect(0, 0, W, H);
  // dotted canvas grid
  g.fillStyle = "rgba(180,76,255,0.16)";
  for (let x = 20; x < W; x += 32) for (let y = 56; y < H; y += 32) g.fillRect(x, y, 2, 2);
  g.fillStyle = "#170D45";
  g.fillRect(0, 0, W, 44);
  ["#F21B60", "#B44CFF", "#7028D9"].forEach((col, i) => {
    g.fillStyle = col;
    g.beginPath();
    g.arc(26 + i * 24, 22, 7, 0, Math.PI * 2);
    g.fill();
  });
  g.font = "500 22px 'JetBrains Mono'";
  g.fillStyle = "#8F84B8";
  g.fillText("workflow editor · signup_flow", 110, 29);
  const run = t > 40;
  roundRect(g, W - 170, 8, 150, 30, 15);
  g.fillStyle = run ? "rgba(180,76,255,0.35)" : "rgba(245,243,255,0.08)";
  g.fill();
  g.font = "700 18px 'JetBrains Mono'";
  g.fillStyle = run ? "#F5F3FF" : "#8F84B8";
  g.fillText(run ? "● RUNNING" : "○ DRAFT", W - 148, 29);
  const nw = 360, nh = 135;
  const shown = (i: number) => Math.max(0, Math.min(1, (t - i * 7) / 6));
  // connectors
  FLOW_EDGES.forEach(([a, b], k) => {
    const A = FLOW_UI[a], B = FLOW_UI[b];
    const p = Math.max(0, Math.min(1, (t - b * 7 + 2) / 6));
    if (p <= 0) return;
    const x0 = A.x + nw / 2, y0 = A.y + nh, x1 = B.x + nw / 2, y1 = B.y;
    const my = (y0 + y1) / 2;
    g.strokeStyle = "#7028D9";
    g.lineWidth = 4;
    g.beginPath();
    g.moveTo(x0, y0);
    g.lineTo(x0, y0 + (my - y0) * Math.min(1, p * 3));
    if (p > 0.33) g.lineTo(x0 + (x1 - x0) * Math.min(1, (p - 0.33) * 3), my);
    if (p > 0.66) g.lineTo(x1, my + (y1 - my) * Math.min(1, (p - 0.66) * 3));
    g.stroke();
    if (run) {
      // data packets travelling the connector
      for (let j = 0; j < 2; j++) {
        const u = (((t - 40) / 26 + j / 2 + k * 0.17) % 1 + 1) % 1;
        const segs: [number, number, number, number][] = [[x0, y0, x0, my], [x0, my, x1, my], [x1, my, x1, y1]];
        const lens = segs.map(([a1, b1, c1, d1]) => Math.hypot(c1 - a1, d1 - b1));
        let d = u * lens.reduce((s1, v) => s1 + v, 0);
        let px = x0, py = y0;
        for (let q = 0; q < 3; q++) {
          if (d <= lens[q] || q === 2) {
            const r = lens[q] ? Math.min(1, d / lens[q]) : 0;
            px = segs[q][0] + (segs[q][2] - segs[q][0]) * r;
            py = segs[q][1] + (segs[q][3] - segs[q][1]) * r;
            break;
          }
          d -= lens[q];
        }
        g.save();
        g.shadowColor = "#FFFFFF";
        g.shadowBlur = 16;
        g.fillStyle = "#FFFFFF";
        g.beginPath();
        g.arc(px, py, 7, 0, Math.PI * 2);
        g.fill();
        g.restore();
      }
    }
  });
  FLOW_UI.forEach((n, i) => {
    const a = shown(i);
    if (a <= 0) return;
    g.save();
    g.globalAlpha = a;
    g.translate(n.x + nw / 2, n.y + nh / 2);
    g.scale(0.9 + 0.1 * a, 0.9 + 0.1 * a);
    g.translate(-(n.x + nw / 2), -(n.y + nh / 2));
    drawCard(g, n.x, n.y, nw, nh, n.kind, n.title, n.sub, { lit: run ? 0.5 : 0, done: run && t > 52 && n.kind !== "trigger" });
    g.restore();
  });
  // cursor dragging the last node in
  if (t < 30) {
    const cx = 760 + (1 - Math.min(1, t / 26)) * 160, cy = 500 + (1 - Math.min(1, t / 26)) * 90;
    g.fillStyle = "#F5F3FF";
    g.beginPath();
    g.moveTo(cx, cy);
    g.lineTo(cx, cy + 30);
    g.lineTo(cx + 8, cy + 23);
    g.lineTo(cx + 15, cy + 37);
    g.lineTo(cx + 21, cy + 34);
    g.lineTo(cx + 14, cy + 21);
    g.lineTo(cx + 24, cy + 20);
    g.closePath();
    g.fill();
  }
}

/** Document card (invoice / request / report) for the AI sorting station. */
function useDocTex(kind: string) {
  return useCanvasTex(256, 340, kind, (g) => {
    g.fillStyle = "#F3F0FA";
    g.fillRect(0, 0, 256, 340);
    g.fillStyle = kind === "INVOICE" ? C.magenta : kind === "REQUEST" ? C.violet : C.neon;
    g.fillRect(0, 0, 256, 46);
    g.font = "700 26px 'JetBrains Mono'";
    g.fillStyle = "#FFFFFF";
    g.fillText(kind, 18, 32);
    g.fillStyle = "#C9C2DD";
    for (let i = 0; i < 9; i++) g.fillRect(18, 76 + i * 26, i % 3 === 2 ? 130 : 210, 9);
    if (kind === "REPORT") {
      g.fillStyle = C.violet;
      [40, 64, 52, 82].forEach((h, i) => g.fillRect(28 + i * 46, 318 - h, 30, h));
    }
  });
}

const Doc: React.FC<{ pos: V3; rot: V3; kind: string }> = ({ pos, rot, kind }) => {
  const tex = useDocTex(kind);
  const m = useMemo(() => new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6 }), [tex]);
  return (
    <group position={pos} rotation={rot}>
      <mesh material={m}><boxGeometry args={[0.15, 0.2, 0.004]} /></mesh>
    </group>
  );
};

const Lab: React.FC<{ f: number }> = ({ f }) => {
  const code = useCodeTexture(Math.floor(tween(f, 4, L("s5_ideas") - 4, 0, 300, ease.linear)));
  const traces = useMemo(() => makeBoard(31, 26), []);
  const bench = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#1C1438", roughness: 0.45, clearcoat: 0.4 }), []);
  const wall = useMemo(() => new THREE.MeshStandardMaterial({ color: "#140C2E", roughness: 0.9 }), []);
  const floor = useMemo(() => new THREE.MeshStandardMaterial({ color: "#0D0820", roughness: 0.6 }), []);
  const white = useMemo(mat.white, []);
  const dark = useMemo(mat.dark, []);
  const metal = useMemo(mat.metal, []);
  const strip = useMemo(() => mat.glow("#EFE9FF", 1.6), []);
  const holo = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon), transparent: true, opacity: 0.12, toneMapped: false, depthWrite: false, side: THREE.DoubleSide }), []);
  const ledR = useMemo(() => mat.glow(C.magenta, 2), []);
  const ledV = useMemo(() => mat.glow(C.neon, 2), []);
  const ledOff = useMemo(() => new THREE.MeshStandardMaterial({ color: "#3A2E5C" }), []);
  const tipM = useMemo(() => mat.glow("#FFE9F6", 1.0), []);
  const smoke = useMemo(() => new THREE.MeshBasicMaterial({ color: "#CFC6EE", transparent: true, opacity: 0.05, depthWrite: false }), []);
  const screenM = useMemo(() => new THREE.MeshBasicMaterial({ toneMapped: false }), []);
  const editorT = Math.max(0, f - (L("s5_experiment") - 14));
  const editor = useCanvasTex(1024, 640, `${Math.min(editorT, 400)}`, (g) => drawEditor(g, editorT));
  const editorM = useMemo(() => new THREE.MeshBasicMaterial({ map: editor, toneMapped: false }), [editor]);
  screenM.map = code;
  screenM.needsUpdate = true;
  const solid = tween(f, L("s5_ideas") + 6, L("s5_ideas") + 40, 0, 1, ease.quadInOut);
  const blink = (k: number) => (Math.floor((f + k * 7) / 8) % 3 === 0 ? 1 : 0);
  const ai = tween(f, L("s5_ai") + 2, L("s5_ai") + 10, 0, 1, ease.quintOut);
  const people = tween(f, L("s5_workshops") - 20, L("s5_workshops") + 10, 0, 1, ease.quadInOut);
  return (
    <>
      <hemisphereLight args={[C.violet, "#05030C", 0.5]} />
      <directionalLight position={[3, 6, 5]} intensity={1.7} color="#F1ECFF" />
      <directionalLight position={[-4, 3, -3]} intensity={2.2} color={C.neon} />
      <pointLight position={[4.6, 2.6, 1.5]} intensity={8 + people * 10} distance={10} decay={1.5} color="#FFF4EE" />
      <mesh material={floor} rotation={[-Math.PI / 2, 0, 0]} position={[4.6, 0, 0]}><planeGeometry args={[30, 20]} /></mesh>
      <mesh material={wall} position={[4.6, 2.5, -1.9]}><planeGeometry args={[30, 5]} /></mesh>
      {Array.from({ length: 12 }, (_, i) => (
        <mesh key={i} material={strip} position={[-1.5 + i * 1.2, 2.9, -1.88]}><boxGeometry args={[0.7, 0.025, 0.02]} /></mesh>
      ))}
      {/* pegboard rows */}
      {Array.from({ length: 6 }, (_, r) => (
        <mesh key={`pg${r}`} material={dark} position={[4.6, 1.45 + r * 0.18, -1.89]}><boxGeometry args={[13, 0.008, 0.01]} /></mesh>
      ))}
      {/* bench */}
      <mesh material={bench} position={[4.6, 0.88, -0.2]}><boxGeometry args={[12.5, 0.06, 1.3]} /></mesh>
      {[-1.4, 10.6].map((x) => <mesh key={x} material={dark} position={[x, 0.43, -0.2]}><boxGeometry args={[0.08, 0.86, 1.1]} /></mesh>)}

      {/* A · laptop with code */}
      <group position={[0, 0.91, 0.05]} rotation={[0, -0.12, 0]}>
        <mesh material={metal} position={[0, 0.01, 0]}><boxGeometry args={[0.62, 0.02, 0.42]} /></mesh>
        <group position={[0, 0.02, -0.2]} rotation={[-0.22, 0, 0]}>
          <mesh material={metal} position={[0, 0.2, -0.006]}><boxGeometry args={[0.62, 0.4, 0.012]} /></mesh>
          <mesh material={screenM} position={[0, 0.2, 0.001]}><planeGeometry args={[0.58, 0.36]} /></mesh>
        </group>
      </group>
      {/* B · idea -> reality: projector puck, light cone, a workflow resolving from wireframe */}
      <group position={[1.9, 0.91, 0]}>
        <mesh material={dark}><cylinderGeometry args={[0.12, 0.14, 0.04, 32]} /></mesh>
        <mesh material={holo} position={[0, 0.22, 0]} scale={[1, 1, 1]}><cylinderGeometry args={[0.32, 0.12, 0.4, 32, 1, true]} /></mesh>
        <HoloFlow pos={[0, 0.02 + (1 - solid) * 0.1, 0]} solid={solid} spin={Math.sin(f / 45) * 0.6} scale={1.5} />
      </group>
      {/* C · workflow automation: monitor with a visual workflow editor building, then running */}
      <group position={[3.95, 0.91, -0.3]}>
        <mesh material={dark} position={[0, 0.01, 0.05]}><boxGeometry args={[0.32, 0.02, 0.22]} /></mesh>
        <mesh material={dark} position={[0, 0.1, 0]}><boxGeometry args={[0.05, 0.2, 0.03]} /></mesh>
        <group position={[0, 0.36, 0.03]} rotation={[-0.08, 0, 0]}>
          <mesh material={dark}><boxGeometry args={[0.82, 0.53, 0.035]} /></mesh>
          <mesh material={editorM} position={[0, 0, 0.019]}><planeGeometry args={[0.78, 0.49]} /></mesh>
        </group>
        <pointLight position={[0, 0.36, 0.5]} intensity={0.8} distance={1.6} decay={2} color={C.neon} />
      </group>
      {/* D · AI: camera on a stand reading documents and sorting them */}
      <group position={[5.6, 0.91, 0]}>
        <mesh material={dark} position={[-0.45, 0.2, 0.1]}><cylinderGeometry args={[0.012, 0.012, 0.4, 8]} /></mesh>
        <group position={[-0.45, 0.42, 0.1]} rotation={[0, -0.4, -0.15]}>
          <mesh material={white}><boxGeometry args={[0.16, 0.1, 0.1]} /></mesh>
          <mesh material={dark} position={[0.1, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.035, 0.04, 0.06, 18]} /></mesh>
          <mesh material={ledV} position={[0.131, 0, 0]} rotation={[0, 0, Math.PI / 2]}><circleGeometry args={[0.02, 16]} /></mesh>
        </group>
        <Doc pos={[0.06, 0.1, -0.12]} rot={[-0.35, 0.15, 0]} kind="INVOICE" />
        <Doc pos={[0.34, 0.1, -0.02]} rot={[-0.35, -0.1, 0]} kind="REQUEST" />
        <Doc pos={[0.2, 0.1, 0.22]} rot={[-0.35, 0.05, 0]} kind="REPORT" />
        <DetectBox pos={[0.06, 0.1, -0.12]} size={[0.19, 0.23, 0.1]} label="INVOICE 0.98" p={ai} flip />
        <DetectBox pos={[0.34, 0.1, -0.02]} size={[0.19, 0.23, 0.1]} label="REQUEST 0.95" p={tween(f, L("s5_ai") + 6, L("s5_ai") + 14, 0, 1)} flip />
        <DetectBox pos={[0.2, 0.1, 0.22]} size={[0.19, 0.23, 0.1]} label="REPORT 0.93" p={tween(f, L("s5_ai") + 10, L("s5_ai") + 18, 0, 1)} color={C.magenta} flip />
      </group>
      {/* E · smart systems: microcontroller, breadboard, sensors, LEDs */}
      <group position={[7.3, 0.92, 0.05]}>
        <group scale={0.07}><CircuitBoard traces={traces} pulses={[[1, (f % 30) / 30, 1], [5, ((f + 15) % 30) / 30, 1]]} dieGlow={0.6} size={7} label="MCU" /></group>
        <mesh material={white} position={[0.62, 0.02, 0]}><boxGeometry args={[0.55, 0.04, 0.35]} /></mesh>
        {[0, 1, 2, 3].map((i) => (
          <mesh key={i} material={blink(i) ? (i % 2 ? ledR : ledV) : ledOff} position={[0.45 + i * 0.1, 0.07, 0.08]}><sphereGeometry args={[0.018, 12, 10]} /></mesh>
        ))}
        {/* ultrasonic sensor */}
        <mesh material={dark} position={[0.75, 0.09, -0.1]}><boxGeometry args={[0.16, 0.07, 0.02]} /></mesh>
        {[-0.04, 0.04].map((x) => <mesh key={x} material={metal} position={[0.75 + x, 0.09, -0.08]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.027, 0.027, 0.03, 20]} /></mesh>)}
        <GlowTube pts={[[0.25, 0.02, 0.1], [0.35, 0.1, 0.1], [0.45, 0.06, 0.08]]} p={1} r={0.005} color={C.magenta} k={1.2} />
        <GlowTube pts={[[0.25, 0.02, -0.05], [0.5, 0.14, -0.1], [0.72, 0.09, -0.1]]} p={1} r={0.005} color={C.neon} k={1.2} />
      </group>
      {/* F · hands-on: soldering iron on a board, under a work lamp */}
      <pointLight position={[9.0, 1.7, 0.5]} intensity={3.2} distance={3} decay={1.8} color="#F3EEFF" />
      <group position={[9.0, 0.92, 0.05]}>
        <mesh material={dark} position={[0, 0.01, 0]}><boxGeometry args={[0.5, 0.015, 0.36]} /></mesh>
        {Array.from({ length: 8 }, (_, i) => <mesh key={i} material={metal} position={[-0.18 + i * 0.05, 0.022, 0.05]}><boxGeometry args={[0.02, 0.01, 0.02]} /></mesh>)}
        <group position={[0.02, 0.04, 0.06]} rotation={[0, 0.5, 0.85]}>
          <mesh material={metal} position={[0, 0.1, 0]}><cylinderGeometry args={[0.004, 0.009, 0.1, 10]} /></mesh>
          <mesh material={dark} position={[0, 0.27, 0]}><cylinderGeometry args={[0.022, 0.018, 0.25, 16]} /></mesh>
        </group>
        <mesh material={tipM} position={[0.02, 0.035, 0.06]}><sphereGeometry args={[0.008, 10, 8]} /></mesh>
        <pointLight position={[0.02, 0.06, 0.06]} intensity={0.06 + 0.02 * Math.sin(f / 2)} distance={0.3} decay={2} color="#FFD9F0" />
      </group>
      {/* people: a builder at each station; a workshop group gathers */}
      <Mannequin id={4} pos={[-0.75, 0, -1.05]} heading={0.5} pose="type" poseAmt={0.7} turn={Math.sin(f / 40) * 0.3} />
      <Mannequin id={5} pos={[3.25, 0, -1.0]} heading={0.75} headTilt={0.12} turn={Math.sin(f / 50) * 0.15} />
      <Mannequin id={6} pos={[9.75, 0, -1.15]} heading={-0.55} headTilt={0.35} pose="type" poseAmt={0.6} />
      {people > 0.01 && (
        <>
          <Mannequin id={7} pos={[4.9, 0, -1.15 + (1 - people) * -0.6]} heading={-0.1} pose="point" poseAmt={people} />
          <Mannequin id={8} pos={[6.4, 0, -1.1 + (1 - people) * -0.6]} heading={-0.4} headTilt={0.15} />
          <Mannequin id={9} pos={[2.4, 0, 1.25]} heading={Math.PI - 0.4} scale={1.02} />
          <Mannequin id={10} pos={[5.6, 0, 1.3]} heading={Math.PI + 0.2} scale={0.98} />
        </>
      )}
    </>
  );
};

const WORDS = ["EXPLORE.", "EXPERIMENT.", "AUTOMATE.", "BUILD."];

const WordStep: React.FC = () => {
  const f = useCurrentFrame();
  const at = [0, L("s5_experiment"), L("s5_automate"), L("s5_build")];
  const end = SCENES.S5.durationInFrames;
  return (
    <>
      {WORDS.map((w, i) => {
        const a = at[i] + (i === 0 ? 6 : 0);
        const b = i < 3 ? at[i + 1] : end - 8;
        const inP = tween(f, a, a + 14, 0, 1, ease.typeIn);
        const outP = tween(f, b - 6, b + 4, 0, 1, ease.exit);
        if (f < a - 1 || f > b + 6) return null;
        return (
          <div key={w} style={{ position: "absolute", top: 380, width: "100%", textAlign: "center" }}>
            <div style={{ fontFamily: F.mono, fontSize: 26, letterSpacing: "0.3em", color: C.neon, opacity: inP * (1 - outP), marginBottom: 6 }}>
              0{i + 1} <span style={{ color: "rgba(245,243,255,0.4)" }}>/ 04</span>
            </div>
            <div style={{ overflow: "hidden", paddingBottom: 12 }}>
              <div
                style={{
                  fontFamily: F.display, fontWeight: 700, fontSize: 118, letterSpacing: "-0.02em", color: C.white,
                  transform: `translateY(${(1 - inP) * 100 - outP * 30}%)`, opacity: 1 - outP, filter: outP > 0 ? `blur(${outP * 8}px)` : undefined,
                }}
              >
                {w.slice(0, -1)}
                <span style={{ color: i === 3 ? C.magenta : C.neon }}>.</span>
              </div>
            </div>
          </div>
        );
      })}
    </>
  );
};

export const S5WhatWeDo: React.FC = () => {
  const f = useCurrentFrame();
  const end = SCENES.S5.durationInFrames;
  // one continuous camera move along the bench, then up and back to reveal the workshop
  const keys: CamKey[] = [
    { f: 0, pos: [0.25, 1.62, 1.95], at: [0.05, 1.22, 0], fov: 40 },
    { f: L("s5_ideas") - 8, pos: [0.45, 1.6, 1.85], at: [0.2, 1.22, 0], fov: 40, e: ease.linear },
    { f: L("s5_ideas") + 10, pos: [1.95, 1.6, 1.9], at: [1.9, 1.28, 0], fov: 40 },
    { f: L("s5_experiment") - 6, pos: [2.1, 1.58, 1.8], at: [1.95, 1.28, 0], fov: 40, e: ease.linear },
    { f: L("s5_experiment") + 10, pos: [3.95, 1.68, 2.2], at: [3.95, 1.36, 0], fov: 40 },
    { f: L("s5_ai") - 4, pos: [4.1, 1.66, 2.1], at: [4.05, 1.36, 0], fov: 40, e: ease.linear },
    { f: L("s5_ai") + 12, pos: [5.75, 1.55, 1.7], at: [5.7, 1.20, 0], fov: 40 },
    { f: L("s5_automate") - 4, pos: [5.85, 1.55, 1.65], at: [5.75, 1.20, 0], fov: 40, e: ease.linear },
    { f: L("s5_automate") + 10, pos: [7.7, 1.55, 1.6], at: [7.65, 1.18, 0], fov: 40 },
    { f: L("s5_build") - 4, pos: [7.8, 1.53, 1.55], at: [7.7, 1.18, 0], fov: 40, e: ease.linear },
    { f: L("s5_build") + 10, pos: [9.15, 1.42, 1.25], at: [9.02, 1.18, 0.05], fov: 38 },
    { f: L("s5_workshops") - 6, pos: [9.2, 1.4, 1.15], at: [9.02, 1.18, 0.05], fov: 38, e: ease.linear },
    { f: L("s5_workshops") + 26, pos: [6.6, 2.7, 5.6], at: [4.8, 1.0, -0.3], fov: 46, e: ease.heavyInOut },
    { f: end, pos: [5.6, 3.3, 7.2], at: [4.6, 1.0, -0.3], fov: 46, e: ease.linear },
  ];
  const c = camAt(f, keys);
  return (
    <AbsoluteFill style={{ background: C.void }}>
      <Stage cam={{ pos: c.pos, at: c.at, fov: c.fov }} exposure={1.05} env={0.35} fog={[C.void, 6, 18]}>
        <Lab f={f} />
      </Stage>
      <WordStep />
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
