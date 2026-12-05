import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import React, { useEffect, useMemo } from "react";
import { useVideoConfig } from "remotion";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

/**
 * 3D rendering engine: a deterministic Three.js stage for offline rendering.
 *  - frame-driven only (no clocks, no useFrame timing): every prop derives from the Remotion frame
 *  - ACES filmic tone mapping, sRGB output, physically-correct lights
 *  - PMREM-filtered studio environment for real reflections on PBR materials
 */
/**
 * Product-photography environment: a dark cyclorama lit by emissive softboxes. Metallic and
 * clear-coated surfaces pick up long, soft highlight gradients (the "studio render" look) instead of
 * the flat fill of a generic room probe.
 */
function studioScene(): THREE.Scene {
  const scene = new THREE.Scene();
  const room = new THREE.Mesh(new THREE.BoxGeometry(20, 20, 20), new THREE.MeshBasicMaterial({ color: new THREE.Color("#07050C"), side: THREE.BackSide }));
  scene.add(room);
  const box = (w: number, h: number, color: string, power: number, pos: [number, number, number], rot: [number, number, number]) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(power), side: THREE.DoubleSide }));
    m.position.set(...pos);
    m.rotation.set(...rot);
    scene.add(m);
  };
  box(9, 5, "#F4EEFF", 3.2, [-3.5, 6.5, 3], [Math.PI / 2.4, 0, 0.3]); // large overhead key softbox
  box(1.2, 9, "#9B6BFF", 4.0, [8.5, 0.5, -2], [0, -Math.PI / 2.2, 0]); // violet strip, right-rear
  box(1.0, 7, "#CFC4FF", 2.2, [-8.5, 0, 1.5], [0, Math.PI / 2.1, 0]); // cool strip, left
  box(8, 1.2, "#E07A4E", 1.6, [1, -6.5, 2], [-Math.PI / 2.3, 0, 0]); // warm floor kicker (ember)
  // large frontal gradient softbox: gives flat faces a soft light-to-dark falloff, like a scrim
  if (typeof document !== "undefined") {
    const c = document.createElement("canvas");
    c.width = c.height = 256;
    const g = c.getContext("2d")!;
    const grd = g.createRadialGradient(90, 70, 10, 128, 128, 190);
    grd.addColorStop(0, "#ffffff");
    grd.addColorStop(0.45, "#8f86a8");
    grd.addColorStop(1, "#000000");
    g.fillStyle = grd;
    g.fillRect(0, 0, 256, 256);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    const scrim = new THREE.Mesh(new THREE.PlaneGeometry(16, 11), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(1.5, 1.45, 1.6), side: THREE.DoubleSide }));
    scrim.position.set(-1, 1.5, 9.5);
    scrim.rotation.set(0, Math.PI, 0);
    scene.add(scrim);
  }
  return scene;
}

const Environment: React.FC<{ intensity: number; rotation: number; kind: "studio" | "room" }> = ({ intensity, rotation, kind }) => {
  const { gl, scene } = useThree();
  const env = useMemo(() => {
    const pmrem = new THREE.PMREMGenerator(gl);
    const rt = pmrem.fromScene(kind === "studio" ? studioScene() : new RoomEnvironment(), 0.02);
    pmrem.dispose();
    return rt;
  }, [gl, kind]);
  useEffect(() => {
    scene.environment = env.texture;
    scene.environmentIntensity = intensity;
    scene.environmentRotation = new THREE.Euler(0, rotation, 0);
  }, [env, scene, intensity, rotation]);
  return null;
};

const RendererSetup: React.FC<{ exposure: number }> = ({ exposure }) => {
  const { gl } = useThree();
  useEffect(() => {
    // Khronos PBR Neutral: keeps brand hues true (ACES pushes violet toward blue)
    gl.toneMapping = THREE.NeutralToneMapping;
    gl.toneMappingExposure = exposure;
    gl.outputColorSpace = THREE.SRGBColorSpace;
  }, [gl, exposure]);
  return null;
};

export const Stage3D: React.FC<{
  children: React.ReactNode;
  camera?: { position: [number, number, number]; fov: number; target?: [number, number, number] };
  envIntensity?: number;
  envRotation?: number;
  exposure?: number;
  env?: "studio" | "room";
  style?: React.CSSProperties;
}> = ({ children, camera = { position: [0, 0, 6], fov: 30 }, envIntensity = 0.6, envRotation = 0, exposure = 1, env = "studio", style }) => {
  const { width, height } = useVideoConfig();
  return (
    <ThreeCanvas
      width={width}
      height={height}
      style={{ position: "absolute", inset: 0, ...style }}
      gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: "high-performance" }}
      dpr={1}
      camera={{ position: camera.position, fov: camera.fov, near: 0.1, far: 100 }}
    >
      <RendererSetup exposure={exposure} />
      <Environment intensity={envIntensity} rotation={envRotation} kind={env} />
      <CameraTarget target={camera.target ?? [0, 0, 0]} position={camera.position} fov={camera.fov} />
      {children}
    </ThreeCanvas>
  );
};

const CameraTarget: React.FC<{ target: [number, number, number]; position: [number, number, number]; fov: number }> = ({ target, position, fov }) => {
  const { camera } = useThree();
  camera.position.set(...position);
  (camera as THREE.PerspectiveCamera).fov = fov;
  camera.lookAt(...target);
  (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
  return null;
};

/** Three-point studio rig matching the style profile: soft key above-left, violet rim behind, warm bounce below. */
export const StudioRig: React.FC<{ keyLight?: number; rim?: number; bounce?: number; rimColor?: string; bounceColor?: string; keyPos?: [number, number, number]; localKey?: number }> = ({
  keyLight: k = 2.2,
  rim = 3.2,
  bounce = 0.9,
  rimColor = "#8B5CF6",
  bounceColor = "#D0643C",
  keyPos = [-3, 4, 5],
  localKey = 0,
}) => (
  <>
    <directionalLight position={keyPos} intensity={k} color="#F3EEFF" />
    {localKey > 0 && <pointLight position={[-1.6, 1.8, 3.2]} intensity={localKey * 10} distance={9} decay={2} color="#FFFFFF" />}
    <directionalLight position={[2.5, 1.5, -4]} intensity={rim} color={rimColor} />
    <pointLight position={[0, -3.5, 2]} intensity={bounce * 12} distance={12} decay={2} color={bounceColor} />
    <ambientLight intensity={0.04} />
  </>
);
