// Scene 7: flight through distorted spacetime - galaxies, stars and clocks ticking at
// different rates - resolving to the final line "Time is relative."
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CameraRig, Glow, NebulaSky, Starfield } from "../components/three/core";
import { COLORS, FadeText, FONT_TITLE, Kicker, life } from "../components/overlay";
import { cues, useT, W } from "../lib/timeline";
import { clamp, easeInOut, easeOut, mulberry32, ramp, smooth } from "../lib/math";

const C = cues("ending");
const T = {
  woven: C.word("woven"),
  fast: C.word("fast") - 0.2,
  where: C.word("where") - 0.2,
  final: C.narrationEnd + 0.35,
  end: C.duration,
};

const WELLS = [
  { x: -3, z: -22, d: 2.2, s: 4 },
  { x: 4, z: -40, d: 3.0, s: 5 },
  { x: -2, z: -62, d: 3.4, s: 5 },
  { x: 3.5, z: -85, d: 2.6, s: 4.5 },
  { x: 0, z: -108, d: 3.2, s: 6 },
];
const surface = (x: number, z: number, t: number, sign: number) => {
  let y = 0.35 * Math.sin(z * 0.28 + t * 1.3 + x * 0.15) * Math.cos(x * 0.3 - t * 0.4);
  for (const w of WELLS) y -= w.d * Math.exp(-((x - w.x) ** 2 + (z - w.z) ** 2) / (w.s * w.s)) * sign;
  return y;
};

/** Floor/ceiling grid that scrolls with the camera, fading near and far. */
const TunnelGrid: React.FC<{ camZ: number; t: number; y: number; sign: number; color: string; opacity: number }> = ({ camZ, t, y, sign, color, opacity }) => {
  const NX = 25, NZ = 70, SEG = 60, HALF = 12, AHEAD = 70;
  const count = (NX * SEG + NZ * 40) * 2;
  const geom = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(count * 3), 3));
    g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(count * 3), 3));
    return g;
  }, [count]);
  const base = useMemo(() => new THREE.Color(color), [color]);
  const pos = geom.attributes.position.array as Float32Array;
  const col = geom.attributes.color.array as Float32Array;
  let k = 0;
  const put = (x: number, z: number) => {
    const d = camZ - z;
    const f = smooth(clamp((d + 2) / 6)) * (1 - smooth(clamp((d - 30) / (AHEAD - 30)))) * (1 - Math.pow(Math.abs(x) / HALF, 3)) * opacity;
    pos[k * 3] = x; pos[k * 3 + 1] = y + surface(x, z, t, sign); pos[k * 3 + 2] = z;
    col[k * 3] = base.r * f; col[k * 3 + 1] = base.g * f; col[k * 3 + 2] = base.b * f;
    k++;
  };
  const z0 = camZ + 4, z1 = camZ - AHEAD;
  for (let i = 0; i < NX; i++) {
    const x = -HALF + (2 * HALF * i) / (NX - 1);
    for (let s = 0; s < SEG; s++) { put(x, z0 + ((z1 - z0) * s) / SEG); put(x, z0 + ((z1 - z0) * (s + 1)) / SEG); }
  }
  const step = (z0 - z1) / NZ;
  const zStart = Math.floor(z0);
  for (let j = 0; j < NZ; j++) {
    const z = zStart - j * step;
    for (let s = 0; s < 40; s++) { const xa = -HALF + (2 * HALF * s) / 40, xb = -HALF + (2 * HALF * (s + 1)) / 40; put(xa, z); put(xb, z); }
  }
  geom.attributes.position.needsUpdate = true;
  geom.attributes.color.needsUpdate = true;
  return (
    <lineSegments geometry={geom} frustumCulled={false}>
      <lineBasicMaterial vertexColors transparent blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
    </lineSegments>
  );
};

