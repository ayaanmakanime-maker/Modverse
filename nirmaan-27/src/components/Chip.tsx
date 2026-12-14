/**
 * Procedural AI microprocessor and motherboard (physically based materials, bevelled geometry):
 *  Chip         ceramic package, gold pins, bevelled metal heat-spreader with an etched "AI" and a glowing die window
 *  Board        dark PCB with a fine copper grid
 *  FrontStrips  flat circuit traces on the board that light up as an activation front travels outward
 *  routeTraces  Manhattan routing from the chip's pins to workflow nodes
 */
import { RoundedBox } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { COLORS } from "../config/theme";
import { V3 } from "./fx3d";
import { useCanvasTexture } from "./Stage3D";

export const Board: React.FC<{ size?: number }> = ({ size = 40 }) => {
  const tex = useCanvasTexture(1024, 1024, "grid", (g, w, h) => {
    g.fillStyle = "#120A2A";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(140,92,255,0.14)";
    g.lineWidth = 1;
    for (let i = 0; i <= w; i += 32) {
      g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke();
      g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke();
    }
    g.fillStyle = "rgba(255,180,120,0.10)";
    for (let x = 16; x < w; x += 64) for (let y = 16; y < h; y += 64) g.fillRect(x - 2, y - 2, 4, 4);
  });
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(size / 6, size / 6);
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.002, 0]} receiveShadow>
      <planeGeometry args={[size, size]} />
      <meshStandardMaterial map={tex} roughness={0.7} metalness={0.2} color="#B9A8E8" />
    </mesh>
  );
};

export const Chip: React.FC<{ glow: number; core: number; sweep?: number }> = ({ glow, core }) => {
  const lid = useCanvasTexture(1024, 1024, "lid", (g, w, h) => {
    // brushed metal roughness variation + etched lettering (used as bump/roughness)
    g.fillStyle = "#808080";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1600; i++) {
      g.fillStyle = `rgba(${i % 2 ? 255 : 0},${i % 2 ? 255 : 0},${i % 2 ? 255 : 0},0.04)`;
      g.fillRect(0, (i * 37) % h, w, 1);
    }
    g.fillStyle = "#2a2a2a";
    g.font = "900 330px Inter";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("AI", w / 2, h * 0.47);
    g.font = "700 46px 'JetBrains Mono'";
    g.fillText("NRM-27 · NEURAL CORE", w / 2, h * 0.78);
  });
  const etch = useCanvasTexture(1024, 1024, "etch", (g, w, h) => {
    g.fillStyle = "#000";
    g.fillRect(0, 0, w, h);
    g.fillStyle = "#fff";
    g.font = "900 330px Inter";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("AI", w / 2, h * 0.47);
  });
  const die = useCanvasTexture(512, 512, "die", (g, w, h) => {
    g.fillStyle = "#120826";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < 8; y++)
      for (let x = 0; x < 8; x++) {
        const hot = (x * 7 + y * 3) % 5 === 0;
        g.fillStyle = hot ? COLORS.orange : x % 3 === 0 ? "#8E5BFF" : "#4B2AA8";
        g.fillRect(24 + x * 58, 24 + y * 58, 44, 44);
      }
  });
  const pins = useMemo(() => {
    const out: { p: V3; r: number }[] = [];
    for (let s = 0; s < 4; s++)
      for (let i = 0; i < 16; i++) {
        const t = -1.0 + (i * 2) / 15;
        const a = (s * Math.PI) / 2;
        out.push({ p: [Math.cos(a) * 1.24 - Math.sin(a) * t, 0.03, Math.sin(a) * 1.24 + Math.cos(a) * t], r: a });
      }
    return out;
  }, []);
  return (
    <group>
      {/* gold pins */}
      {pins.map((q, i) => (
        <mesh key={i} position={q.p} rotation={[0, -q.r, 0]}>
          <boxGeometry args={[0.24, 0.035, 0.055]} />
          <meshStandardMaterial color="#E6B86A" metalness={1} roughness={0.25} />
        </mesh>
      ))}
      {/* ceramic package */}
      <RoundedBox args={[2.36, 0.2, 2.36]} radius={0.05} smoothness={4} position={[0, 0.12, 0]}>
        <meshPhysicalMaterial color="#1A1233" roughness={0.38} metalness={0.15} clearcoat={0.6} clearcoatRoughness={0.25} />
      </RoundedBox>
      {/* bevelled heat spreader */}
      <RoundedBox args={[1.72, 0.12, 1.72]} radius={0.045} smoothness={5} position={[0, 0.27, 0]}>
        <meshPhysicalMaterial color="#E9DCC4" metalness={1} roughness={0.34} clearcoat={0.5} clearcoatRoughness={0.15} envMapIntensity={1.6} />
      </RoundedBox>
      {/* the etched AI glows from within */}
      <mesh position={[0, 0.332, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[1.66, 1.66]} />
        <meshBasicMaterial alphaMap={etch} transparent color={new THREE.Color(COLORS.orange).multiplyScalar(0.25 + 1.3 * glow)} toneMapped={false} depthWrite={false} />
      </mesh>
      {/* die window on the package edge, visible from low angles */}
      <mesh position={[0, 0.15, 1.181]}>
        <planeGeometry args={[1.2, 0.08]} />
        <meshBasicMaterial map={die} color={new THREE.Color(1, 1, 1).multiplyScalar(0.6 + 1.6 * core)} toneMapped={false} />
      </mesh>
    </group>
  );
};

