/**
 * निर्माण means construction, creation, building, formation. The opening and the build-up show exactly that:
 *  1. Drafting (scene 1): out of the darkness the light ignites. A compass draws construction circles around it,
 *     a straightedge draws guide lines through it, then the blueprint of a twisting tower sketches itself in thin
 *     violet-white lines, bottom up.
 *  2. Building (scene 2): gold steel beams fly in and lock onto the blueprint, floor by floor. Each lock event
 *     (LOCKS, shared with the score, where every floor that locks plays the next note of a rising scale) throws
 *     weld sparks from the joints.
 *  3. Formation: the keystone spire drops in from above, a pulse of light runs up the finished structure, and the
 *     world goes dark. On the impact the structure becomes the light out of which निर्माण appears.
 * Everything is a pure function of the story frame.
 */
import React, { useMemo } from "react";
import * as THREE from "three";
import { ease } from "../animations/easing";
import { clamp, env, inv, lerp, rng, tween } from "../animations/interp";
import { COLORS } from "../config/theme";
import { LOCKS, T, useStoryFrame } from "../config/timeline";
import { Glow } from "./fx3d";

type V3 = [number, number, number];
type Kind = "ring" | "pillar" | "brace" | "spire";
type Beam = { a: THREE.Vector3; b: THREE.Vector3; kind: Kind; lock: number; order: number; from: THREE.Vector3; spin: THREE.Euler };

/* ------------------------------------------------------------------------------------- the structure */
const FLOORS = 7; // 8 rings, 7 storeys, then the spire
const Y0 = -2.5, DY = 0.68, Z0 = -0.2;
const APEX = new THREE.Vector3(0, Y0 + FLOORS * DY + 1.0, Z0);
const corner = (k: number, j: number) => {
  const a = 1.02 - 0.05 * k; // tapers as it rises
  const th = Math.PI / 4 + k * 0.12 + (j * Math.PI) / 2; // every floor turns a little: a twisting tower
  return new THREE.Vector3(a * Math.cos(th), Y0 + k * DY, Z0 + a * Math.sin(th));
};

function buildBeams(): Beam[] {
  const r = rng(1027);
  const beams: Beam[] = [];
  const add = (a: THREE.Vector3, b: THREE.Vector3, kind: Kind, lock: number) => {
    const mid = a.clone().add(b).multiplyScalar(0.5);
    const radial = new THREE.Vector3(mid.x, 0, mid.z - Z0).normalize();
    const from = kind === "spire" ? new THREE.Vector3(0, 2.6, 0) : radial.multiplyScalar(lerp(1.3, 2.0, r())).add(new THREE.Vector3(0, lerp(0.5, 1.2, r()), 0));
    beams.push({ a, b, kind, lock, order: beams.length, from, spin: new THREE.Euler(lerp(-1, 1, r()), lerp(-1.4, 1.4, r()), lerp(-1, 1, r())) });
  };
  // lock event 0: the base ring; then for each storey: pillars + braces (odd events), the next ring (even events)
  for (let j = 0; j < 4; j++) add(corner(0, j), corner(0, (j + 1) % 4), "ring", LOCKS[0]);
  for (let k = 1; k <= FLOORS; k++) {
    for (let j = 0; j < 4; j++) add(corner(k - 1, j), corner(k, j), "pillar", LOCKS[2 * k - 1]);
    for (const j of k % 2 ? [0, 2] : [1, 3]) add(corner(k - 1, j), corner(k, (j + 1) % 4), "brace", LOCKS[2 * k - 1]);
    for (let j = 0; j < 4; j++) add(corner(k, j), corner(k, (j + 1) % 4), "ring", LOCKS[2 * k]);
  }
  for (let j = 0; j < 4; j++) add(corner(FLOORS, j), APEX, "spire", T.keystone);
  return beams;
}

const UP = new THREE.Vector3(0, 1, 0);
const THICK: Record<Kind, number> = { ring: 0.034, pillar: 0.042, brace: 0.024, spire: 0.032 };
const FLY = 9; // story frames a beam takes to fly into place

