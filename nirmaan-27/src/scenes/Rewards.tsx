/**
 * SCENE 5 — REWARDS (0:20–0:25, frames 1200–1499)
 * A gold-lit abstract podium in a soft volumetric beam; a faceted metallic award rises out of it while violet
 * particles drift. BUILD BIG. / WIN BIG. and the four reward categories (no amounts are shown: none were given).
 * Exit: the beam climbs and becomes the light line of the timeline.
 */
import { Banknote, BriefcaseBusiness, Gift, Shirt } from "lucide-react";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../animations/easing";
import { clamp, inv, lerp, tween } from "../animations/interp";
import { Glow, Particles } from "../components/fx3d";
import { gradText, RevealLine } from "../components/Kinetic";
import { MetallicText } from "../components/MetallicText";
import { Grain, LightSweep } from "../components/Overlays";
import { CamKey, Stage3D } from "../components/Stage3D";
import { EVENT } from "../config/event";
import { SCENES, wordAt } from "../config/timeline";
import { COLORS, FONTS } from "../config/theme";

const D = SCENES.rewards.dur; // 300
const T = {
  build: 6,
  win: wordAt("rewards", "cash") - 10,
  cash: wordAt("rewards", "cash"),
  intern: wordAt("rewards", "internships"),
  kind: wordAt("rewards", "in", { n: 2, fallback: 0.6 }),
  swag: wordAt("rewards", "exclusive"),
  rise: 10,
  out: D - 30,
};

/** Podium: stacked lathe-turned tiers with bevels, glossy dark lacquer and thin gold rims. */
const Podium: React.FC = () => {
  const tiers = useMemo(
    () =>
      [
        { r: 1.55, h: 0.28, y: 0 },
        { r: 1.18, h: 0.26, y: 0.28 },
        { r: 0.82, h: 0.24, y: 0.54 },
      ].map((t) => {
        const b = 0.035;
        const pts = [new THREE.Vector2(0, 0), new THREE.Vector2(t.r - b, 0), new THREE.Vector2(t.r, b), new THREE.Vector2(t.r, t.h - b), new THREE.Vector2(t.r - b, t.h), new THREE.Vector2(0, t.h)];
        return { ...t, geo: new THREE.LatheGeometry(pts, 96) };
      }),
    [],
  );
  return (
    <group>
      {tiers.map((t, i) => (
        <group key={i} position={[0, t.y, 0]}>
          <mesh geometry={t.geo}>
            <meshPhysicalMaterial color="#17092F" roughness={0.22} metalness={0.55} clearcoat={1} clearcoatRoughness={0.1} envMapIntensity={1.3} />
          </mesh>
          <mesh position={[0, t.h - 0.004, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[t.r - 0.02, 0.012, 8, 128]} />
            <meshStandardMaterial color="#FFD9A0" metalness={1} roughness={0.2} emissive={new THREE.Color(COLORS.gold)} emissiveIntensity={0.28} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

/** Metallic trophy cup: a lathe-turned profile (plinth, stem, bowl with a rolled lip) plus two arc handles. */
const Award: React.FC<{ y: number; spin: number; shine: number }> = ({ y, spin, shine }) => {
  const cup = useMemo(() => {
    const P: [number, number][] = [
      [0, 0], [0.3, 0], [0.3, 0.05], [0.26, 0.08], [0.22, 0.1], [0.22, 0.17], [0.17, 0.2], [0.075, 0.26], [0.06, 0.42], [0.1, 0.47], [0.06, 0.52],
      [0.09, 0.57], [0.2, 0.63], [0.32, 0.76], [0.39, 0.93], [0.42, 1.1], [0.43, 1.2], [0.455, 1.23], [0.44, 1.25], [0.41, 1.22], [0.39, 1.08], [0.33, 0.9], [0, 0.82],
    ];
    return new THREE.LatheGeometry(P.map(([x, yy]) => new THREE.Vector2(x, yy)), 96);
  }, []);
  const mat = (
    <meshPhysicalMaterial color="#FFD49A" metalness={1} roughness={0.18} clearcoat={0.5} clearcoatRoughness={0.1} envMapIntensity={1.9}
      emissive={new THREE.Color("#FF9A4F")} emissiveIntensity={0.04 + 0.18 * shine} side={THREE.DoubleSide} />
  );
  return (
    <group position={[0, y, 0]} rotation={[0, spin, 0]}>
      <mesh geometry={cup}>{mat}</mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * 0.4, 0.95, 0]} rotation={[0, 0, -s * Math.PI / 2]}>
          <torusGeometry args={[0.16, 0.026, 14, 40, Math.PI]} />
          {mat}
        </mesh>
      ))}
      <mesh position={[0, 0.72, 0]} rotation={[Math.PI / 2.25, 0, spin * 0.6]}>
        <torusGeometry args={[0.78, 0.008, 8, 160]} />
        <meshStandardMaterial color="#FFE0A3" metalness={1} roughness={0.25} emissive={new THREE.Color(COLORS.gold)} emissiveIntensity={0.7} />
      </mesh>
    </group>
  );
};

/** Soft volumetric-style beam: an open cone with a vertical gradient, additive. */
const Beam: React.FC<{ level: number }> = ({ level }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
        uniforms: { uL: { value: 1 }, uC: { value: new THREE.Color("#FFE6C8") } },
        vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv = uv; vN = normalize(normalMatrix*normal); vec4 mv = modelViewMatrix*vec4(position,1.0); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
        fragmentShader: `uniform float uL; uniform vec3 uC; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
          void main(){ float edge = pow(abs(dot(vN, vV)), 1.6); float fall = smoothstep(0.0, 0.85, vUv.y) * smoothstep(1.0, 0.75, vUv.y);
            gl_FragColor = vec4(uC * 0.22 * uL * edge * fall, 1.0); }`,
      }),
    [],
  );
  mat.uniforms.uL.value = level;
  return (
    <mesh position={[0, 2.9, 0]} material={mat}>
      <cylinderGeometry args={[0.35, 1.7, 5.4, 64, 1, true]} />
    </mesh>
  );
};

