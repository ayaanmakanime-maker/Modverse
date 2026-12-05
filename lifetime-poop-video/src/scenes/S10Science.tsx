// SCENE 10 — The real science. A softer, wonder-filled tone: a glass "see-through Bob" shows
// the digestive tract (food in, nutrients and water absorbed), a hero poop is labelled with
// what it is actually made of, then a kidney zooms into a nephron (filter -> reabsorb water &
// salts -> urea leaves as urine). Finally, the whole system, which would "fall apart" without it.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill } from "remotion";
import { Stage, Cam, camPath } from "../components/three/Stage";
import { mat } from "../components/three/Toon";
import { Poop, blob, PEE } from "../components/three/props";
import { cues, useT } from "../lib/timeline";
import { clamp, easeInOut, mulberry32 } from "../lib/math";
import { Pin, Footnote, Flash, PopText } from "../components/overlay";
import { makeProjector } from "../lib/projection";

const C = cues("science");
const B = C.beat;
type V3 = [number, number, number];
const v = (p: V3) => new THREE.Vector3(...p);

// ---- the see-through body ------------------------------------------------------------------
const ESO: V3[] = [[0, 4.95, 0.25], [0, 4.4, 0.32], [0.12, 3.9, 0.38]];
const STOMACH: V3 = [0.35, 3.5, 0.38];
const SMALL: V3[] = [[0.05, 3.15, 0.45], [-0.5, 2.98, 0.5], [0.5, 2.8, 0.5], [-0.5, 2.62, 0.5], [0.5, 2.44, 0.5], [-0.5, 2.26, 0.5], [0.2, 2.1, 0.5]];
const LARGE: V3[] = [[-0.78, 1.95, 0.34], [-0.82, 2.6, 0.32], [-0.8, 3.15, 0.3], [0, 3.25, 0.3], [0.8, 3.15, 0.3], [0.84, 2.5, 0.32], [0.75, 1.95, 0.34], [0.2, 1.72, 0.3], [0, 1.45, 0.22]];
const GUT: V3[] = [...ESO, STOMACH, ...SMALL, ...LARGE];

const Tube: React.FC<{ pts: V3[]; r: number; color: string; opacity?: number; glow?: number }> = ({ pts, r, color, opacity = 1, glow = 0 }) => {
  const geo = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(v)), pts.length * 14, r, 14, false), [r]);
  return <mesh geometry={geo} material={mat(color, 0.35, 0, { clearcoat: 0.6, transparent: opacity < 1, opacity, emissive: color, emissiveIntensity: glow })} castShadow />;
};