/** Place a unit box (length along Y) between a and b, drawn from a to a + (b - a) * p. */
function placeBox(m: THREE.Object3D | null, a: THREE.Vector3, b: THREE.Vector3, p: number, th: number) {
  if (!m) return;
  const d = b.clone().sub(a);
  const len = d.length();
  m.quaternion.setFromUnitVectors(UP, d.clone().normalize());
  m.position.copy(a.clone().addScaledVector(d, p / 2));
  m.scale.set(th, Math.max(1e-4, len * p), th);
}

export const Construction: React.FC = () => {
  const f = useStoryFrame();
  const beams = useMemo(buildBeams, []);
  const box = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
  const ink = useMemo(() => new THREE.MeshBasicMaterial({ color: "#D9C8FF", transparent: true, opacity: 0.4, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }), []);
  const steel = useMemo(
    () => beams.map(() => new THREE.MeshStandardMaterial({ color: COLORS.gold, metalness: 0.85, roughness: 0.3, emissive: new THREE.Color("#FFB868"), emissiveIntensity: 0.1, transparent: true })),
    [beams],
  );
  const sparksR = useMemo(() => {
    const r = rng(77);
    return beams.map(() => Array.from({ length: 3 }, () => new THREE.Vector3(lerp(-1, 1, r()), lerp(0.2, 1.2, r()), lerp(-1, 1, r()))));
  }, [beams]);

  if (f < T.blueprint || f >= T.impact) return null;
  const N = beams.length;
  const span = T.blueprintEnd - 10 - T.blueprint;
  const fadeDark = 1 - 0.9 * ease.inOut(inv(T.dark - 2, T.dark + 8, f)); // everything sinks into the breath
  ink.opacity = 0.42 * fadeDark;
  const wave = inv(T.keystone + 1, T.keystone + 13, f); // the light pulse that runs up the finished tower
  const yw = lerp(Y0 - 0.6, APEX.y + 0.6, ease.inOut(wave));
  const energized = f >= T.keystone + 1 ? 0.3 * tween(f, T.keystone + 1, T.keystone + 13) : 0;

  return (
    <group>
      {beams.map((bm, i) => {
        const th = THICK[bm.kind];
        // blueprint line: sketched bottom up, hidden once its beam has locked
        const s0 = T.blueprint + (span * i) / (N - 1);
        const draw = ease.out(inv(s0, s0 + 10, f));
        const locked = f >= bm.lock;
        const flying = f >= bm.lock - FLY && !locked;
        const e = ease.in(inv(bm.lock - FLY, bm.lock, f));
        const mat = steel[i];
        const sinceLock = f - bm.lock;
        const flash = locked ? Math.exp(-sinceLock / 3) : 0;
        const ymid = (bm.a.y + bm.b.y) / 2;
        const pulse = wave > 0 && wave < 1 ? Math.exp(-(((ymid - yw) / 0.55) ** 2)) : 0;
        mat.emissiveIntensity = (0.1 + (bm.kind === "spire" ? 2.6 : 1.5) * flash + 2.0 * pulse + energized) * fadeDark;
        mat.opacity = locked ? 1 : clamp(e * 2.2);
        const off = bm.from.clone().multiplyScalar(1 - e);
        return (
          <React.Fragment key={i}>
            {draw > 0 && !locked && <mesh geometry={box} material={ink} ref={(m) => placeBox(m, bm.a, bm.b, draw, 0.012)} />}
            {(flying || locked) && (
              <group position={off.toArray() as V3} rotation={[bm.spin.x * (1 - e), bm.spin.y * (1 - e), bm.spin.z * (1 - e)]}>
                <mesh geometry={box} material={mat} ref={(m) => placeBox(m, bm.a, bm.b, 1, th)} />
              </group>
            )}
            {locked && sinceLock < 10 &&
              [bm.a, bm.b].map((p, k) => {
                const q = sinceLock / 10;
                return (
                  <React.Fragment key={k}>
                    <Glow pos={p.toArray() as V3} size={(bm.kind === "spire" ? 0.8 : 0.34) * (1 - q) + 0.04} color="#FFE6B8" opacity={(1 - q) * fadeDark} />
                    {sparksR[i].map((v, s) => (
                      <Glow key={s} pos={[p.x + v.x * q * 0.55, p.y + v.y * q * 0.45 - q * q * 0.5, p.z + v.z * q * 0.55]} size={0.09 * (1 - q)} color="#FFD08A" opacity={(1 - q) * fadeDark} />
                    ))}
                  </React.Fragment>
                );
              })}
          </React.Fragment>
        );
      })}
      {/* the keystone's flash at the apex */}
      {f >= T.keystone && f < T.keystone + 16 && (
        <Glow pos={APEX.toArray() as V3} size={0.6 + 2.4 * env(f, T.keystone, T.keystone + 1, T.keystone + 2, T.keystone + 16)} color="#FFF1D6" opacity={env(f, T.keystone, T.keystone + 1, T.keystone + 2, T.keystone + 16) * fadeDark} />
      )}
    </group>
  );
};

