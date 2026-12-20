/**
 * Format cut, shot 1: top-down macro of a dark backlit laptop keyboard. The backlight dims, then keys light one by
 * one (each with a small press) until two rows read NIRMAAN / 2027. Light leaks between the keycaps from a glow layer
 * under them; the legends sit on a layer just above the caps.
 */
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { C, FMT, FS } from "../src/config/cfg";
import { ease, inv, smooth } from "../src/lib/anim";
import { KB } from "./camera";
import { Spot } from "./Room";

const P = 0.0185; // key pitch (m)
const GAP = 0.0029;
const KEY_H = 0.0042;
type Key = { label: string; w: number; row: number; x: number; z: number; d: number };

const ROWS: [string, number][][] = [
  [["esc", 1.5], ...["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12"].map((k) => [k, 1] as [string, number]), ["", 1.5]],
  [..."`1234567890-=".split("").map((k) => [k, 1] as [string, number]), ["delete", 2]],
  [["tab", 1.5], ..."QWERTYUIOP[]".split("").map((k) => [k, 1] as [string, number]), ["\\", 1.5]],
  [["caps", 1.75], ..."ASDFGHJKL;'".split("").map((k) => [k, 1] as [string, number]), ["return", 2.25]],
  [["shift", 2.25], ..."ZXCVBNM,./".split("").map((k) => [k, 1] as [string, number]), ["shift", 2.75]],
  [["fn", 1], ["control", 1], ["option", 1], ["command", 1.25], ["", 5.5], ["command", 1.25], ["option", 1], ["◀", 1], ["▲▼", 1], ["▶", 1]],
];
/** Display keys: NIRMAAN on S..K of the home row, 2027 on C..N below it (both centred on 6.25 units). */
const DISPLAY: { row: number; idx: number; ch: string; at: number }[] = [
  ...FMT.keysRows[0].split("").map((ch, k) => ({ row: 3, idx: 2 + k, ch, at: 36 + k * 5 })),
  ...FMT.keysRows[1].split("").map((ch, k) => ({ row: 4, idx: 3 + k, ch, at: 74 + k * 4 })),
];
const CENTER_U = 6.25;

function layout(): Key[] {
  const keys: Key[] = [];
  let z = 0;
  ROWS.forEach((row, r) => {
    const d = r === 0 ? 0.62 : 1;
    let u = 0;
    for (const [label, w] of row) {
      keys.push({ label, w, row: r, x: (u + w / 2 - CENTER_U) * P, z: (z + d / 2 - 4.0) * P, d });
      u += w;
    }
    z += d;
  });
  return keys;
}
// rows 3 and 4 straddle z = 0 (row 3 centre at -0.38P, row 4 at +0.62P)

const TEX = { w: 2048, h: 1100 };
const EXT = { x0: -CENTER_U * P - 0.004, x1: (15 - CENTER_U) * P + 0.004, z0: -4.0 * P - 0.004, z1: 2.0 * P + 0.004 };
const toPx = (x: number, z: number): [number, number] => [((x - EXT.x0) / (EXT.x1 - EXT.x0)) * TEX.w, ((z - EXT.z0) / (EXT.z1 - EXT.z0)) * TEX.h];
const pxPerM = TEX.w / (EXT.x1 - EXT.x0);

function makeCanvas() {
  const c = document.createElement("canvas");
  c.width = TEX.w;
  c.height = TEX.h;
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return { c, t };
}