const REWARD_ICONS = [Banknote, Gift, BriefcaseBusiness, Shirt];

export const Rewards: React.FC = () => {
  const f = useCurrentFrame();
  const rise = ease.out(inv(T.rise, T.rise + 90, f));
  const awardY = lerp(-0.6, 0.78, rise);
  const shine = Math.exp(-Math.max(0, f - T.win) / 14) * (f >= T.win ? 1 : 0);
  const ang = lerp(-0.42, 0.3, ease.inOut(inv(0, D, f)));
  const cam: CamKey[] = [];
  for (let k = 0; k <= D; k += 10) {
    const a = lerp(-0.42, 0.3, ease.inOut(inv(0, D, k)));
    const r = lerp(12.6, 11.6, inv(0, D, k));
    cam.push({ f: k, pos: [Math.sin(a) * r, lerp(2.2, 2.6, inv(0, D, k)), Math.cos(a) * r], at: [0, 0.66, 0], fov: 30, e: ease.linear });
  }
  const beamUp = ease.in(inv(T.out, D, f));
  // reward cards in the brief's order; each appears when it is said
  const cards = [
    { t: EVENT.rewards[0], at: T.cash },
    { t: EVENT.rewards[1], at: T.kind },
    { t: EVENT.rewards[2], at: T.intern },
    { t: EVENT.rewards[3], at: T.swag },
  ];
  return (
    <AbsoluteFill style={{ background: COLORS.ink }}>
      <Stage3D cam={cam} bg="#0D0620" fog={["#0D0620", 6, 16]} fx={{ bloom: 0.8, threshold: 0.66, radius: 0.6, vignette: 0.55 }} envWarm={1.3}>
        <ambientLight intensity={0.25} />
        <spotLight position={[0, 6.5, 0.6]} angle={0.42} penumbra={0.7} intensity={110} color="#FFD9A6" />
        <pointLight position={[2.5, 1.4, 2.5]} intensity={8} color={COLORS.orange} />
        <pointLight position={[-2.5, 1.2, -1.5]} intensity={10} color={COLORS.violet} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.001, 0]}>
          <circleGeometry args={[12, 64]} />
          <meshStandardMaterial color="#120830" roughness={0.35} metalness={0.4} />
        </mesh>
        <Podium />
        <group position={[0, 0.78, 0]}>
          <Award y={awardY - 0.78} spin={f * 0.012 + ang} shine={shine + 0.3 * rise} />
        </group>
        <Glow pos={[0, 0.78 + 0.9 * rise, 0]} size={2.4 + 1.4 * shine} color={COLORS.gold} opacity={0.14 + 0.22 * shine} />
        <Beam level={0.4 + 0.4 * shine + 2.5 * beamUp} />
        <Particles count={420} box={[8, 6, 8]} center={[0, 2.2, 0]} size={1.4} opacity={0.75} color="#CBB0FF" color2={COLORS.violet} drift={0.35} seed={31} />
      </Stage3D>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(13,6,32,0.7) 0%, rgba(13,6,32,0) 26%, rgba(13,6,32,0) 58%, rgba(13,6,32,0.8) 66%, rgba(13,6,32,0.9) 100%)" }} />

      <div style={{ position: "absolute", top: 262, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
        <RevealLine at={T.build} style={{ fontFamily: FONTS.sans, fontWeight: 900, fontSize: 112, letterSpacing: "-0.03em", lineHeight: 1, color: COLORS.white }}>BUILD BIG.</RevealLine>
        <RevealLine at={T.win} dur={30}>
          <MetallicText text="WIN BIG." font={FONTS.sans} weight={900} size={112} tracking="-0.03em" lineHeight={1.08} sweepAt={T.win + 8} sweepDur={50} depth={5} />
        </RevealLine>
      </div>

      <div style={{ position: "absolute", top: 1186, left: 160, width: 760, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        {cards.map((c, i) => {
          const p = ease.out(inv(c.at, c.at + 24, f));
          const Icon = REWARD_ICONS[i];
          const glow = Math.exp(-Math.max(0, f - c.at) / 18) * (f >= c.at ? 1 : 0);
          return (
            <div key={i} style={{ height: 176, borderRadius: 26, padding: "22px 24px", boxSizing: "border-box", opacity: p, transform: `translateY(${(1 - p) * 40}px) scale(${lerp(0.94, 1, p)})`,
              background: "linear-gradient(160deg, rgba(119,58,255,0.22), rgba(50,18,115,0.35))", border: `1.5px solid rgba(255,224,163,${0.35 + 0.5 * glow})`,
              boxShadow: `0 0 ${20 + 40 * glow}px rgba(255,170,100,${0.15 + 0.35 * glow}), inset 0 1px 0 rgba(255,255,255,0.15)`, backdropFilter: "blur(6px)" }}>
              <Icon size={42} color={COLORS.gold} strokeWidth={1.6} />
              <div style={{ fontFamily: FONTS.sans, fontWeight: 800, fontSize: 29, lineHeight: 1.12, color: COLORS.white, marginTop: 12, letterSpacing: "0.01em" }}>{c.t}</div>
            </div>
          );
        })}
      </div>
      <LightSweep p={inv(T.out + 6, D + 8, f)} angle={180} color="255,220,170" />
      <AbsoluteFill style={{ background: `rgba(255,226,186,${clamp((beamUp - 0.7) * 2.5) * 0.5})` }} />
      <Grain opacity={0.04} />
    </AbsoluteFill>
  );
};