/* -------------------------------------------------------------------------- compass and straightedge */
const arcGeoCache = new Map<number, THREE.TorusGeometry>();
function arcGeo(radius: number, p: number) {
  const key = Math.round(radius * 1000) * 1000 + Math.round(clamp(p) * 400);
  let g = arcGeoCache.get(key);
  if (!g) {
    g = new THREE.TorusGeometry(radius, 0.009, 6, 220, Math.max(0.001, (Math.round(clamp(p) * 400) / 400) * Math.PI * 2));
    arcGeoCache.set(key, g);
  }
  return g;
}

/** Construction geometry around the light: two compass circles and straightedge guide lines, with a bright
 * "pen" point at the tip of each arc as it draws. Fades as the ribbons arrive. */
export const Drafting: React.FC = () => {
  const f = useStoryFrame();
  const mats = useMemo(
    () => Array.from({ length: 6 }, () => new THREE.MeshBasicMaterial({ color: "#E6D8FF", transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })),
    [],
  );
  const box = useMemo(() => new THREE.BoxGeometry(1, 1, 1), []);
  if (f < T.compass || f > 150) return null;
  const fade = 1 - ease.inOut(inv(112, 146, f));
  const circles = [
    { r: 1.55, at: T.compass, dur: 24, dir: 1, start: Math.PI / 2, a: 0.55 },
    { r: 2.45, at: T.compass + 7, dur: 30, dir: -1, start: -Math.PI / 6, a: 0.32 },
  ];
  const guides = [
    { dir: new THREE.Vector3(1, 0, 0), len: 7.5, at: T.guides, a: 0.3 },
    { dir: new THREE.Vector3(0, 1, 0), len: 9, at: T.guides + 3, a: 0.3 },
    { dir: new THREE.Vector3(Math.cos(Math.PI / 3), Math.sin(Math.PI / 3), 0), len: 4.2, at: T.guides + 10, a: 0.18 },
    { dir: new THREE.Vector3(-Math.cos(Math.PI / 3), Math.sin(Math.PI / 3), 0), len: 4.2, at: T.guides + 12, a: 0.18 },
  ];
  return (
    <group position={[0, 0, 0.02]}>
      {circles.map((c, i) => {
        const p = ease.inOut(inv(c.at, c.at + c.dur, f));
        if (p <= 0) return null;
        const tip = c.start + c.dir * p * Math.PI * 2;
        const m = mats[i];
        m.opacity = c.a * fade;
        // a torus arc starts at +X and runs counter-clockwise; mirrored about Y for the clockwise circle
        return (
          <group key={i}>
            <mesh geometry={arcGeo(c.r, p)} material={m} rotation={[0, c.dir < 0 ? Math.PI : 0, c.dir < 0 ? Math.PI - c.start : c.start]} />
            {p < 1 && <Glow pos={[c.r * Math.cos(tip), c.r * Math.sin(tip), 0.03]} size={0.32} color="#FFE7C2" opacity={0.95 * fade} />}
          </group>
        );
      })}
      {guides.map((g, i) => {
        const p = ease.out(inv(g.at, g.at + 22, f));
        if (p <= 0) return null;
        const a = g.dir.clone().multiplyScalar(-g.len * p), b = g.dir.clone().multiplyScalar(g.len * p);
        const m = mats[2 + i];
        m.opacity = g.a * fade;
        return <mesh key={i} geometry={box} material={m} ref={(mm) => placeBox(mm, a, b, 1, 0.008)} />;
      })}
    </group>
  );
};
