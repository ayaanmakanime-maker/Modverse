// SCENE 3 — Daily production. Prof. Poopstein's lab: a poop plops onto a digital scale
// (128 g), a measuring jug fills to 1.4 L, Bob shrugs, a giant calculator crashes down,
// maths symbols explode, the professor puts on his goggles.
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import * as THREE from "three";
import { Stage, Cam, shakeAt } from "../components/three/Stage";
import { Toon, BOB, PROF, FACES, mat } from "../components/three/Toon";
import { Poop, Ground, Sign, LiveSign, textTexture, peeMat, glassMat, chromeMat, Puffs } from "../components/three/props";
import { cues, useT, FACTS } from "../lib/timeline";
import { clamp, easeInOut, easeOutBack, mulberry32, ramp } from "../lib/math";
import { Pin, PopText, Footnote, Flash } from "../components/overlay";
import { makeProjector } from "../lib/projection";
import { DISPLAY } from "../lib/fonts";

const C = cues("lab");
const B = C.beat;
const SYMS = ["+", "×", "=", "÷", "%", "π", "Σ", "√", "365", "80", "128", "∞", "?!", "×", "+", "="];

const Symbols: React.FC<{ t: number; t0: number; origin: [number, number, number] }> = ({ t, t0, origin }) => {
  const parts = useMemo(() => { const r = mulberry32(31); return SYMS.concat(SYMS).map((s, i) => ({ s, v: [(r() - 0.5) * 9, 4 + r() * 6, 1 + r() * 5], spin: r(), c: ["#ffd43b", "#69f0ae", "#40c4ff", "#ff5252", "#e040fb", "#ffffff"][i % 6] })); }, []);
  const dt = t - t0;
  if (dt < 0 || dt > 3.2) return null;
  return (
    <group>
      {parts.map((p, i) => {
        const tex = textTexture([p.s], { w: 160, h: 160, fg: p.c, font: DISPLAY, stroke: "#1b0f08", size: 110 });
        const x = origin[0] + p.v[0] * dt * 0.8, y = origin[1] + p.v[1] * dt * 0.8 - 3.2 * dt * dt, z = origin[2] + p.v[2] * dt * 0.6;
        return <sprite key={i} position={[x, Math.max(0.3, y), z]} scale={0.9 + p.spin * 0.6}><spriteMaterial map={tex} transparent depthWrite={false} opacity={1 - ramp(dt, 2.4, 3.2)} rotation={dt * (p.spin - 0.5) * 4} /></sprite>;
      })}
    </group>
  );
};

const Chalkboard: React.FC = () => {
  const tex = useMemo(() => {
    const c = document.createElement("canvas"); c.width = 1024; c.height = 512;
    const g = c.getContext("2d")!;
    g.fillStyle = "#24463a"; g.fillRect(0, 0, 1024, 512);
    g.strokeStyle = "#8d6e63"; g.lineWidth = 26; g.strokeRect(0, 0, 1024, 512);
    g.fillStyle = "rgba(255,255,255,0.88)"; g.font = `64px ${DISPLAY}`;
    g.fillText("POOP = ∫ FOOD dt", 70, 120);
    g.font = `46px ${DISPLAY}`;
    g.fillText("128 g / day ?", 90, 220); g.fillText("1.4 L / day ?", 90, 290);
    g.fillText("x 365 x 80 = ???", 90, 380);
    g.strokeStyle = "rgba(255,255,255,0.8)"; g.lineWidth = 6;
    for (let i = 0; i < 3; i++) { g.beginPath(); g.ellipse(780, 330 - i * 52, 120 - i * 32, 34 - i * 4, 0, 0, Math.PI * 2); g.stroke(); }
    g.beginPath(); g.moveTo(760, 200); g.lineTo(790, 150); g.lineTo(800, 210); g.stroke();
    g.fillStyle = "#ffd43b"; g.font = `40px ${DISPLAY}`; g.fillText("!!!", 900, 140);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }, []);
  return <mesh position={[0, 4.3, -4.9]}><planeGeometry args={[6, 3]} /><meshStandardMaterial map={tex} roughness={0.9} /></mesh>;
};

