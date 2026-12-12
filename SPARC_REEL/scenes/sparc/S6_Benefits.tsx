import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../engine/motion/easing";
import { lerp, tween } from "../engine/motion/interp";
import { C, F, SCENES, mark, hasMark } from "./brand";
import { Grain, Title, Vignette } from "./kit";
import { CamKey, GlowTube, Mannequin, RobotArm, Stage, V3, camAt, mat } from "./three";

const S = SCENES.S6.from;
const L = (k: string) => mark(k) - S;
const CENTER: V3 = [0, 0, -1.2];
const R = 1.9;
/** 8 slots around the circle; slot 0 (front, facing the viewer) stays empty: "a place for you". */
const slot = (k: number): V3 => {
  const th = Math.PI / 2 + (k * Math.PI * 2) / 8;
  return [CENTER[0] + Math.cos(th) * R, 0, CENTER[2] + Math.sin(th) * R];
};
const facing = (p: V3) => Math.atan2(CENTER[0] - p[0], CENTER[2] - p[2]);

/** The benefits list is narrated only in the long cut; in the short cut the circle lights up at once. */
const HAS_BENEFITS = hasMark("s6_b1");
const bAt = (m: string, i: number) => (HAS_BENEFITS ? mark(m) - SCENES.S6.from : 3 + i * 3);

const BENEFITS = [
  { t: "PRACTICAL EXPERIENCE", m: "s6_b1", slot: 2 },
  { t: "TECHNICAL SKILLS", m: "s6_b2", slot: 6 },
  { t: "PROBLEM SOLVING", m: "s6_b3", slot: 3 },
  { t: "COLLABORATION", m: "s6_b4", slot: 5 },
  { t: "INNOVATION", m: "s6_b5", slot: 4 },
  { t: "LEADERSHIP", m: "s6_b6", slot: 1 },
];
const PERSONAS = [
  { t: "CODING ENTHUSIAST", m: "s6_coder", slot: 3 },
  { t: "ASPIRING ENGINEER", m: "s6_engineer", slot: 4 },
  { t: "SIMPLY CURIOUS", m: "s6_curious", slot: 5 },
];

const LitFigure: React.FC<{ k: number; lit: number; f: number; pose?: "stand" | "type" | "point" | "cheer"; poseAmt?: number; headTilt?: number }> = ({ k, lit, f, pose = "stand", poseAmt = 0, headTilt = 0 }) => {
  const p = slot(k);
  const ring = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon), transparent: true, toneMapped: false, depthWrite: false }), []);
  ring.color.set(C.neon).multiplyScalar(0.6 + lit * 1.6);
  ring.opacity = 0.15 + lit * 0.75;
  const breathe = Math.sin((f + k * 11) / 24) * 0.04;
  return (
    <group>
      <mesh material={ring} position={[p[0], 0.004, p[2]]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.34, 0.37 + lit * 0.03, 64]} /></mesh>
      <Mannequin id={10 + k} pos={p} heading={facing(p)} glow={lit} pose={pose} poseAmt={poseAmt} headTilt={headTilt} turn={breathe} />
    </group>
  );
};