const Body: React.FC<{ t: number; explode: number; glow: number; flow: boolean }> = ({ t, explode, glow, flow }) => {
  const glass = mat("#bfe9ff", 0.05, 0, { transparent: true, opacity: 0.17, clearcoat: 1, depthWrite: false, side: THREE.DoubleSide });
  const rim = mat("#8fd6ff", 0.2, 0, { transparent: true, opacity: 0.1, depthWrite: false, side: THREE.BackSide, emissive: "#7fd0ff", emissiveIntensity: 0.6 });
  const gut = useMemo(() => new THREE.CatmullRomCurve3(GUT.map(v)), []);
  const smallC = useMemo(() => new THREE.CatmullRomCurve3(SMALL.map(v)), []);
  const largeC = useMemo(() => new THREE.CatmullRomCurve3(LARGE.map(v)), []);
  const tex = useMemo(() => blob(), []);
  const ex = (d: V3): V3 => [d[0] * explode, d[1] * explode, d[2] * explode];
  const beat = 1 + 0.08 * Math.max(0, Math.sin(t * 7.5)) ** 8;
  const foodT = B("food"), nut = B("nutrients"), water = B("water");
  return (
    <group>
      {/* shell */}
      <group position={ex([0, 1.2, 0])} rotation={[0, 0, explode * 0.3]}>
        <mesh material={glass} position={[0, 5.25, 0]} scale={0.78}><sphereGeometry args={[1, 32, 24]} /></mesh>
        <mesh material={rim} position={[0, 5.25, 0]} scale={0.8}><sphereGeometry args={[1, 32, 24]} /></mesh>
      </group>
      <mesh material={glass} position={[0, 3.0, 0]} scale={[1.18, 1, 0.8]}><capsuleGeometry args={[1, 1.6, 8, 28]} /></mesh>
      <mesh material={rim} position={[0, 3.0, 0]} scale={[1.21, 1.02, 0.83]}><capsuleGeometry args={[1, 1.6, 8, 28]} /></mesh>
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh material={glass} position={[s * (1.62 + explode * 1.2), 3.3 - explode * 0.6, 0]} rotation={[0, 0, s * (0.16 + explode * 0.6)]} scale={[0.3, 0.9, 0.3]}><capsuleGeometry args={[1, 1.6, 6, 16]} /></mesh>
          <mesh material={glass} position={[s * (0.5 + explode * 0.4), 0.9 - explode * 0.3, 0]} rotation={[0, 0, s * explode * 0.4]} scale={[0.38, 0.62, 0.38]}><capsuleGeometry args={[1, 1.6, 6, 16]} /></mesh>
        </group>
      ))}
      {/* organs */}
      <group position={ex([0.0, 0.4, 0.8])}>
        <Tube pts={ESO} r={0.08} color="#f8a5b8" glow={glow * 0.4} />
        <mesh material={mat("#f48fb1", 0.35, 0, { clearcoat: 0.6, emissive: "#f48fb1", emissiveIntensity: glow * 0.4 })} position={STOMACH} rotation={[0, 0, -0.6]} scale={[0.5, 0.36, 0.32]}><sphereGeometry args={[1, 24, 16]} /></mesh>
      </group>
      <group position={ex([0.6, -0.3, 1.2])} rotation={[0, 0, explode * -0.4]}><Tube pts={SMALL} r={0.11} color="#ffab91" glow={glow * 0.4} /></group>
      <group position={ex([-0.8, -0.5, 1.0])} rotation={[0, 0, explode * 0.3]}><Tube pts={LARGE} r={0.15} color="#c98b67" glow={glow * 0.4} /></group>
      <group position={ex([0, 0.8, -1.0])}>
        <mesh material={mat("#e53935", 0.3, 0, { clearcoat: 0.8, emissive: "#ff1744", emissiveIntensity: 0.2 + glow * 0.5 })} position={[-0.3, 4.05, 0.25]} scale={0.24 * beat}><sphereGeometry args={[1, 20, 14]} /></mesh>
      </group>
      <group position={ex([0, -0.2, -1.4])}>
        {[-1, 1].map((s) => (
          <group key={s} position={[s * (0.68 + explode * 0.6), 3.05, -0.38]} rotation={[0, 0, s * 0.2]}>
            <mesh material={mat("#b5523b", 0.4, 0, { clearcoat: 0.6, emissive: "#ff5a3c", emissiveIntensity: glow * 0.6 })} scale={[0.2, 0.34, 0.17]}><sphereGeometry args={[1, 20, 16]} /></mesh>
          </group>
        ))}
        {[-1, 1].map((s) => <Tube key={`u${s}`} pts={[[s * 0.6, 2.85, -0.3], [s * 0.42, 2.2, -0.05], [s * 0.15, 1.65, 0.15]]} r={0.025} color="#ffe082" />)}
        <mesh material={mat(PEE, 0.15, 0, { transparent: true, opacity: 0.85, clearcoat: 1, emissive: "#e0a000", emissiveIntensity: 0.2 + glow * 0.4 })} position={[0, 1.55, 0.22]} scale={[0.26, 0.22, 0.22]}><sphereGeometry args={[1, 20, 14]} /></mesh>
      </group>
      {/* food travelling the tract, nutrients & water leaving it */}
      {flow && t > foodT - 0.3 ? Array.from({ length: 9 }, (_, i) => {
        const u = clamp((t - foodT + 0.3 - i * 0.22) * 0.2);
        if (u <= 0 || u >= 0.98) return null;
        const p = gut.getPointAt(u);
        return <mesh key={i} material={mat(["#8d6e63", "#ffb74d", "#aed581"][i % 3], 0.5)} position={[p.x, p.y, p.z + 0.05]} scale={0.09 - u * 0.03}><sphereGeometry args={[1, 10, 8]} /></mesh>;
      }) : null}
      {flow ? [[nut, smallC, "#7CFC9A", 14], [water, largeC, "#4fc3f7", 12]].map(([t0, curve, color, n], k) => (t > (t0 as number) ? Array.from({ length: n as number }, (_, i) => {
        const ph = ((t - (t0 as number)) * 0.9 + i / (n as number)) % 1;
        const p = (curve as THREE.CatmullRomCurve3).getPointAt((i * 0.618) % 1);
        const dir = new THREE.Vector3(p.x, 0, 0.6).normalize();
        return (
          <sprite key={`${k}-${i}`} position={[p.x + dir.x * ph * 0.9, p.y + ph * 0.25, p.z + 0.2 + dir.z * ph * 0.5]} scale={0.16}>
            <spriteMaterial map={tex} color={color as string} transparent opacity={(1 - ph) * 0.95} depthWrite={false} />
          </sprite>
        );
      }) : null)) : null}
    </group>
  );
};