const Flask: React.FC<{ p: [number, number, number]; c: string; s?: number }> = ({ p, c, s = 1 }) => (
  <group position={p} scale={s}>
    <mesh material={mat(c, 0.1, 0, { emissive: c, emissiveIntensity: 0.5, transparent: true, opacity: 0.85 })} position={[0, 0.25, 0]} scale={0.24}><sphereGeometry args={[1, 16, 12]} /></mesh>
    <mesh material={glassMat()} position={[0, 0.55, 0]} scale={[0.07, 0.3, 0.07]}><cylinderGeometry args={[1, 1, 1, 10]} /></mesh>
  </group>
);

export const Lab: React.FC = () => {
  const t = useT();
  const drop = B("drop"), plop = B("plop"), pour = B("pour"), full = B("full"), shrug = B("shrug"), calc = B("calc"), land = B("calcLand"), gog = B("goggles");
  const profX = -6 + easeInOut(clamp(t / 1.6)) * 6;
  const profWalking = t < 1.6;
  const pk = clamp((t - drop) / (plop - drop));
  const poopY = t < plop ? 1.75 + 5 * (1 - pk * pk) : 1.75;
  const pa = t - plop;
  const psq = t < plop ? 1.2 : 1 - 0.35 * Math.exp(-pa * 8) * Math.cos(pa * 25);
  const grams = Math.round(FACTS.assumptions.fecesGPerDay * easeInOut(clamp((t - B("scale")) / 0.6)));
  const level = clamp((t - pour) / (full - pour));
  const litres = (FACTS.assumptions.urineLPerDay * level).toFixed(1);
  const ck = clamp((t - calc) / (land - calc));
  const calcY = t < land ? 12 - 11.2 * ck * ck : 0.8 + Math.max(0, Math.sin((t - land) * 9) * 0.5 * Math.exp(-(t - land) * 5));
  const shake = shakeAt(t, [land], 0.9, 3) + shakeAt(t, [plop], 0.12, 6);
  const goggles = t > gog + 0.3;

  let cam: Cam;
  if (t < 2.3) cam = { position: [0.2 - t * 0.1, 3.3, 11 - t * 0.5], lookAt: [0.1, 2.3, -0.6], fov: 42 };
  else if (t < 3.1) cam = { position: [-0.7, 2.6, 2.5], lookAt: [-1.0, 1.85, -0.4], fov: 36 };
  else if (t < 6.0) cam = { position: [0.2 + (t - 3.1) * 0.04, 2.45, 2.4], lookAt: [1.0, 2.0, -0.4], fov: 36 };
  else if (t < calc - 0.1) cam = { position: [3.0, 2.9, 8.4], lookAt: [1.7, 2.1, 1.2], fov: 38 };
  else if (t < gog - 0.3) { const k = clamp((t - calc) / 2.5); cam = { position: [0, 3.9 + k * 0.5, 12 + k], lookAt: [0, 2.3, -0.2], fov: 46 }; }
  else { const k = easeInOut(clamp((t - gog + 0.3) / 1.6)); cam = { position: [profX + 0.2, 3.0, 3.6 - k * 0.9], lookAt: [profX, 2.85, -1.8], fov: 32 }; }
  const proj = makeProjector(cam);
  const sp = proj([-1.0, 1.9, -0.4]), jp = proj([1.0, 2.3, -0.4]);
  const profTalk = C.mouth("prof", t);
  const bobFace = t > shrug - 0.2 && t < calc ? FACES.meh : t >= calc ? { ...FACES.shock, look: [0, 0.3] as [number, number] } : FACES.happy;
  const shrugK = clamp(Math.sin(clamp((t - shrug) / 1.4) * Math.PI) * 1.5);
  return (
    <AbsoluteFill>
      <Stage cam={cam} shake={shake} background="#5fb8cc" fog={{ color: "#6cc0d2", near: 30, far: 80 }}
        sun={{ position: [5, 12, 8], target: [0, 0, -1], intensity: 2.4, size: 10 }} hemi={{ sky: "#ffffff", ground: "#7a8a94", intensity: 0.75 }} ambient={0.18}
        focus={t < calc - 0.1 || t > gog - 0.3 ? cam.lookAt : null} bloom={0.12}>
        <Ground kind="lab" rep={14} size={60} />
        <mesh position={[0, 5, -5]} receiveShadow><planeGeometry args={[40, 10]} /><meshStandardMaterial color="#4fb0c6" roughness={0.8} /></mesh>
        <mesh position={[0, 0.6, -4.95]}><planeGeometry args={[40, 1.2]} /><meshStandardMaterial color="#37474f" roughness={0.6} /></mesh>
        <Chalkboard />
        <Sign lines={["PROF. POOPSTEIN'S", "LABORATORY"]} w={5} h={1.2} bg="#5e35b1" fg="#fff" border="#ffd43b" position={[0, 6.6, -4.9]} />
        <Sign lines={["DAYS WITHOUT", "AN INCIDENT: 0"]} w={2.8} h={1.4} bg="#fff" fg="#c62828" border="#c62828" position={[3.3, 2.6, -4.9]} />
        {[[-4.6, 2.6], [-4.6, 4.0], [4.6, 4.2]].map(([x, y], i) => (
          <group key={i}>
            <mesh material={mat("#8d6e63", 0.7)} position={[x, y, -4.6]} scale={[3, 0.12, 0.7]} castShadow><boxGeometry /></mesh>
            {[0, 1, 2, 3].map((j) => <Flask key={j} p={[x - 1.1 + j * 0.75, y + 0.06, -4.5]} c={["#69f0ae", "#e040fb", "#40c4ff", "#ffd43b"][(i + j) % 4]} s={0.9 + ((i + j) % 2) * 0.3} />)}
          </group>
        ))}
        {/* bench */}
        <mesh material={mat("#fafafa", 0.25, 0, { clearcoat: 0.6 })} position={[0, 1.55, -0.6]} scale={[4.4, 0.12, 1.9]} castShadow receiveShadow><boxGeometry /></mesh>
        <mesh material={mat("#5c6bc0", 0.6)} position={[0, 0.75, -0.6]} scale={[4.1, 1.5, 1.6]} castShadow receiveShadow><boxGeometry /></mesh>
        {/* digital scale */}
        <group position={[-1.0, 1.62, -0.4]}>
          <mesh material={mat("#eceff1", 0.3, 0.3)} position={[0, 0.06, 0]} scale={[1.2, 0.12, 1.0]} castShadow><boxGeometry /></mesh>
          <mesh material={chromeMat()} position={[0, 0.14, 0]} scale={[1.05, 0.03, 0.85]}><boxGeometry /></mesh>
          <LiveSign text={[`${grams} g`]} w={0.8} h={0.28} position={[0, 0.07, 0.505]} font={"'JetBrains Mono'"} />
        </group>
        {t > drop - 0.1 ? <Poop position={[-1.0, poopY, -0.4]} scale={0.38} squash={psq} rotation={[0, 0.4, 0]} /> : null}
        {/* measuring jug + pouring flask */}
        <group position={[1.0, 1.62, -0.4]}>
          <mesh material={peeMat()} position={[0, 0.02 + level * 0.4, 0]} scale={[0.36, Math.max(0.001, level * 0.8), 0.36]}><cylinderGeometry args={[1, 1, 1, 24]} /></mesh>
          <mesh material={glassMat()} position={[0, 0.55, 0]} scale={[0.4, 1.1, 0.4]} renderOrder={2}><cylinderGeometry args={[1, 1, 1, 28, 1, true]} /></mesh>
          {[0.2, 0.4, 0.6, 0.82].map((y) => <mesh key={y} position={[0, y, 0.405]} scale={[0.12, 0.012, 0.01]}><boxGeometry /><meshBasicMaterial color="#1565c0" /></mesh>)}
        </group>
        {t > pour - 0.6 && t < full + 0.8 ? (
          <group position={[1.55, 3.2, -0.4]} rotation={[0, 0, 1.0 * ramp(t, pour - 0.6, pour) * (1 - ramp(t, full, full + 0.6))]}>
            <mesh material={glassMat()} scale={[0.3, 0.6, 0.3]}><cylinderGeometry args={[1, 1, 1, 20, 1, true]} /></mesh>
            <mesh material={peeMat()} position={[0, -0.1, 0]} scale={[0.28, 0.35 * (1 - level * 0.8), 0.28]}><cylinderGeometry args={[1, 1, 1, 20]} /></mesh>
          </group>
        ) : null}
        {t > pour && t < full ? <mesh material={peeMat()} position={[1.12, 2.55, -0.4]} scale={[0.05, 1.3, 0.05]}><cylinderGeometry args={[1, 1, 1, 10]} /></mesh> : null}
        {/* the professor and Bob */}
        <Toon look={{ ...PROF, glasses: goggles ? "goggles" : "round" }} t={t} seed={11} position={[profX, 0, -2.2]} rotation={profWalking ? Math.PI / 2 : 0}
          face={{ ...(t > gog ? FACES.stern : t > land ? FACES.shock : FACES.happy), open: profTalk * 0.9 }}
          pose={{ walk: profWalking ? t * 1.3 : 0, stride: profWalking ? 1 : 0, armL: t > gog - 0.2 && t < gog + 0.6 ? [-2.6, 0.2, 1.6] : [-0.3, 0.1, 0.5], armR: t > gog - 0.2 && t < gog + 0.6 ? [-2.6, 0.2, 1.6] : t > 1.6 && t < calc ? [-0.9, 0.1, 1.2] : [0, 0.05, 0.3], head: [t > 6 && t < calc ? -0.5 : 0, 0, 0] }} />
        <Toon look={BOB("adult")} t={t} seed={12} position={[2.0, 0, 1.1]} rotation={-0.95}
          face={{ ...bobFace, look: t < shrug ? [-0.6, -0.1] : bobFace.look }}
          pose={{ armL: t > shrug - 0.1 && t < calc ? [-0.4 * shrugK, 1.0 * shrugK, 1.4 * shrugK] : t > land ? [-2.5, 0.5, 0.4] : [0.1, 0.05, 0.3], armR: t > shrug - 0.1 && t < calc ? [-0.4 * shrugK, 1.0 * shrugK, 1.4 * shrugK] : t > land ? [-2.5, 0.5, 0.4] : [0.1, 0.05, 0.3], head: [0, 0, shrugK * 0.15], hop: t > land && t < land + 0.4 ? Math.sin(((t - land) / 0.4) * Math.PI) * 0.3 : 0 }} />
        {/* giant calculator */}
        {t > calc - 0.05 ? (
          <group position={[-0.7, calcY, 2.6]} rotation={[-1.05 + (t < land ? (1 - ck) * 0.6 : 0), 0.15, 0.05]}>
            <mesh material={mat("#37474f", 0.4, 0.2, { clearcoat: 0.6 })} scale={[2.4, 3.4, 0.45]} castShadow><boxGeometry /></mesh>
            <LiveSign text={["128×365×80"]} w={2.0} h={0.6} position={[0, 1.15, 0.23]} font={"'JetBrains Mono'"} />
            {Array.from({ length: 16 }, (_, i) => <mesh key={i} material={mat(i % 4 === 3 ? "#ff7043" : "#eceff1", 0.4)} position={[-0.75 + (i % 4) * 0.5, 0.35 - Math.floor(i / 4) * 0.5, 0.25]} scale={[0.38, 0.38, 0.12]} castShadow><boxGeometry /></mesh>)}
          </group>
        ) : null}
        <Puffs t={t} t0={land} origin={[-0.7, 0.3, 2.6]} count={12} spread={4} rise={1.4} size={1.8} life={1.4} color="#e0e0e0" opacity={0.6} />
        <Symbols t={t} t0={B("symbols")} origin={[-0.7, 1.5, 2.6]} />
      </Stage>
      <Pin t={t} at={B("scale") + 0.2} until={6.0} x={sp.x} y={sp.y} dy={-130} dx={40} size={52}>128 g</Pin>
      <Pin t={t} at={full - 0.1} until={6.0} x={jp.x} y={jp.y} dy={-150} dx={-40} size={52}>{litres} L</Pin>
      <Footnote t={t} at={2.0} until={6.0} y={270}>Median daily output per adult · Rose et al. (2015)</Footnote>
      <Flash t={t} at={land} dur={0.25} peak={0.4} />
      <PopText t={t} at={gog + 0.3} until={C.duration + 1} y={330} size={66} color="#ffd43b" rot={-3}>⚠ SAFETY GOGGLES ON</PopText>
    </AbsoluteFill>
  );
};
