/**
 * Format cut, shot 2: a hero still life on a dark glossy surface, lit from above in violet: a gold trophy (the prize),
 * a silver AI chip (the challenge) and a small cut crystal. The surface reflection is a mirrored copy seen through a
 * translucent floor, which is cheap and stable in software WebGL.
 */
import React, { useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { C } from "../src/config/cfg";
import { trophyGeometry } from "../panels/Panels";
import { PROD } from "./camera";
import { Spot } from "./Room";

function backdrop() {
  const c = document.createElement("canvas");
  c.width = 64;
  c.height = 512;
  const g = c.getContext("2d")!;
  const gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, "#2A1A5E");
  gr.addColorStop(0.45, "#140C2C");
  gr.addColorStop(1, "#05030A");
  g.fillStyle = gr;
  g.fillRect(0, 0, 64, 512);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const Objects: React.FC<{ m: ReturnType<typeof useMats>; f: number }> = ({ m, f }) => (
  <>
    {/* trophy */}
    <group position={[-0.085, 0, -0.015]} rotation={[0, 0.6 + f * 0.004, 0]} scale={0.62}>
      <mesh geometry={m.trophy} material={m.gold} />
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * 0.07, 0.178, 0]} rotation={[0, 0, s * -Math.PI / 2]} material={m.gold}>
          <torusGeometry args={[0.026, 0.0045, 12, 32, Math.PI]} />
        </mesh>
      ))}
    </group>
    {/* AI chip */}
    <group position={[0.088, 0, 0.0]} rotation={[0, -0.45, 0]}>
      <mesh position={[0, 0.0075, 0]} geometry={m.chipBody} material={m.silver} />
      <mesh position={[0, 0.0152, 0]} geometry={m.die} material={m.dieMat} />
      <mesh position={[0, 0.0158, 0]} rotation={[-Math.PI / 2, 0, 0]} material={m.goldLine}>
        <ringGeometry args={[0.031, 0.0325, 4, 1, Math.PI / 4]} />
      </mesh>
      {Array.from({ length: 40 }, (_, n) => {
        const side = Math.floor(n / 10), k = (n % 10) - 4.5;
        const a = (side * Math.PI) / 2;
        const x = Math.cos(a) * 0.058 - Math.sin(a) * k * 0.0095;
        const z = Math.sin(a) * 0.058 + Math.cos(a) * k * 0.0095;
        return (
          <mesh key={n} position={[x, 0.004, z]} rotation={[0, -a, 0]} material={m.gold}>
            <boxGeometry args={[0.009, 0.0025, 0.0042]} />
          </mesh>
        );
      })}
    </group>
    {/* crystal */}
    <mesh position={[0.012, 0.024, 0.075]} rotation={[0.2, f * 0.012, 0.15]} scale={[1, 1.35, 1]} material={m.crystal}>
      <octahedronGeometry args={[0.018, 0]} />
    </mesh>
  </>
);

function useMats() {
  return useMemo(() => {
    const env = { envMapIntensity: 1.6 };
    return {
      trophy: trophyGeometry(),
      chipBody: new RoundedBoxGeometry(0.112, 0.015, 0.112, 3, 0.004),
      die: new RoundedBoxGeometry(0.062, 0.0016, 0.062, 2, 0.0006),
      gold: new THREE.MeshStandardMaterial({ color: C.gold, metalness: 1, roughness: 0.26, side: THREE.DoubleSide, ...env }),
      goldLine: new THREE.MeshBasicMaterial({ color: C.champagne, toneMapped: false }),
      silver: new THREE.MeshStandardMaterial({ color: "#C3C6D2", metalness: 1, roughness: 0.22, side: THREE.DoubleSide, ...env }),
      dieMat: new THREE.MeshStandardMaterial({ color: "#0B0910", metalness: 0.4, roughness: 0.12, side: THREE.DoubleSide, envMapIntensity: 3 }),
      crystal: new THREE.MeshStandardMaterial({ color: "#EFE6FF", metalness: 0.95, roughness: 0.04, flatShading: true, side: THREE.DoubleSide, envMapIntensity: 2.5 }),
      floor: new THREE.MeshStandardMaterial({ color: "#07050C", metalness: 0.3, roughness: 0.3, transparent: true, opacity: 0.82, envMapIntensity: 0.6 }),
      back: new THREE.MeshBasicMaterial({ map: backdrop() }),
    };
  }, []);
}

export const Product: React.FC<{ visible: boolean }> = ({ visible }) => {
  const f = useCurrentFrame();
  const m = useMats();
  return (
    <group visible={visible} position={PROD}>
      <Spot position={[0.05, 0.75, -0.25]} target={[0, 0, 0]} color="#8C7BFF" intensity={4} distance={3} angle={0.45} penumbra={0.8} decay={2} />
      <Spot position={[-0.6, 0.35, 0.5]} target={[0, 0.05, 0]} color="#FFE3B8" intensity={0.9} distance={3} angle={0.5} penumbra={0.9} decay={2} />
      <Spot position={[0.55, 0.2, -0.5]} target={[0, 0.05, 0]} color={C.lavender} intensity={1.6} distance={3} angle={0.5} penumbra={0.9} decay={2} />
      <mesh position={[0, 0.6, -1.4]} material={m.back}>
        <planeGeometry args={[5, 1.6]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -0.3]} material={m.floor}>
        <planeGeometry args={[5, 3]} />
      </mesh>
      <Objects m={m} f={f} />
      {/* reflection: the same objects mirrored under the translucent floor */}
      <group scale={[1, -1, 1]}>
        <Objects m={m} f={f} />
      </group>
    </group>
  );
};