// ---- poop composition ---------------------------------------------------------------------
export const Bacterium: React.FC<{ p: V3; rot: number; c: string }> = ({ p, rot, c }) => (
  <group position={p} rotation={[0, 0, rot]}>
    <mesh material={mat(c, 0.4, 0, { clearcoat: 0.8 })} scale={[0.13, 0.26, 0.13]}><capsuleGeometry args={[1, 1, 6, 12]} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} material={mat("#ffffff", 0.2)} position={[s * 0.05, 0.12, 0.11]} scale={0.04}><sphereGeometry args={[1, 8, 6]} /></mesh>)}
    {[-1, 1].map((s) => <mesh key={`p${s}`} material={mat("#111", 0.2)} position={[s * 0.05, 0.12, 0.145]} scale={0.02}><sphereGeometry args={[1, 6, 4]} /></mesh>)}
  </group>
);

// ---- kidney & nephron ----------------------------------------------------------------------
function kidneyFace() {
  const c = document.createElement("canvas"); c.width = 512; c.height = 512;
  const g = c.getContext("2d")!;
  g.fillStyle = "#c0634a"; g.beginPath(); g.ellipse(256, 256, 250, 250, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = "#d9826a"; g.beginPath(); g.ellipse(256, 256, 215, 215, 0, 0, Math.PI * 2); g.fill();
  for (let i = 0; i < 9; i++) {
    const a = -Math.PI * 0.85 + (i / 8) * Math.PI * 1.7;
    g.fillStyle = "#9e3b2c"; g.beginPath();
    g.moveTo(256 + Math.cos(a - 0.17) * 200, 256 + Math.sin(a - 0.17) * 200);
    g.lineTo(256 + Math.cos(a + 0.17) * 200, 256 + Math.sin(a + 0.17) * 200);
    g.lineTo(256 + Math.cos(a) * 95, 256 + Math.sin(a) * 95); g.fill();
  }
  g.fillStyle = "#f6d36b"; g.beginPath(); g.ellipse(300, 256, 80, 60, 0, 0, Math.PI * 2); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

const GLOM: V3 = [-1.6, 2.6, 0];
const TUBULE: V3[] = [[-1.0, 2.75, 0], [0.2, 3.0, 0], [0.9, 2.6, 0], [0.9, 1.2, 0], [1.1, 0.3, 0], [1.5, 1.2, 0], [1.55, 2.7, 0], [2.3, 3.0, 0], [2.6, 2.4, 0], [2.6, -0.8, 0]];
const VESSEL_IN: V3[] = [[-4.5, 2.2, 0], [-3.0, 2.4, 0], [-1.9, 2.55, 0]];
const CAPILLARY: V3[] = [[-1.4, 2.25, 0.2], [0.3, 2.45, 0.35], [0.55, 1.2, 0.35], [0.8, 0.0, 0.35], [1.4, -0.1, 0.35], [1.9, 1.2, 0.35], [2.1, 2.2, 0.35], [3.6, 2.3, 0.35], [4.6, 2.0, 0.3]];

const Nephron: React.FC<{ t: number }> = ({ t }) => {
  const tubC = useMemo(() => new THREE.CatmullRomCurve3(TUBULE.map(v)), []);
  const capC = useMemo(() => new THREE.CatmullRomCurve3(CAPILLARY.map(v)), []);
  const inC = useMemo(() => new THREE.CatmullRomCurve3(VESSEL_IN.map(v)), []);
  const glom = useMemo(() => { const r = mulberry32(5); return Array.from({ length: 22 }, () => { const u = r() * 2 - 1, a = r() * 6.283, s = Math.sqrt(1 - u * u); return [s * Math.cos(a) * 0.42, u * 0.42, s * Math.sin(a) * 0.42, r()] as const; }); }, []);
  const filter = B("filter"), reab = B("reabsorb"), urea = B("urea");
  const tex = useMemo(() => blob(), []);
  const rbc = (i: number, curve: THREE.CatmullRomCurve3, speed: number, n: number) => {
    const u = ((t * speed + i / n) % 1);
    const p = curve.getPointAt(u);
    return <mesh key={i} material={mat("#d32f2f", 0.4, 0, { clearcoat: 0.6 })} position={p} rotation={[0.6, i, 0.3]} scale={[0.13, 0.05, 0.13]}><sphereGeometry args={[1, 14, 8]} /></mesh>;
  };
  return (
    <group>
      <Tube pts={VESSEL_IN} r={0.2} color="#e57373" opacity={0.55} />
      <Tube pts={CAPILLARY} r={0.13} color="#ef9a9a" opacity={0.5} />
      <Tube pts={TUBULE} r={0.24} color="#ffe9a8" opacity={0.42} />
      {/* glomerulus inside Bowman's capsule */}
      <group position={GLOM}>
        {glom.map(([x, y, z, s], i) => <mesh key={i} material={mat("#e53935", 0.35, 0, { clearcoat: 0.6 })} position={[x, y, z]} rotation={[s * 3, s * 5, 0]} scale={0.16}><torusGeometry args={[1, 0.35, 8, 16]} /></mesh>)}
        <mesh material={mat("#fff3c4", 0.1, 0, { transparent: true, opacity: 0.28, depthWrite: false, side: THREE.DoubleSide })} scale={0.78}><sphereGeometry args={[1, 28, 20, 0.6, Math.PI * 2 - 1.2]} /></mesh>
      </group>
      {/* blood cells flowing in and on */}
      {Array.from({ length: 6 }, (_, i) => rbc(i, inC, 0.5, 6))}
      {Array.from({ length: 12 }, (_, i) => rbc(i, capC, 0.18, 12))}
      {/* filtrate in the tubule: water (blue), salts (white cubes), urea (yellow) */}
      {t > filter ? Array.from({ length: 16 }, (_, i) => {
        const u = ((t - filter) * 0.16 + i / 16) % 1;
        const kind = i % 3; // 0 water, 1 salt, 2 urea
        const p = tubC.getPointAt(u);
        // after "reabsorb", water & salt leave the tubule toward the capillary in the middle stretch
        const leave = t > reab && kind !== 2 && u > 0.25 && u < 0.75 ? clamp((u - 0.25) / 0.1) : 0;
        if (kind !== 2 && t > reab && u >= 0.75) return null;
        const q = capC.getPointAt(Math.min(0.99, u));
        const pos: V3 = [p.x + (q.x - p.x) * leave, p.y + (q.y - p.y) * leave, p.z + (q.z - p.z) * leave + 0.05];
        if (kind === 1) return <mesh key={i} material={mat("#ffffff", 0.3)} position={pos} rotation={[i, i * 2, 0]} scale={0.09}><boxGeometry /></mesh>;
        const golden = kind === 2 && t > urea && u > 0.8;
        return <mesh key={i} material={mat(kind === 0 ? "#4fc3f7" : golden ? PEE : "#fdd835", 0.2, 0, { clearcoat: 1, emissive: kind === 2 ? "#ffb300" : "#000000", emissiveIntensity: kind === 2 ? 0.4 : 0 })} position={pos} scale={kind === 0 ? 0.09 : 0.1}><sphereGeometry args={[1, 10, 8]} /></mesh>;
      }) : null}
      {/* reabsorption arrows */}
      {t > reab ? [[0.85, 2.0], [1.5, 1.6], [0.95, 0.9]].map(([x, y], i) => (
        <sprite key={i} position={[x - 0.15, y, 0.45]} scale={0.5 + 0.1 * Math.sin(t * 6 + i)}>
          <spriteMaterial map={tex} color="#4fc3f7" transparent opacity={0.55} depthWrite={false} />
        </sprite>
      )) : null}
      {/* collecting drop of urine at the bottom */}
      {t > urea ? <mesh material={mat(PEE, 0.1, 0, { clearcoat: 1, emissive: "#e0a000", emissiveIntensity: 0.3 })} position={[2.6, -1.1 - ((t - urea) * 0.6) % 0.8, 0]} scale={[0.16, 0.22, 0.16]}><sphereGeometry args={[1, 16, 12]} /></mesh> : null}
    </group>
  );
};

export const Science: React.FC = () => {
  const t = useT();
  const foodT = B("food"), kidneyT = B("kidney"), filter = B("filter"), reab = B("reabsorb"), urea = B("urea"), wide = B("wide");
  const compT = C.line("c3").words[0].start - 0.07; // "What remains is..."
  const phase = t < compT ? "gut" : t < kidneyT ? "poop" : t < filter - 0.1 ? "kidney" : t < wide ? "nephron" : "whole";
  const kidneyTex = useMemo(() => kidneyFace(), []);
  const bact = useMemo(() => { const r = mulberry32(31); return Array.from({ length: 10 }, (_, i) => ({ a: r() * 6.28, r: 1.5 + r() * 0.6, y: 0.4 + r() * 1.6, s: 0.6 + r() * 0.6, c: ["#81c784", "#4db6ac", "#aed581", "#9575cd"][i % 4] })); }, []);
  let cam: Cam;
  let content: React.ReactNode;
  let overlay: React.ReactNode = null;
  if (phase === "gut") {
    const keys: [number, Cam][] = [
      [0, { position: [3.5, 4.2, 15], lookAt: [0, 3.4, 0], fov: 44 }],
      [foodT - 0.2, { position: [1.6, 3.6, 8.5], lookAt: [0, 3.1, 0.3], fov: 42 }],
      [compT, { position: [1.1, 3.1, 7.0], lookAt: [0, 2.9, 0.3], fov: 42 }],
    ];
    cam = camPath(t, keys);
    content = <Body t={t} explode={0} glow={0.15 + 0.1 * Math.sin(t * 2)} flow />;
    const P = makeProjector(cam);
    const st = P([0.45, 3.5, 0.75]), sm = P([0.4, 2.6, 0.95]), lg = P([-0.85, 2.7, 0.7]);
    overlay = (
      <>
        <Pin t={t} at={foodT + 0.3} until={compT} x={st.x} y={st.y} dx={170} dy={-120} size={32} color="#f48fb1">STOMACH</Pin>
        <Pin t={t} at={B("nutrients")} until={compT} x={sm.x} y={sm.y} dx={60} dy={150} size={30} color="#7CFC9A">SMALL INTESTINE · nutrients</Pin>
        <Pin t={t} at={B("water")} until={compT} x={lg.x} y={lg.y} dx={120} dy={-250} size={30} color="#4fc3f7">LARGE INTESTINE · water</Pin>
      </>
    );
  } else if (phase === "poop") {
    const k = (t - compT) / (kidneyT - compT);
    cam = { position: [Math.sin(k * 0.8 - 0.4) * 9.5, 2.9, Math.cos(k * 0.8 - 0.4) * 9.5], lookAt: [0, 1.3, 0], fov: 40 };
    content = (
      <>
        <mesh material={mat("#e8f4f8", 0.3, 0, { clearcoat: 0.5 })} position={[0, -0.25, 0]} scale={[1.6, 0.5, 1.6]} receiveShadow castShadow><cylinderGeometry args={[1, 1.1, 1, 40]} /></mesh>
        <Poop position={[0, 0, 0]} scale={2.4} face rotation={[0, t * 0.3, 0]} squash={1 + Math.sin(t * 5) * 0.02} />
        {t > C.word("c3", "bacteria") ? bact.map((b, i) => <Bacterium key={i} p={[Math.cos(b.a + t * 0.6) * b.r, b.y + Math.sin(t * 2 + i) * 0.1, Math.sin(b.a + t * 0.6) * b.r]} rot={Math.sin(t * 3 + i) * 0.5} c={b.c} />) : null}
        {t > C.word("c3", "water") ? Array.from({ length: 8 }, (_, i) => <mesh key={i} material={mat("#4fc3f7", 0.05, 0, { clearcoat: 1, transparent: true, opacity: 0.85 })} position={[Math.cos(i * 0.8 - t) * 1.2, 2.8 + ((t * 0.5 + i / 8) % 1) * 0.8, Math.sin(i * 0.8 - t) * 1.2]} scale={[0.08, 0.11, 0.08]}><sphereGeometry args={[1, 10, 8]} /></mesh>) : null}
      </>
    );
    const P = makeProjector(cam);
    const top = P([0, 2.4, 0]), mid = P([0.8, 1.2, 0]), low = P([-0.8, 0.8, 0]), base = P([-1.0, 0.5, 0.5]);
    overlay = (
      <>
        <Pin t={t} at={C.word("c3", "water")} until={kidneyT} x={top.x} y={top.y} dx={0} dy={-170} size={38} color="#4fc3f7">≈ 75% WATER</Pin>
        <Pin t={t} at={C.word("c3", "bacteria")} until={kidneyT} x={mid.x} y={mid.y} dx={90} dy={-110} size={32} color="#81c784">BACTERIA</Pin>
        <Pin t={t} at={C.word("c3", "undigested")} until={kidneyT} x={low.x} y={low.y} dx={-60} dy={-150} size={30} color="#ffcc80">UNDIGESTED FIBRE</Pin>
        <Pin t={t} at={C.word("c3", "substances")} until={kidneyT} x={base.x} y={base.y} dx={90} dy={-90} size={28} color="#ffffff">CELLS, BILE PIGMENTS & MORE</Pin>
        <Footnote t={t} at={C.word("c3", "water") + 0.3} until={kidneyT} y={1240}>Median faecal water content ≈ 75% (Rose et al. 2015)</Footnote>
      </>
    );
  } else if (phase === "kidney") {
    const k = easeInOut(clamp((t - kidneyT) / (filter - 0.1 - kidneyT)));
    cam = { position: [0.4, 0.2, 7 - k * 5.6], lookAt: [0.4, 0, 0], fov: 42 };
    content = (
      <group rotation={[0, 0, 0.15]}>
        <mesh material={mat("#b5523b", 0.4, 0, { clearcoat: 0.6 })} scale={[1.5, 2.3, 1.1]}><sphereGeometry args={[1, 40, 24, Math.PI, Math.PI]} /></mesh>
        <mesh position={[0, 0, 0.002]} scale={[1.5, 2.3, 1]}><circleGeometry args={[1, 48]} /><meshStandardMaterial map={kidneyTex} roughness={0.6} /></mesh>
        <mesh material={mat("#ffe082", 0.3)} position={[1.6, 0, -0.3]} rotation={[0, 0, Math.PI / 2]} scale={[0.15, 1.2, 0.15]}><cylinderGeometry args={[1, 1, 1, 12]} /></mesh>
      </group>
    );
    overlay = <PopText t={t} at={kidneyT + 0.1} until={filter} y={300} size={80} color="#fff">KIDNEY</PopText>;
  } else if (phase === "nephron") {
    const k = clamp((t - filter) / (wide - filter));
    cam = { position: [0.4 + k * 0.4, 1.4, 10.5 - k * 0.6], lookAt: [0.4, 1.2, 0], fov: 46 };
    content = <Nephron t={t} />;
    const P = makeProjector(cam);
    const g = P(GLOM), tb = P([1.2, 1.3, 0]), out = P([2.6, -0.9, 0]);
    overlay = (
      <>
        <PopText t={t} at={filter - 0.1} until={wide} y={230} size={58} color="#fff">NEPHRON · THE FILTER UNIT</PopText>
        <Pin t={t} at={filter + 0.1} until={wide} x={g.x} y={g.y} dx={190} dy={-260} size={32} color="#ef5350">1 · FILTER THE BLOOD</Pin>
        <Pin t={t} at={reab} until={wide} x={tb.x} y={tb.y} dx={-60} dy={-330} size={30} color="#4fc3f7">2 · REABSORB WATER & SALTS</Pin>
        <Pin t={t} at={urea} until={wide} x={out.x} y={out.y} dx={-200} dy={60} size={32} color="#ffd43b">3 · UREA → URINE</Pin>
      </>
    );
  } else {
    const k = easeInOut(clamp((t - wide) / 1.6));
    const fall = C.word("c5", "fall");
    const explode = easeInOut(clamp((t - fall) / 0.5)) * 0.9;
    cam = { position: [2.4 - k * 1.4, 3.6, 9 + k * 6], lookAt: [0, 3.0, 0], fov: 46 };
    content = <Body t={t} explode={explode} glow={0.5 + 0.3 * Math.sin(t * 4)} flow={false} />;
  }
  return (
    <AbsoluteFill>
      <Stage cam={cam} sky={{ top: "#0d3b66", mid: "#2a7fa8", bot: "#9fd8e8" }} sun={{ position: [5, 12, 10], target: [0, 2, 0], intensity: 2.0, size: 10 }}
        hemi={{ sky: "#e0f4ff", ground: "#2a5a70", intensity: 1.3 }} ambient={0.35} focus={null} bloom={0.16}>
        {content}
      </Stage>
      {overlay}
      <Flash t={t} at={compT} dur={0.3} color="#bfe9ff" peak={0.6} />
      <Flash t={t} at={kidneyT} dur={0.3} color="#bfe9ff" peak={0.6} />
      <Flash t={t} at={filter - 0.1} dur={0.35} color="#ffffff" peak={0.8} />
      <Flash t={t} at={wide} dur={0.3} color="#bfe9ff" peak={0.6} />
    </AbsoluteFill>
  );
};