const galaxyMat = () =>
  new THREE.ShaderMaterial({
    vertexShader: `attribute float size; attribute vec3 color; varying vec3 vC; uniform float uO;
      void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); gl_PointSize = clamp(size*projectionMatrix[1][1]*960./-mv.z, 1.2, 40.); vC = color*uO; gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `varying vec3 vC; void main(){ vec2 c=gl_PointCoord-.5; float a=exp(-dot(c,c)*14.); if(a<.02) discard; gl_FragColor=vec4(vC*a,a);} `,
    uniforms: { uO: { value: 1 } },
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });

/** Procedural spiral galaxy (log-spiral arms, golden core). */
const Galaxy: React.FC<{ seed: number; position: [number, number, number]; rotation: [number, number, number]; scale: number; spin: number; opacity: number }> = ({ seed, position, rotation, scale, spin, opacity }) => {
  const { geom, mat } = useMemo(() => {
    const r = mulberry32(seed);
    const N = 5000, arms = 2 + Math.floor(r() * 2);
    const p = new Float32Array(N * 3), c = new Float32Array(N * 3), s = new Float32Array(N);
    const core = new THREE.Color("#ffd27a"), arm = new THREE.Color("#7fbfff"), pink = new THREE.Color("#c9a0ff");
    for (let i = 0; i < N; i++) {
      const isCore = r() < 0.25;
      const rad = isCore ? Math.pow(r(), 2) * 0.9 : 0.4 + Math.pow(r(), 0.8) * 4;
      const a = (Math.floor(r() * arms) / arms) * Math.PI * 2 + Math.log(rad + 0.5) * 2.2 + (r() - 0.5) * (isCore ? 6 : 0.55);
      p.set([Math.cos(a) * rad, (r() - 0.5) * (isCore ? 0.5 : 0.15), Math.sin(a) * rad], i * 3);
      const col = isCore ? core : r() < 0.1 ? pink : arm.clone().lerp(core, Math.max(0, 1 - rad / 2.5) * 0.6);
      const b = isCore ? 0.9 : 0.55;
      c.set([col.r * b, col.g * b, col.b * b], i * 3);
      s[i] = isCore ? 0.05 + r() * 0.06 : 0.03 + r() * 0.05;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    g.setAttribute("color", new THREE.BufferAttribute(c, 3));
    g.setAttribute("size", new THREE.BufferAttribute(s, 1));
    return { geom: g, mat: galaxyMat() };
  }, [seed]);
  mat.uniforms.uO.value = opacity;
  return (
    <group position={position} rotation={rotation} scale={scale}>
      <group rotation={[0, spin, 0]}>
        <points geometry={geom} material={mat} frustumCulled={false} />
      </group>
      <Glow color="#ffcf80" scale={2.2} opacity={0.5 * opacity} />
    </group>
  );
};

/** A clock face drawn into a canvas texture, shown as a glowing sprite. */
const ClockSprite: React.FC<{ time: number; position: [number, number, number]; color: string; scale: number; opacity: number }> = ({ time, position, color, scale, opacity }) => {
  const { canvas, tex } = useMemo(() => {
    const cv = document.createElement("canvas");
    cv.width = cv.height = 256;
    const tx = new THREE.CanvasTexture(cv);
    tx.colorSpace = THREE.SRGBColorSpace;
    return { canvas: cv, tex: tx };
  }, []);
  const g = canvas.getContext("2d")!;
  g.clearRect(0, 0, 256, 256);
  g.save();
  g.translate(128, 128);
  g.shadowColor = color;
  g.shadowBlur = 14;
  g.strokeStyle = color;
  g.lineWidth = 6;
  g.beginPath();
  g.arc(0, 0, 100, 0, Math.PI * 2);
  g.stroke();
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    g.lineWidth = 4;
    g.beginPath();
    g.moveTo(Math.sin(a) * 78, -Math.cos(a) * 78);
    g.lineTo(Math.sin(a) * 92, -Math.cos(a) * 92);
    g.stroke();
  }
  const hand = (ang: number, len: number, w: number, c: string) => {
    g.strokeStyle = c;
    g.lineWidth = w;
    g.lineCap = "round";
    g.beginPath();
    g.moveTo(0, 0);
    g.lineTo(Math.sin(ang) * len, -Math.cos(ang) * len);
    g.stroke();
  };
  hand((time / 3600) * Math.PI * 2 * 12, 50, 8, "#ffffff");
  hand((time / 60) * Math.PI * 2, 72, 5, "#ffffff");
  hand(time * (Math.PI / 30), 86, 3, color);
  g.restore();
  tex.needsUpdate = true;
  return (
    <sprite position={position} scale={[scale, scale, 1]}>
      <spriteMaterial map={tex} transparent opacity={opacity} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
    </sprite>
  );
};

const CLOCKS = (() => {
  const r = mulberry32(77);
  return Array.from({ length: 9 }, (_, i) => ({
    pos: [(r() < 0.5 ? -1 : 1) * (2.5 + r() * 3.5), -1 + r() * 3, -12 - i * 11 - r() * 4] as [number, number, number],
    rate: [1, 0.45, 2.2, 0.15, 1.6, 0.7, 3, 0.3, 1.2][i],
    color: i % 2 ? COLORS.gold : COLORS.cyan,
    phase: r() * 3000,
  }));
})();

export const Ending: React.FC = () => {
  const t = useT();
  // camera flies forward, easing to a drift at the end
  const travel = (tt: number) => 6.2 * tt - 2.4 * Math.max(0, tt - T.final + 2) ** 2 / 4;
  const camZ = -Math.min(travel(t), travel(T.final + 2) + (t - T.final - 2) * 0.6 * (t > T.final + 2 ? 1 : 0));
  const sway = Math.sin(t * 0.35) * 0.9;
  const cam = { position: [sway, 0.4 + 0.35 * Math.sin(t * 0.27), camZ] as [number, number, number], lookAt: [sway * 0.4, 0.2, camZ - 12] as [number, number, number], fov: 62, roll: 0.06 * Math.sin(t * 0.3) };
  const finalOn = ramp(t, T.final, T.final + 1.4);
  const sceneDim = 1 - 0.55 * finalOn;

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: sceneDim }}>
        <ThreeCanvas width={1080} height={1920} gl={{ antialias: true }}>
          <CameraRig {...cam} />
          <NebulaSky seed={8} rotation={[0.3, t * 0.01, 0.2]} opacity={0.9} hue={0.6} />
          <Starfield t={t} count={7000} seed={81} radius={300} />
          <TunnelGrid camZ={camZ} t={t} y={-3.2} sign={1} color="#4fb3ff" opacity={0.85} />
          <TunnelGrid camZ={camZ} t={t} y={5.0} sign={-1} color="#8a7dff" opacity={0.35} />
          {WELLS.map((w, i) => (
            <Glow key={i} position={[w.x, -3.2 - w.d * 0.8, w.z]} color={i % 2 ? COLORS.gold : COLORS.cyan} scale={3 + w.d} opacity={0.35} />
          ))}
          <Galaxy seed={1} position={[-9, 4, -38]} rotation={[0.9, 0, 0.3]} scale={1.6} spin={t * 0.15} opacity={1} />
          <Galaxy seed={2} position={[10, -1, -70]} rotation={[1.2, 0.4, -0.2]} scale={2.2} spin={-t * 0.12} opacity={1} />
          <Galaxy seed={3} position={[-6, 2.5, -100]} rotation={[0.5, 0, 0.6]} scale={2.0} spin={t * 0.1} opacity={1} />
          <Galaxy seed={4} position={[3, 7, -135]} rotation={[1.0, 0.2, 0.1]} scale={3.2} spin={t * 0.08} opacity={1} />
          {CLOCKS.map((c, i) => {
            const d = camZ - c.pos[2];
            const o = clamp((d + 1.5) / 3) * (1 - smooth(clamp((d - 35) / 25)));
            return <ClockSprite key={i} time={c.phase + t * c.rate * 6} position={c.pos} color={c.color} scale={2.1} opacity={o} />;
          })}
        </ThreeCanvas>
      </AbsoluteFill>

      {/* recap: two causes, two theories */}
      <Kicker text="SPEED · SPECIAL RELATIVITY" y={300} size={28} opacity={life(t, T.fast, T.final - 0.2, 0.5, 0.6)} color={COLORS.cyan} />
      <Kicker text="GRAVITY · GENERAL RELATIVITY" y={350} size={28} opacity={life(t, T.where, T.final - 0.2, 0.5, 0.6)} color={COLORS.gold} />

      {/* final card */}
      {finalOn > 0 && (
        <>
          <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 1920, background: `radial-gradient(ellipse 60% 25% at 50% 45%, rgba(0,0,0,${0.55 * finalOn}), transparent)` }} />
          <div style={{ position: "absolute", left: 0, width: W, top: 790, textAlign: "center", whiteSpace: "nowrap" }}>
            {"Time is relative.".split("").map((ch, i) => {
              const p = clamp((t - T.final - i * 0.06) / 0.8);
              return (
                <span
                  key={i}
                  style={{
                    display: "inline-block",
                    fontFamily: FONT_TITLE,
                    fontWeight: 300,
                    fontSize: 104,
                    letterSpacing: "0.02em",
                    width: ch === " " ? 32 : undefined,
                    color: "#f4f9ff",
                    opacity: smooth(p),
                    filter: `blur(${(1 - easeOut(p)) * 12}px)`,
                    transform: `translateY(${(1 - easeOut(p)) * 24}px)`,
                    textShadow: `0 0 30px rgba(120,190,255,0.75), 0 0 80px rgba(79,179,255,0.45)`,
                  }}
                >
                  {ch}
                </span>
              );
            })}
          </div>
          <div style={{ position: "absolute", left: W / 2 - 220, width: 440, top: 945, height: 2, background: `linear-gradient(90deg, transparent, ${COLORS.gold}, transparent)`, transform: `scaleX(${easeInOut(ramp(t, T.final + 1.0, T.final + 2.2))})`, boxShadow: `0 0 10px ${COLORS.gold}` }} />
          <FadeText x={W / 2} y={975} opacity={ramp(t, T.final + 1.6, T.final + 2.4)} size={28} font={FONT_TITLE} weight={600} color={COLORS.dim} letterSpacing="0.3em">
            TIME DILATION
          </FadeText>
        </>
      )}
    </AbsoluteFill>
  );
};