export const Keyboard: React.FC<{ visible: boolean }> = ({ visible }) => {
  const f = useCurrentFrame();
  const keys = useMemo(layout, []);
  const res = useMemo(() => {
    const geos = new Map<string, THREE.BufferGeometry>();
    const geo = (w: number, d: number) => {
      const k = `${w}:${d}`;
      if (!geos.has(k)) geos.set(k, new RoundedBoxGeometry(w * P - GAP, KEY_H, d * P - GAP, 3, 0.0014));
      return geos.get(k)!;
    };
    const cap = new THREE.MeshStandardMaterial({ color: "#0C0B10", roughness: 0.5, metalness: 0.15, envMapIntensity: 1.4 });
    const deck = new THREE.MeshStandardMaterial({ color: "#17151D", roughness: 0.36, metalness: 0.85, envMapIntensity: 1.6 });
    const legend = makeCanvas();
    const glow = makeCanvas();
    const add = (map: THREE.Texture) => new THREE.MeshBasicMaterial({ map, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
    return { geo, cap, deck, legend, glow, legendMat: add(legend.t), glowMat: add(glow.t) };
  }, []);

  const lit = (row: number, idx: number) => DISPLAY.find((d) => d.row === row && d.idx === idx);
  const back = 0.55 * smooth(4, 16, f) * (1 - 0.82 * smooth(24, 40, f)); // backlight of all the other legends
  const nLit = DISPLAY.filter((d) => f >= d.at).length;

  useMemo(() => {
    const g = res.legend.c.getContext("2d")!;
    const gg = res.glow.c.getContext("2d")!;
    g.clearRect(0, 0, TEX.w, TEX.h);
    gg.clearRect(0, 0, TEX.w, TEX.h);
    g.textAlign = "center";
    g.textBaseline = "middle";
    const rowIdx: number[] = [0, 0, 0, 0, 0, 0];
    for (const k of keys) {
      const idx = rowIdx[k.row]++;
      const [px, pz] = toPx(k.x, k.z);
      const kw = (k.w * P - GAP) * pxPerM, kd = (k.d * P - GAP) * pxPerM;
      const d = lit(k.row, idx);
      if (d && f >= d.at) {
        const on = ease.out(inv(d.at, d.at + 5, f));
        const pulse = 1 + 0.6 * Math.exp(-(f - d.at) / 4);
        // the lit key: bright legend with a soft violet halo, and light leaking out around the cap
        g.save();
        g.globalAlpha = on;
        g.shadowColor = C.lavender;
        g.shadowBlur = 26;
        g.fillStyle = C.ivory;
        g.font = `600 ${kd * 0.5}px Inter`;
        g.fillText(d.ch, px, pz + kd * 0.02);
        g.shadowBlur = 0;
        g.fillText(d.ch, px, pz + kd * 0.02);
        g.restore();
        const halo = gg.createRadialGradient(px, pz, kw * 0.3, px, pz, kw * 0.95);
        halo.addColorStop(0, `rgba(201,165,255,${0.9 * on * pulse})`);
        halo.addColorStop(1, "rgba(112,39,170,0)");
        gg.fillStyle = halo;
        gg.fillRect(px - kw, pz - kd, kw * 2, kd * 2);
        continue;
      }
      // ordinary legend, dimmed with the backlight; the display keys keep a faint ghost until they light
      const a = d ? Math.max(back, 0.1 * smooth(20, 40, f)) : back;
      if (a <= 0.003 || !k.label) continue;
      g.globalAlpha = a;
      g.fillStyle = "#B9B0D6";
      const single = k.label.length === 1 || /^F\d+$/.test(k.label);
      g.font = `500 ${single ? kd * (k.row === 0 ? 0.36 : 0.32) : kd * 0.2}px Inter`;
      if (single) g.fillText(k.label, px, pz);
      else {
        g.textAlign = "left";
        g.fillText(k.label, px - kw / 2 + kw * 0.1 / k.w, pz + kd * 0.28);
        g.textAlign = "center";
      }
      g.globalAlpha = 1;
      gg.fillStyle = `rgba(150,120,220,${a * 0.32})`;
      gg.fillRect(px - kw / 2 - 6, pz - kd / 2 - 6, kw + 12, kd + 12);
    }
    res.legend.t.needsUpdate = true;
    res.glow.t.needsUpdate = true;
  }, [f, keys, res, back]);

  const cx = (EXT.x0 + EXT.x1) / 2, cz = (EXT.z0 + EXT.z1) / 2, W = EXT.x1 - EXT.x0, D = EXT.z1 - EXT.z0;
  const rowIdx: number[] = [0, 0, 0, 0, 0, 0];
  return (
    <group visible={visible} position={KB}>
      <Spot position={[-0.25, 0.55, -0.35]} target={[0, 0, 0]} color={C.violet} intensity={0.8} distance={2} angle={0.6} penumbra={0.9} decay={2} />
      <pointLight position={[0.3, 0.35, 0.3]} color="#8C88A0" intensity={0.25} distance={2} decay={2} />
      <pointLight position={[0, 0.03, 0.004]} color={C.lavender} intensity={0.004 * nLit} distance={0.4} decay={2} />
      <mesh position={[cx, -0.006, cz - 0.02]} material={res.deck}>
        <boxGeometry args={[W + 0.04, 0.012, D + 0.1]} />
      </mesh>
      <mesh position={[cx, 0.0004, cz]} rotation={[-Math.PI / 2, 0, 0]} material={res.glowMat}>
        <planeGeometry args={[W, D]} />
      </mesh>
      {keys.map((k, n) => {
        const idx = rowIdx[k.row]++;
        const d = lit(k.row, idx);
        const press = d ? 0.0013 * Math.sin(Math.PI * inv(d.at - 1, d.at + 4, f)) : 0;
        return <mesh key={n} geometry={res.geo(k.w, k.d)} material={res.cap} position={[k.x, KEY_H / 2 + 0.0006 - press, k.z]} />;
      })}
      <mesh position={[cx, KEY_H + 0.0009, cz]} rotation={[-Math.PI / 2, 0, 0]} material={res.legendMat}>
        <planeGeometry args={[W, D]} />
      </mesh>
    </group>
  );
};