const Circle: React.FC<{ f: number }> = ({ f }) => {
  const floor = useMemo(() => {
    // circular floor whose alpha falls off radially: a pool of light that dissolves into the void (no horizon line)
    const cv = document.createElement("canvas");
    cv.width = cv.height = 512;
    const g = cv.getContext("2d")!;
    const gr = g.createRadialGradient(256, 256, 0, 256, 256, 256);
    gr.addColorStop(0, "#fff");
    gr.addColorStop(0.45, "#fff");
    gr.addColorStop(0.8, "#555");
    gr.addColorStop(1, "#000");
    g.fillStyle = gr;
    g.fillRect(0, 0, 512, 512);
    const alpha = new THREE.CanvasTexture(cv);
    return new THREE.MeshPhysicalMaterial({ color: "#100A24", roughness: 0.45, clearcoat: 0.35, clearcoatRoughness: 0.4, alphaMap: alpha, transparent: true });
  }, []);
  const gapRing = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.white), transparent: true, toneMapped: false, depthWrite: false }), []);
  const beam = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color(C.neon), transparent: true, opacity: 0, toneMapped: false, depthWrite: false, side: THREE.DoubleSide }), []);
  const laptop = useMemo(() => mat.glow(C.neon, 1.2), []);
  const lapM = useMemo(mat.metal, []);
  const spark = useMemo(() => mat.glow(C.white, 2), []);
  const place = tween(f, L("s6_place") - 4, L("s6_place") + 12, 0, 1, ease.quadInOut);
  gapRing.color.set(C.white).multiplyScalar(0.4 + place * 2.2);
  gapRing.opacity = 0.1 + place * 0.9;
  beam.opacity = place * 0.12;
  const lit = (k: number) => {
    const b = BENEFITS.find((x) => x.slot === k);
    return b ? tween(f, bAt(b.m, BENEFITS.indexOf(b)), bAt(b.m, BENEFITS.indexOf(b)) + 8, 0, 1, ease.quintOut) : 0;
  };
  const persona = (k: number) => {
    const p = PERSONAS.find((x) => x.slot === k);
    return p ? tween(f, L(p.m) - 2, L(p.m) + 10, 0, 1, ease.quadInOut) : 0;
  };
  const order = BENEFITS.map((b) => b.slot);
  const gap = slot(0);
  return (
    <>
      <hemisphereLight args={[C.violet, "#05030C", 0.5]} />
      <pointLight position={[CENTER[0], 4.2, CENTER[2]]} intensity={5.5} distance={10} decay={1.6} color="#EDE6FF" />
      <directionalLight position={[0, 4, -8]} intensity={1.6} color={C.neon} />
      <directionalLight position={[-5, 3, 4]} intensity={0.8} color="#F1ECFF" />
      <mesh material={floor} rotation={[-Math.PI / 2, 0, 0]} position={[CENTER[0], 0, CENTER[2]]}><circleGeometry args={[9, 96]} /></mesh>
      {[1, 2, 3, 4, 5, 6, 7].map((k) => {
        const per = persona(k);
        return (
          <LitFigure
            key={k} k={k} f={f} lit={Math.max(lit(k), per)}
            pose={k === 3 ? "type" : k === 4 ? "point" : "stand"}
            poseAmt={k === 3 || k === 4 ? per : 0}
            headTilt={k === 5 ? -0.35 * per : 0}
          />
        );
      })}
      {/* connections between people as each benefit lands */}
      {order.slice(1).map((k, i) => {
        const a = slot(order[i]), b = slot(k);
        const p = tween(f, bAt(BENEFITS[i + 1].m, i + 1), bAt(BENEFITS[i + 1].m, i + 1) + 12, 0, 1, ease.quadInOut);
        if (f > L("s6_coder") + 4 && f < L("s6_place")) return null;
        return <GlowTube key={k} pts={[[a[0], 1.25, a[2]], [lerp(a[0], b[0], 0.5), 1.45, lerp(a[2], b[2], 0.5)], [b[0], 1.25, b[2]]]} p={p} r={0.006} k={1.3} />;
      })}
      {/* persona props */}
      <group position={[slot(3)[0], 1.0, slot(3)[2]]} rotation={[0, facing(slot(3)), 0]}>
        <group scale={persona(3) + 0.0001} position={[0, 0, 0.3]}>
          <mesh material={lapM} position={[0, 0, 0]}><boxGeometry args={[0.34, 0.012, 0.24]} /></mesh>
          <mesh material={lapM} position={[0, 0.1, 0.11]} rotation={[0.25, 0, 0]}><boxGeometry args={[0.34, 0.22, 0.008]} /></mesh>
          <mesh material={laptop} position={[0, 0.1, 0.105]} rotation={[0.25, Math.PI, 0]}><planeGeometry args={[0.31, 0.19]} /></mesh>
          <pointLight position={[0, 0.15, 0.0]} intensity={1.5} distance={1.2} decay={2} color={C.neon} />
        </group>
      </group>
      <RobotArm pos={[slot(4)[0] + 0.45, 0, slot(4)[2] + 0.2]} scale={0.38 * persona(4) + 0.001} yaw={f / 20} shoulder={0.5} elbow={1.1} wrist={0.6} grip={0.3} />
      {Array.from({ length: 6 }, (_, i) => {
        const a = f / 22 + (i * Math.PI) / 3;
        const p5 = slot(5);
        return <mesh key={i} material={spark} position={[p5[0] + Math.cos(a) * 0.35, 2.05 + Math.sin(a * 1.3) * 0.12, p5[2] + Math.sin(a) * 0.35]} scale={0.018 * persona(5) + 0.0001}><sphereGeometry args={[1, 10, 8]} /></mesh>;
      })}
      {/* the empty place */}
      <mesh material={gapRing} position={[gap[0], 0.005, gap[2]]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.34, 0.4, 64]} /></mesh>
      <mesh material={beam} position={[gap[0], 1.6, gap[2]]}><cylinderGeometry args={[0.36, 0.42, 3.2, 40, 1, true]} /></mesh>
      <pointLight position={[gap[0], 0.4, gap[2]]} intensity={place * 4} distance={3} decay={2} color={C.neon} />
    </>
  );
};

