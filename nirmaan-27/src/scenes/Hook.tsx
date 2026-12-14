/**
 * SCENE 1 — THE HOOK (0:00–0:04, frames 0–239)
 * Near darkness. A single orange energy particle is born at the centre, then races through a procedural network
 * of violet pathways, lighting every node it reaches; the camera rides behind it. Three timed type sections:
 * WHAT IF / YOUR NEXT IDEA / COULD CHANGE EVERYTHING? (bass impact on the last word), then an expanding energy wave.
 */
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { ease } from "../animations/easing";
import { clamp, env, inv, lerp, rng, tween } from "../animations/interp";
import { FrontLines, Glow, Particles, TrailTube, useCurve, V3 } from "../components/fx3d";
import { gradText, MotionBlur, RevealLine } from "../components/Kinetic";
import { EnergyWave, Grain, Vignette } from "../components/Overlays";
import { CamKey, Stage3D } from "../components/Stage3D";
import { SCENES, wordAt } from "../config/timeline";
import { COLORS, FONTS } from "../config/theme";

const D = SCENES.hook.dur; // 240
const T = {
  born: 0,
  go: 40,
  what: wordAt("hook", "what"),
  your: wordAt("hook", "your"),
  could: wordAt("hook", "could"),
  every: wordAt("hook", "everything"),
  wave: D - 34,
};

/* ---- network (seeded): a main pathway plus a field of nodes connected to their nearest neighbours ---- */
function buildNetwork() {
  const r = rng(27);
  const main: V3[] = [];
  for (let i = 0; i < 16; i++) main.push([Math.sin(i * 0.5) * 1.1, Math.sin(i * 0.37) * 0.55, -i * 2.3]);
  const nodes: V3[] = [...main];
  for (let k = 0; k < 340; k++) {
    const i = r() * 15;
    const a = main[Math.floor(i)], b = main[Math.min(15, Math.floor(i) + 1)];
    const t = i - Math.floor(i);
    const c: V3 = [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
    const ang = r() * Math.PI * 2, rad = 0.7 + r() * 4.2;
    nodes.push([c[0] + Math.cos(ang) * rad * 1.15, c[1] + Math.sin(ang) * rad * 0.9, c[2] + (r() - 0.5) * 2.2]);
  }
  const edges: [number, number][] = [];
  const seen = new Set<string>();
  for (let i = 0; i < nodes.length; i++) {
    const d = nodes.map((n, j) => [j, (n[0] - nodes[i][0]) ** 2 + (n[1] - nodes[i][1]) ** 2 + (n[2] - nodes[i][2]) ** 2] as [number, number]).filter(([j]) => j !== i).sort((x, y) => x[1] - y[1]);
    for (const [j, dd] of d.slice(0, i < 16 ? 4 : 2)) {
      if (dd > 9) continue;
      const key = i < j ? `${i}-${j}` : `${j}-${i}`;
      if (!seen.has(key)) {
        seen.add(key);
        edges.push([i, j]);
      }
    }
  }
  // activation distance: depth along the pathway plus a little lateral delay (light spreads outward)
  const lateral = (n: V3) => {
    const zi = Math.min(15, Math.max(0, -n[2] / 2.3));
    const m = main[Math.round(zi)];
    return Math.hypot(n[0] - m[0], n[1] - m[1]);
  };
  const dist = nodes.map((n) => -n[2] + lateral(n) * 0.55);
  return { main, nodes, edges, dist };
}

const Network: React.FC<{ front: number; u: number; curve: THREE.CatmullRomCurve3; total: number }> = ({ front, u, curve }) => {
  const net = useMemo(buildNetwork, []);
  const segs = useMemo(() => net.edges.map(([a, b]) => ({ a: net.nodes[a], b: net.nodes[b], da: net.dist[a], db: net.dist[b] })), [net]);
  const inst = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ toneMapped: false }), net.nodes.length);
    const o = new THREE.Object3D();
    const r = rng(5);
    net.nodes.forEach((n, i) => {
      o.position.set(...n);
      o.scale.setScalar(i < 16 ? 0.042 : 0.022 + r() * 0.026);
      o.updateMatrix();
      m.setMatrixAt(i, o.matrix);
    });
    m.instanceMatrix.needsUpdate = true;
    return m;
  }, [net]);
  const c = new THREE.Color();
  const base = new THREE.Color("#3B1E7E"), lit = new THREE.Color("#B48CFF"), hot = new THREE.Color(COLORS.orange), gold = new THREE.Color(COLORS.gold);
  net.nodes.forEach((_, i) => {
    const d = front - net.dist[i];
    if (d < 0) c.copy(base).multiplyScalar(0.55);
    else {
      const flash = Math.exp(-d / 0.9);
      c.copy(lit).multiplyScalar(i < 16 ? 0.95 : 0.7).lerp(i < 16 ? gold : hot, flash * 0.9).multiplyScalar(1 + flash * 1.4);
    }
    inst.setColorAt(i, c);
  });
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  return (
    <group>
      <primitive object={inst} />
      <FrontLines segs={segs} front={front} width={0.5} base="#2A145C" lit="#7D4BFF" hot={COLORS.orange} baseA={0.28} fogFar={26} />
      {/* main pathway: dim violet tube, lit violet behind the particle, hot orange right behind it */}
      <TrailTube curve={curve} u0={0} u1={1} r={0.012} color="#3A1B78" intensity={1} />
      <TrailTube curve={curve} u0={0} u1={u} r={0.016} color="#8C5CFF" intensity={2.2} />
      <TrailTube curve={curve} u0={Math.max(0, u - 0.07)} u1={Math.max(0, u - 0.004)} r={0.014} color={COLORS.orange} intensity={2.2} />
    </group>
  );
};

