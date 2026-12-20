/**
 * The student's room: dark wall with a subtle night window, walnut desk, laptop (screen = live canvas texture),
 * warm brass lamp on the right, mug, notebook and pen, phone, chair, and floating dust. Lights: laptop screen as key,
 * violet rim, warm practical lamp, purple ambient, and an interactive light that follows the hero panel.
 */
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { C, SHOT } from "../src/config/cfg";
import { hash, noise1, rng, smooth } from "../src/lib/anim";
import { DESK, HINGE, LAPTOP, SCREEN, SCREEN_C, SCREEN_N, WALL_Z } from "./layout";
import { drawScreen, SCREEN_PX, screenLight } from "./screenUI";
import { heroInfo } from "./orbit";
import { MODE, useRealFrame } from "./mode";
import { drawFormatScreen, FORMAT_PX } from "./formatScreen";

/** One canvas, redrawn every frame; shared by the screen mesh and the lens reflections. */
export function useScreenTexture() {
  const frame = useRealFrame();
  const { canvas, tex } = useMemo(() => {
    const canvas = document.createElement("canvas");
    canvas.width = MODE.format ? FORMAT_PX.w : SCREEN_PX.w;
    canvas.height = MODE.format ? FORMAT_PX.h : SCREEN_PX.h;
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    return { canvas, tex };
  }, []);
  useMemo(() => {
    if (MODE.format) drawFormatScreen(canvas.getContext("2d")!, frame);
    else drawScreen(canvas.getContext("2d")!, frame);
    tex.needsUpdate = true;
  }, [frame, canvas, tex]);
  return tex;
}

const std = (color: string, roughness = 0.7, metalness = 0, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });

function windowTexture() {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 384;
  const g = c.getContext("2d")!;
  const sky = g.createLinearGradient(0, 0, 0, 384);
  sky.addColorStop(0, "#0A0618");
  sky.addColorStop(0.7, "#1A0F38");
  sky.addColorStop(1, "#2A1550");
  g.fillStyle = sky;
  g.fillRect(0, 0, 256, 384);
  const r = rng(7);
  // distant skyline with a few lit windows
  g.fillStyle = "#07040E";
  let x = 0;
  while (x < 256) {
    const bw = 18 + r() * 34, bh = 60 + r() * 150;
    g.fillRect(x, 384 - bh, bw, bh);
    for (let i = 0; i < 6; i++) {
      if (r() < 0.5) continue;
      g.fillStyle = r() < 0.7 ? "rgba(244,212,154,0.55)" : "rgba(201,165,255,0.5)";
      g.fillRect(x + 3 + r() * (bw - 6), 384 - bh + 8 + r() * (bh - 16), 2, 3);
      g.fillStyle = "#07040E";
    }
    x += bw + 2;
  }
  for (let i = 0; i < 40; i++) {
    g.fillStyle = `rgba(247,245,250,${0.2 + r() * 0.5})`;
    g.fillRect(r() * 256, r() * 180, 1, 1);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function keyboardTexture() {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 352;
  const g = c.getContext("2d")!;
  g.fillStyle = "#24222B";
  g.fillRect(0, 0, 512, 352);
  g.fillStyle = "#0E0D12";
  const rows = [14, 14, 13, 12, 11];
  rows.forEach((n, ri) => {
    const kw = 456 / 14;
    for (let i = 0; i < n; i++) g.fillRect(28 + i * kw + (14 - n) * kw * 0.5 * (ri > 0 ? 0.5 : 0), 24 + ri * 34, kw - 4, 29);
  });
  g.fillRect(28 + 456 * 0.25, 24 + 5 * 34, 456 * 0.5, 29);
  g.fillStyle = "#2D2B35"; // trackpad
  g.fillRect(170, 245, 172, 96);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Spot light whose target is part of the scene graph (so its matrix updates). */
export const Spot: React.FC<{ position: [number, number, number]; target: [number, number, number]; color: string; intensity: number; distance: number; angle: number; penumbra: number; decay: number }> = ({ position, target, ...p }) => {
  const light = useMemo(() => new THREE.SpotLight(), []);
  light.position.set(...position);
  light.target.position.set(...target);
  light.color.set(p.color);
  light.intensity = p.intensity;
  light.distance = p.distance;
  light.angle = p.angle;
  light.penumbra = p.penumbra;
  light.decay = p.decay;
  return (
    <>
      <primitive object={light} />
      <primitive object={light.target} />
    </>
  );
};

const Dust: React.FC<{ frame: number }> = ({ frame }) => {
  const { geo, mat } = useMemo(() => {
    const n = 700;
    const pos = new Float32Array(n * 3);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    const sprite = document.createElement("canvas");
    sprite.width = sprite.height = 64;
    const g = sprite.getContext("2d")!;
    const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, "rgba(255,246,229,1)");
    gr.addColorStop(0.3, "rgba(255,246,229,0.35)");
    gr.addColorStop(1, "rgba(255,246,229,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 64, 64);
    const tex = new THREE.CanvasTexture(sprite);
    const mat = new THREE.PointsMaterial({ size: 0.006, map: tex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: new THREE.Color("#F4D49A").multiplyScalar(0.9), sizeAttenuation: true });
    return { geo, mat };
  }, []);
  const a = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < a.count; i++) {
    const t = frame / 30;
    a.setXYZ(i, -1.6 + hash(i) * 3.2 + noise1(t * 0.2 + i, 1) * 0.05, 0.3 + ((hash(i * 1.7) * 2.2 + t * (0.004 + 0.01 * hash(i * 5.1))) % 2.2), -2.4 + hash(i * 3.3) * 4 + noise1(t * 0.17 + i * 2, 2) * 0.05);
  }
  a.needsUpdate = true;
  return <points geometry={geo} material={mat} userData={{ noDepth: true }} frustumCulled={false} />;
};

export const Room: React.FC<{ visible: boolean }> = ({ visible }) => {
  const frame = useCurrentFrame();
  const screenTex = useScreenTexture();
  const m = useMemo(
    () => ({
      wall: std("#0B0912", 0.95),
      floor: std("#09070D", 0.6, 0, { envMapIntensity: 0.6 }),
      wood: std("#2A1913", 0.42, 0, { envMapIntensity: 1.2 }),
      metal: std("#16141B", 0.35, 0.9, { envMapIntensity: 2 }),
      alu: std("#3A3844", 0.32, 0.85, { envMapIntensity: 2.2 }),
      brass: std(C.gold, 0.28, 1, { envMapIntensity: 3 }),
      ceramic: std("#2B1645", 0.25, 0, { envMapIntensity: 1.5 }),
      paper: std("#8E877C", 0.9),
      cover: std("#151019", 0.7),
      glossBlack: std("#060509", 0.12, 0.2, { envMapIntensity: 3 }),
      fabric: std("#0E0C13", 0.9),
      bulb: new THREE.MeshBasicMaterial({ color: new THREE.Color("#FFE2B0").multiplyScalar(1.3) }),
      shadeIn: new THREE.MeshBasicMaterial({ color: new THREE.Color("#F4B860").multiplyScalar(0.9), side: THREE.BackSide }),
      window: new THREE.MeshBasicMaterial({ map: windowTexture(), color: new THREE.Color(0.55, 0.55, 0.6) }),
      keys: new THREE.MeshStandardMaterial({ map: keyboardTexture(), roughness: 0.6, metalness: 0.3 }),
      screen: new THREE.MeshBasicMaterial({ map: screenTex, toneMapped: false }),
    }),
    [screenTex],
  );
  const sl = screenLight(frame);
  m.screen.color.setScalar(0.92);
  const hero = heroInfo(frame);
  const panelsOn = smooth(SHOT.reveal.from, SHOT.reveal.from + 20, frame) * (1 - smooth(SHOT.collapse.from + 10, SHOT.collapse.from + 40, frame));
  const lampOn = 1 - 0.85 * smooth(SHOT.collapse.from + 46, SHOT.collapse.from + 54, frame);
  const flicker = 1 + 0.02 * noise1(frame / 3, 9);
  const kz = DESK.z;
  const rimK = frame < SHOT.question.from ? 0.08 : 1; // the macro keeps the face in shadow
  return (
    <group visible={visible}>
      {/* lights */}
      <hemisphereLight args={["#2A1450", "#05030A", 0.35]} />
      <pointLight position={[SCREEN_C[0] + SCREEN_N[0] * 0.12, SCREEN_C[1] + SCREEN_N[1] * 0.12, SCREEN_C[2] + SCREEN_N[2] * 0.12]} color="#CDBDFF" intensity={0.55 * Math.min(sl, 1.25)} distance={4} decay={2} />
      <Spot position={[-0.95, 1.85, -1.25]} target={[0, 1.1, 0.05]} color={C.violet} intensity={14 * rimK} distance={6} angle={0.55} penumbra={0.7} decay={2} />
      <Spot position={[0.9, 1.7, -1.1]} target={[0, 1.1, 0.05]} color={C.lavender} intensity={4 * rimK} distance={6} angle={0.5} penumbra={0.8} decay={2} />
      <pointLight position={[0.43, 1.07, -0.5]} color="#FFC77A" intensity={0.9 * lampOn * flicker} distance={5} decay={2} />
      <Spot position={[0.43, 1.1, -0.5]} target={[0.3, 0.75, -0.55]} color="#FFC77A" intensity={2.2 * lampOn * flicker} distance={3} angle={0.75} penumbra={0.6} decay={2} />
      <pointLight position={hero.pos} color={C.champagne} intensity={0.6 * panelsOn} distance={2.5} decay={2} />

      {/* architecture */}
      <mesh position={[0, 2.2, WALL_Z]} material={m.wall}>
        <planeGeometry args={[10, 4.4]} />
      </mesh>
      <mesh position={[0, 0, -0.5]} rotation={[-Math.PI / 2, 0, 0]} material={m.floor}>
        <planeGeometry args={[10, 9]} />
      </mesh>
      <group position={[-1.25, 1.55, WALL_Z + 0.02]}>
        <mesh material={m.window}>
          <planeGeometry args={[0.95, 1.35]} />
        </mesh>
        {[-0.47, 0, 0.47].map((x) => (
          <mesh key={x} position={[x, 0, 0.01]} material={m.fabric}>
            <boxGeometry args={[0.035, 1.4, 0.02]} />
          </mesh>
        ))}
        {[-0.675, 0, 0.675].map((y) => (
          <mesh key={y} position={[0, y, 0.01]} material={m.fabric}>
            <boxGeometry args={[1.0, 0.035, 0.02]} />
          </mesh>
        ))}
      </group>
      {/* a shelf on the right wall catching the lamp */}
      <group position={[1.35, 1.35, WALL_Z + 0.16]}>
        <mesh material={m.wood}>
          <boxGeometry args={[0.9, 0.025, 0.28]} />
        </mesh>
        {[0, 1, 2, 3, 4, 5, 6].map((i) => (
          <mesh key={i} position={[-0.38 + i * 0.05 + (i > 4 ? 0.12 : 0), 0.1 + hash(i) * 0.02, 0]} rotation={[0, 0, i === 6 ? 0.25 : 0]} material={i % 3 === 0 ? m.ceramic : m.cover}>
            <boxGeometry args={[0.04, 0.18 + hash(i * 2) * 0.05, 0.2]} />
          </mesh>
        ))}
      </group>

      {/* desk */}
      <mesh position={[0, DESK.y - DESK.t / 2, kz]} material={m.wood}>
        <boxGeometry args={[DESK.w, DESK.t, DESK.d]} />
      </mesh>
      {[-1, 1].flatMap((sx) => [-1, 1].map((sz) => (
        <mesh key={`${sx}${sz}`} position={[sx * (DESK.w / 2 - 0.05), (DESK.y - DESK.t) / 2, kz + sz * (DESK.d / 2 - 0.05)]} material={m.metal}>
          <boxGeometry args={[0.035, DESK.y - DESK.t, 0.035]} />
        </mesh>
      )))}

      {/* laptop */}
      <group position={LAPTOP.base}>
        <mesh material={m.alu}>
          <boxGeometry args={[LAPTOP.w, LAPTOP.t, LAPTOP.d]} />
        </mesh>
        <mesh position={[0, LAPTOP.t / 2 + 0.0005, 0]} rotation={[-Math.PI / 2, 0, 0]} material={m.keys}>
          <planeGeometry args={[LAPTOP.w * 0.94, LAPTOP.d * 0.94]} />
        </mesh>
      </group>
      <group position={HINGE} rotation={[-LAPTOP.tilt, 0, 0]}>
        <mesh position={[0, 0.105, -0.005]} material={m.alu}>
          <boxGeometry args={[LAPTOP.w, 0.21, 0.007]} />
        </mesh>
        <mesh position={[0, 0.105, -0.001]} material={m.glossBlack}>
          <planeGeometry args={[LAPTOP.w - 0.006, 0.206]} />
        </mesh>
        <mesh position={[0, 0.012 + SCREEN.h / 2 + 0.008, 0.0004]} material={m.screen}>
          <planeGeometry args={[SCREEN.w, SCREEN.h]} />
        </mesh>
      </group>

      {/* lamp (right) */}
      <group position={[0.56, DESK.y, -0.66]}>
        <mesh position={[0, 0.008, 0]} material={m.brass}>
          <cylinderGeometry args={[0.075, 0.085, 0.016, 40]} />
        </mesh>
        <mesh position={[0, 0.21, 0]} material={m.brass}>
          <cylinderGeometry args={[0.007, 0.007, 0.42, 12]} />
        </mesh>
        <mesh position={[-0.065, 0.405, 0.075]} rotation={[0.85, 0, 0.6]} material={m.brass}>
          <cylinderGeometry args={[0.006, 0.006, 0.22, 12]} />
        </mesh>
        <group position={[-0.13, 0.36, 0.16]} rotation={[0.35, 0, 0.45]}>
          <mesh material={m.brass}>
            <cylinderGeometry args={[0.035, 0.085, 0.11, 40, 1, true]} />
          </mesh>
          <mesh material={m.shadeIn}>
            <cylinderGeometry args={[0.034, 0.084, 0.108, 40, 1, true]} />
          </mesh>
          <mesh position={[0, -0.02, 0]} material={m.bulb}>
            <sphereGeometry args={[0.026, 20, 14]} />
          </mesh>
        </group>
      </group>

      {/* mug, notebook + pen, phone */}
      <group position={[-0.44, DESK.y, -0.3]}>
        <mesh position={[0, 0.048, 0]} material={m.ceramic}>
          <cylinderGeometry args={[0.04, 0.037, 0.096, 36]} />
        </mesh>
        <mesh position={[0.045, 0.05, 0]} rotation={[0, 0, Math.PI / 2]} material={m.ceramic}>
          <torusGeometry args={[0.022, 0.006, 10, 24, Math.PI]} />
        </mesh>
      </group>
      <group position={[0.33, DESK.y, -0.26]} rotation={[0, -0.32, 0]}>
        <mesh position={[0, 0.006, 0]} material={m.cover}>
          <boxGeometry args={[0.155, 0.012, 0.215]} />
        </mesh>
        <mesh position={[0.002, 0.0125, 0]} material={m.paper}>
          <boxGeometry args={[0.145, 0.002, 0.205]} />
        </mesh>
        <mesh position={[0.02, 0.019, 0.01]} rotation={[0, 0.5, Math.PI / 2]} material={m.brass}>
          <cylinderGeometry args={[0.0045, 0.0045, 0.14, 12]} />
        </mesh>
      </group>
      <mesh position={[-0.27, DESK.y + 0.004, -0.12]} rotation={[0, 0.18, 0]} material={m.glossBlack}>
        <boxGeometry args={[0.072, 0.008, 0.15]} />
      </mesh>

      {/* chair */}
      <group position={[0, 0, 0.2]}>
        <mesh position={[0, 0.47, -0.08]} material={m.fabric}>
          <boxGeometry args={[0.48, 0.07, 0.46]} />
        </mesh>
        <mesh position={[0, 0.78, 0.17]} rotation={[-0.12, 0, 0]} material={m.fabric}>
          <boxGeometry args={[0.46, 0.4, 0.06]} />
        </mesh>
        <mesh position={[0, 0.23, -0.05]} material={m.metal}>
          <cylinderGeometry args={[0.025, 0.025, 0.42, 12]} />
        </mesh>
      </group>
      <Dust frame={frame} />
    </group>
  );
};