/* ---------------------------------------------------------------- traces */
export type Poly = { pts: [number, number][]; d0: number };

/** Manhattan + 45-degree routes from pin positions to targets. */
export function routeTraces(targets: [number, number][], seed = 1): Poly[] {
  const out: Poly[] = [];
  targets.forEach(([tx, tz], i) => {
    const ax = Math.abs(tx), az = Math.abs(tz);
    const side = ax > az ? (tx > 0 ? 0 : 2) : tz > 0 ? 1 : 3;
    const lane = ((i * 37 + seed * 11) % 11) / 10 - 0.5;
    const a = (side * Math.PI) / 2;
    const px = Math.cos(a) * 1.36 - Math.sin(a) * lane * 1.6, pz = Math.sin(a) * 1.36 + Math.cos(a) * lane * 1.6;
    const pts: [number, number][] = [[px, pz]];
    // leave the chip straight, then a 45-degree jog toward the target, then straight in
    const out1: [number, number] = [px + Math.cos(a) * 0.5, pz + Math.sin(a) * 0.5];
    pts.push(out1);
    const dx = tx - out1[0], dz = tz - out1[1];
    if (side % 2 === 0) {
      const j = Math.min(Math.abs(dz), Math.abs(dx) * 0.6) * Math.sign(dz);
      pts.push([out1[0] + Math.abs(j) * Math.sign(dx), out1[1] + j]);
    } else {
      const j = Math.min(Math.abs(dx), Math.abs(dz) * 0.6) * Math.sign(dx);
      pts.push([out1[0] + j, out1[1] + Math.abs(j) * Math.sign(dz)]);
    }
    const last = pts[pts.length - 1];
    if (side % 2 === 0) pts.push([last[0], tz]);
    else pts.push([tx, last[1]]);
    pts.push([tx, tz]);
    out.push({ pts, d0: 1.2 });
  });
  return out;
}

const stripVert = /* glsl */ `attribute float aD; attribute float aV; varying float vD; varying float vV;
  void main(){ vD = aD; vV = aV; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const stripFrag = /* glsl */ `uniform vec3 uBase; uniform vec3 uLit; uniform vec3 uHot; uniform float uFront; uniform float uWidth; uniform float uBaseA;
  varying float vD; varying float vV;
  void main(){
    float lit = step(vD, uFront);
    float hot = smoothstep(uWidth, 0.0, abs(vD - uFront)) * lit;
    float core = smoothstep(1.0, 0.2, abs(vV));
    vec3 c = mix(uBase, uLit, lit) * (0.6 + 0.6 * core) + uHot * hot * 3.2 * core;
    gl_FragColor = vec4(c, (mix(uBaseA, 1.0, lit) * 0.9 + hot) * (0.35 + 0.65 * core));
    #include <colorspace_fragment>
  }`;

/** Flat traces on the board (XZ plane at y) with a travelling activation front. */
export const FrontStrips: React.FC<{ polys: Poly[]; front: number; width?: number; y?: number; base?: string; lit?: string; hot?: string; baseA?: number; band?: number }> = ({
  polys, front, width = 0.035, y = 0.004, base = "#2B145E", lit = "#8C5CFF", hot = COLORS.orange, baseA = 0.45, band = 0.5,
}) => {
  const geo = useMemo(() => {
    const pos: number[] = [], ad: number[] = [], av: number[] = [], idx: number[] = [];
    let k = 0;
    for (const p of polys) {
      let d = p.d0;
      for (let i = 0; i < p.pts.length - 1; i++) {
        const [x0, z0] = p.pts[i], [x1, z1] = p.pts[i + 1];
        const L = Math.hypot(x1 - x0, z1 - z0);
        if (L < 1e-4) continue;
        const nx = (-(z1 - z0) / L) * width * 0.5, nz = ((x1 - x0) / L) * width * 0.5;
        pos.push(x0 + nx, y, z0 + nz, x0 - nx, y, z0 - nz, x1 + nx, y, z1 + nz, x1 - nx, y, z1 - nz);
        ad.push(d, d, d + L, d + L);
        av.push(1, -1, 1, -1);
        idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
        k += 4;
        d += L;
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("aD", new THREE.Float32BufferAttribute(ad, 1));
    g.setAttribute("aV", new THREE.Float32BufferAttribute(av, 1));
    g.setIndex(idx);
    return g;
  }, [polys, width, y]);
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: stripVert, fragmentShader: stripFrag, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
        uniforms: { uBase: { value: new THREE.Color(base) }, uLit: { value: new THREE.Color(lit) }, uHot: { value: new THREE.Color(hot) }, uFront: { value: 0 }, uWidth: { value: band }, uBaseA: { value: baseA } },
      }),
    [base, lit, hot, baseA, band],
  );
  mat.uniforms.uFront.value = front;
  return <mesh geometry={geo} material={mat} frustumCulled={false} />;
};

/** Distance along a routed trace to its end (where its node sits). */
export const polyLen = (p: Poly) => p.pts.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - p.pts[i][0], q[1] - p.pts[i][1]), p.d0);