export const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const net = useMemo(buildNetwork, []);
  const curve = useCurve(net.main);
  const uAt = (fr: number) => lerp(0, 0.82, ease.inOut(inv(T.go, D + 10, fr)) * 0.92 + inv(T.go, D + 10, fr) * 0.08);
  const u = uAt(f);
  const p = curve.getPointAt(u);
  const front = -p.z + 2.6 + Math.max(0, f - T.go) * 0.006; // activation runs just ahead of the particle

  // follow camera: starts square-on to the newborn particle, then rides behind and above it so it sits low in frame
  const cam = useMemo<CamKey[]>(() => {
    const keys: CamKey[] = [];
    for (let fr = 0; fr <= D; fr += 3) {
      const uu = uAt(fr);
      const q = curve.getPointAt(uu);
      const tg = curve.getTangentAt(Math.min(0.999, uu));
      const follow = ease.inOut(inv(T.go - 10, T.go + 60, fr));
      const still: V3 = [0, 0.05, 4.6 - fr * 0.006];
      const ride: V3 = [q.x - tg.x * 2.6 + 0.25, q.y - tg.y * 2.6 + 0.62, q.z - tg.z * 2.6];
      const lookStill: V3 = [0, 0.05, 0];
      const lookRide: V3 = [q.x + tg.x * 1.8, q.y + tg.y * 1.8 + 0.42, q.z + tg.z * 1.8];
      keys.push({
        f: fr, fov: lerp(30, 42, follow), e: ease.linear,
        pos: still.map((v, i) => lerp(v, ride[i], follow)) as V3,
        at: lookStill.map((v, i) => lerp(v, lookRide[i], follow)) as V3,
        roll: Math.sin(fr / 40) * 0.03 * follow,
      });
    }
    return keys;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [curve]);

  const born = 0.4 + 0.6 * ease.out(inv(T.born, T.born + 34, f)); // a visible spark from frame 0 (no black opening frame)
  const impact = Math.exp(-Math.max(0, f - T.every) / 9) * (f >= T.every ? 1 : 0);
  const pulse = 0.85 + 0.15 * Math.sin(f / 3.1);

  // typography
  const exit = ease.in(inv(T.wave - 6, T.wave + 16, f));
  const textStyle: React.CSSProperties = { fontFamily: FONTS.sans, fontWeight: 800, color: COLORS.white, letterSpacing: "-0.02em", lineHeight: 1.02, textAlign: "center" };
  const evScale = 1 + 0.05 * impact;

  return (
    <AbsoluteFill style={{ background: COLORS.inkDeep }}>
      <Stage3D cam={cam} bg={COLORS.inkDeep} fog={[COLORS.inkDeep, 4, 22]} env={false} fx={{ bloom: 0.95, threshold: 0.5, radius: 0.55, vignette: 0.7 }}>
        <ambientLight intensity={0.2} />
        <group visible={f >= T.born}>
          <Network front={f < T.go ? -1 : front} u={f < T.go ? 0 : u} curve={curve} total={D} />
        </group>
        <Particles count={320} box={[14, 9, 38]} center={[0, 0, -16]} size={1.4} opacity={0.55 * born} color="#B996FF" color2={COLORS.violet} />
        {/* the energy particle */}
        <Glow onTop pos={[p.x, p.y, p.z]} size={0.05 * born} color="#FFF0DC" opacity={0.9} />
        <Glow onTop pos={[p.x, p.y, p.z]} size={(0.2 + 0.1 * impact) * born * pulse} color="#FF7A30" opacity={0.95} />
        <Glow onTop pos={[p.x, p.y, p.z]} size={(0.62 + 1.0 * impact) * born} color="#FF5A1A" opacity={0.32} />
      </Stage3D>

      {/* low light at the very start, lifting over ~0.4 s (the spark is already visible on frame 0) */}
      <AbsoluteFill style={{ background: COLORS.inkDeep, opacity: 0.45 * (1 - tween(f, 0, 26, ease.inOut)) }} />
      {/* the newborn spark lights the violet haze around it, then the haze recedes as the particle starts to travel */}
      <AbsoluteFill style={{ mixBlendMode: "screen", opacity: 1 - 0.6 * tween(f, 20, 90, ease.inOut),
        background: "radial-gradient(circle at 50% 51%, rgba(150,70,255,0.42) 0%, rgba(110,46,220,0.26) 14%, rgba(70,28,150,0.12) 30%, rgba(40,16,90,0) 52%)" }} />

      <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start", paddingTop: 560, opacity: 1 - exit, transform: `scale(${1 + exit * 0.06})` }}>
        <RevealLine at={T.what - 3} style={{ ...textStyle, fontSize: 132 }}>WHAT IF</RevealLine>
        <div style={{ height: 26 }} />
        <RevealLine at={T.your - 3} style={{ ...textStyle, fontSize: 82, fontWeight: 700, color: "rgba(248,245,255,0.92)" }}>YOUR NEXT IDEA</RevealLine>
        <div style={{ height: 30 }} />
        <RevealLine at={T.could - 3} style={{ ...textStyle, fontSize: 82, fontWeight: 700, color: "rgba(248,245,255,0.92)" }}>COULD CHANGE</RevealLine>
        <div style={{ height: 8 }} />
        <MotionBlur by={impact * 6}>
          <RevealLine at={T.every - 6} dur={20} style={{ ...textStyle, fontSize: 112, fontWeight: 900, transform: `scale(${evScale})` }}>
            <span style={{ ...gradText("gold"), filter: `drop-shadow(0 0 ${18 + 40 * impact}px rgba(255,150,80,${0.35 + 0.5 * impact}))` }}>EVERYTHING?</span>
          </RevealLine>
        </MotionBlur>
      </AbsoluteFill>

      <EnergyWave at={T.wave} dur={34} cx={540} cy={1330} />
      <Vignette strength={0.55} />
      <Grain opacity={0.045} />
      <AbsoluteFill style={{ background: `rgba(255,200,150,${clamp(impact * 0.12)})`, mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ opacity: env(f, 0, 1) * 0 }} />
    </AbsoluteFill>
  );
};