/** Orbit position around the circle centre. */
const orbit = (deg: number, r: number, y: number): V3 => [CENTER[0] + Math.cos((deg * Math.PI) / 180) * r, y, CENTER[2] + Math.sin((deg * Math.PI) / 180) * r];
const toward = (k: number, d: number, y: number): V3 => {
  const p = slot(k);
  const dx = p[0] - CENTER[0], dz = p[2] - CENTER[2];
  const n = Math.hypot(dx, dz);
  return [CENTER[0] + (dx / n) * (R - d), y, CENTER[2] + (dz / n) * (R - d)];
};

export const S6Benefits: React.FC = () => {
  const f = useCurrentFrame();
  const end = SCENES.S6.durationInFrames;
  const fig = (k: number): V3 => [slot(k)[0], 1.3, slot(k)[2]];
  const keys: CamKey[] = [
    { f: 0, pos: orbit(90, 6.4, 2.6), at: [0, 1.0, -1.2], fov: 44 },
    ...(HAS_BENEFITS
      ? [
          { f: L("s6_b1") - 6, pos: orbit(88, 5.6, 2.5), at: [0, 1.0, -1.2] as V3, fov: 44, e: ease.linear },
          { f: L("s6_b6") + 30, pos: orbit(62, 5.4, 2.9), at: [0, 0.9, -1.2] as V3, fov: 44, e: ease.linear },
        ]
      : []),
    { f: L("s6_coder") - 4, pos: orbit(60, 5.4, 2.9), at: [0, 0.9, -1.2], fov: 44, e: ease.linear },
    { f: L("s6_coder") + 12, pos: toward(3, 2.55, 1.85), at: fig(3), fov: 50, e: ease.heavyInOut },
    { f: L("s6_engineer") - 4, pos: toward(3, 2.4, 1.82), at: fig(3), fov: 50, e: ease.linear },
    { f: L("s6_engineer") + 12, pos: toward(4, 2.55, 1.85), at: fig(4), fov: 50, e: ease.heavyInOut },
    { f: L("s6_curious") - 4, pos: toward(4, 2.4, 1.82), at: fig(4), fov: 50, e: ease.linear },
    { f: L("s6_curious") + 12, pos: toward(5, 2.55, 1.85), at: [slot(5)[0], 1.45, slot(5)[2]], fov: 50, e: ease.heavyInOut },
    { f: L("s6_place") - 6, pos: toward(5, 2.4, 1.82), at: [slot(5)[0], 1.45, slot(5)[2]], fov: 50, e: ease.linear },
    { f: L("s6_place") + 18, pos: orbit(90, 5.6, 3.4), at: [0, 0.6, -0.4], fov: 44, e: ease.heavyInOut },
    { f: end, pos: orbit(90, 5.0, 3.1), at: [0, 0.6, -0.4], fov: 44, e: ease.linear },
  ];
  const c = camAt(f, keys);
  const listOut = tween(f, L("s6_coder") - 10, L("s6_coder") - 2, 0, 1, ease.exit);
  return (
    <AbsoluteFill style={{ background: C.void }}>
      <Stage cam={{ pos: c.pos, at: c.at, fov: c.fov }} exposure={1.05} env={0.3} fog={[C.void, 4.5, 12.5]}>
        <Circle f={f} />
      </Stage>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(8,5,20,0.85) 0%, rgba(8,5,20,0.55) 30%, transparent 48%)` }} />
      {HAS_BENEFITS && <Title
        lines={[[{ t: "WHAT" }, { t: "DOES" }, { t: "SPARC" }], [{ t: "MEAN" }, { t: "FOR" }, { t: "YOU?", c: C.neon }]]}
        at={L("s6_question")}
        step={3}
        size={92}
        y={380}
        exitAt={L("s6_b1") - 10}
      />}
      {/* benefits: one at a time, building a list */}
      <div style={{ position: "absolute", top: 360, left: 90, opacity: 1 - listOut }}>
        {HAS_BENEFITS && BENEFITS.map((b, i) => {
          const a = L(b.m);
          const p = tween(f, a, a + 12, 0, 1, ease.typeIn);
          const next = i < BENEFITS.length - 1 ? L(BENEFITS[i + 1].m) : 1e9;
          const current = f >= a && f < next + 4;
          if (f < a - 1) return null;
          return (
            <div key={b.t} style={{ display: "flex", alignItems: "center", gap: 22, height: 84, overflow: "hidden" }}>
              <div style={{ width: 6, height: 52, background: current ? C.neon : "rgba(180,76,255,0.35)", boxShadow: current ? `0 0 14px ${C.neon}` : undefined, transform: `scaleY(${p})` }} />
              <div
                style={{
                  fontFamily: F.display, fontWeight: 700, fontSize: 62, letterSpacing: "-0.01em",
                  color: current ? C.white : "rgba(245,243,255,0.5)", transform: `translateY(${(1 - p) * 100}%)`,
                }}
              >
                {b.t}
              </div>
            </div>
          );
        })}
      </div>
      {/* personas */}
      {PERSONAS.map((p, i) => {
        const a = L(p.m);
        const b = i < 2 ? L(PERSONAS[i + 1].m) : L("s6_place");
        if (f < a - 2 || f > b + 6) return null;
        const inP = tween(f, a, a + 12, 0, 1, ease.typeIn);
        const outP = tween(f, b - 4, b + 4, 0, 1, ease.exit);
        const [w1, w2] = p.t.split(" ");
        return (
          <div key={p.t} style={{ position: "absolute", top: 400, width: "100%", textAlign: "center", opacity: 1 - outP }}>
            <div style={{ overflow: "hidden" }}>
              <div style={{ fontFamily: F.display, fontWeight: 700, fontSize: 96, lineHeight: 1.0, color: C.white, transform: `translateY(${(1 - inP) * 100}%)` }}>
                {w1}
                <br />
                <span style={{ color: i === 2 ? C.magenta : C.neon }}>{w2}</span>
              </div>
            </div>
          </div>
        );
      })}
      <Title
        lines={[[{ t: "THERE'S" }, { t: "A" }, { t: "PLACE" }], [{ t: "FOR" }, { t: "YOU.", c: C.neon }]]}
        at={L("s6_place")}
        step={3}
        size={92}
        y={400}
        exitAt={end - 8}
        exitDur={8}
      />
      <Vignette strength={0.5} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};
