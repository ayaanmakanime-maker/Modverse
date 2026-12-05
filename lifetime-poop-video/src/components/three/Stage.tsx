// One 3D "set": Remotion <ThreeCanvas> with a deterministic camera (dolly / orbit / shake),
// gradient sky, fog for atmospheric depth, sun with soft shadow maps, hemisphere fill,
// a procedural studio environment map for PBR reflections, and post-processing
// (depth of field focused on the subject, bloom on bright highlights).
import React, { useLayoutEffect, useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { PostFX } from "./PostFX";
import { H, W, useT } from "../../lib/timeline";
import { noise3 } from "../../lib/math";

export type V3 = [number, number, number];
export type Cam = { position: V3; lookAt: V3; fov?: number; roll?: number };

const CameraRig: React.FC<Cam & { shake: number; t: number }> = ({ position, lookAt, fov = 40, roll = 0, shake, t }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  useLayoutEffect(() => {
    const sx = shake * (noise3(t * 9, 1.3, 0) - 0.5), sy = shake * (noise3(0, t * 9, 4.1) - 0.5);
    camera.position.set(position[0] + sx, position[1] + sy, position[2]);
    camera.up.set(Math.sin(roll + shake * 0.06 * (noise3(t * 7, 9, 2) - 0.5)), Math.cos(roll), 0);
    camera.lookAt(lookAt[0] + sx * 0.6, lookAt[1] + sy * 0.6, lookAt[2]);
    camera.fov = fov;
    camera.near = 0.1;
    camera.far = 900;
    camera.updateProjectionMatrix();
  });
  return null;
};

const skyVert = `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`;
const skyFrag = `uniform vec3 top; uniform vec3 mid; uniform vec3 bot; varying vec3 vP;
  void main(){ float h = vP.y; vec3 c = h > 0.0 ? mix(mid, top, pow(clamp(h,0.0,1.0), 0.6)) : mix(mid, bot, clamp(-h*3.0,0.0,1.0)); gl_FragColor = vec4(c,1.0); }`;

/** Big gradient dome (top / horizon / below-horizon colours). */
export const Sky: React.FC<{ top: string; mid: string; bot?: string; radius?: number }> = ({ top, mid, bot, radius = 400 }) => {
  const u = useMemo(() => ({ top: { value: new THREE.Color() }, mid: { value: new THREE.Color() }, bot: { value: new THREE.Color() } }), []);
  u.top.value.set(top);
  u.mid.value.set(mid);
  u.bot.value.set(bot ?? mid);
  return (
    <mesh renderOrder={-10}>
      <sphereGeometry args={[radius, 32, 16]} />
      <shaderMaterial uniforms={u} vertexShader={skyVert} fragmentShader={skyFrag} side={THREE.BackSide} depthWrite={false} fog={false} />
    </mesh>
  );
};

const EnvAndTone: React.FC<{ envIntensity: number; exposure: number }> = ({ envIntensity, exposure }) => {
  const { gl, scene } = useThree();
  const env = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const tex = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    pm.dispose();
    return tex;
  }, [gl]);
  useLayoutEffect(() => {
    scene.environment = env;
    scene.environmentIntensity = envIntensity;
    gl.toneMapping = THREE.NeutralToneMapping;
    gl.toneMappingExposure = exposure;
  });
  return null;
};

export type StageProps = {
  cam: Cam;
  shake?: number;
  sky?: { top: string; mid: string; bot?: string } | null;
  background?: string;
  fog?: { color: string; near: number; far: number } | null;
  sun?: { position: V3; target?: V3; color?: string; intensity?: number; size?: number; mapSize?: number };
  hemi?: { sky: string; ground: string; intensity: number };
  ambient?: number;
  envIntensity?: number;
  exposure?: number;
  /** depth of field: world point to keep sharp (default: camera target); null disables */
  focus?: V3 | null;
  blur?: number;
  bloom?: number;
  children?: React.ReactNode;
};

export const Stage: React.FC<StageProps> = ({
  cam, shake = 0, sky, background = "#000", fog, sun, hemi, ambient = 0.25, envIntensity = 0.55, exposure = 1.0,
  focus, blur = 2.2, bloom = 0.14, children,
}) => {
  const t = useT();
  const sunPos = sun?.position ?? [8, 14, 9];
  const sunTarget = sun?.target ?? [0, 0, 0];
  const size = sun?.size ?? 14;
  const light = useMemo(() => new THREE.DirectionalLight(), []);
  useLayoutEffect(() => {
    light.target.position.set(...sunTarget);
    light.target.updateMatrixWorld();
  });
  const focusPoint = focus === null ? null : (focus ?? cam.lookAt);
  return (
    <ThreeCanvas width={W} height={H} shadows style={{ position: "absolute", inset: 0 }} gl={{ antialias: false, powerPreference: "high-performance" }}>
      <CameraRig {...cam} shake={shake} t={t} />
      <EnvAndTone envIntensity={envIntensity} exposure={exposure} />
      <color attach="background" args={[background]} />
      {fog ? <fog attach="fog" args={[fog.color, fog.near, fog.far]} /> : null}
      {sky ? <Sky {...sky} /> : null}
      <ambientLight intensity={ambient} />
      {hemi ? <hemisphereLight args={[hemi.sky, hemi.ground, hemi.intensity]} /> : null}
      <primitive
        object={light}
        position={sunPos}
        color={sun?.color ?? "#fff4e0"}
        intensity={sun?.intensity ?? 2.2}
        castShadow
        shadow-mapSize={[sun?.mapSize ?? 2048, sun?.mapSize ?? 2048]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
        shadow-radius={4}
        shadow-camera-left={-size}
        shadow-camera-right={size}
        shadow-camera-top={size}
        shadow-camera-bottom={-size}
        shadow-camera-near={0.5}
        shadow-camera-far={120}
      />
      <primitive object={light.target} />
      {children}
      <PostFX focus={focusPoint} bloom={bloom} aperture={blur * 0.00016} />
    </ThreeCanvas>
  );
};

/** Smooth camera path through keyframes [time, cam]. Eased between keys. */
export function camPath(t: number, keys: [number, Cam][]): Cam {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, a] = keys[i], [t1, b] = keys[i + 1];
    if (t <= t1) {
      const x = (t - t0) / Math.max(1e-6, t1 - t0);
      const e = x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
      const L = (p: V3, q: V3): V3 => [p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e, p[2] + (q[2] - p[2]) * e];
      return { position: L(a.position, b.position), lookAt: L(a.lookAt, b.lookAt), fov: (a.fov ?? 40) + ((b.fov ?? 40) - (a.fov ?? 40)) * e, roll: (a.roll ?? 0) + ((b.roll ?? 0) - (a.roll ?? 0)) * e };
    }
  }
  return keys[keys.length - 1][1];
}

/** Orbit position around a target. */
export const orbit = (target: V3, radius: number, angle: number, height: number): V3 => [
  target[0] + Math.sin(angle) * radius, target[1] + height, target[2] + Math.cos(angle) * radius,
];

/** Decaying shake envelope for impacts at the given times. */
export const shakeAt = (t: number, hits: number[], amp = 0.5, decay = 4) =>
  hits.reduce((a, h) => (t >= h ? a + amp * Math.exp(-(t - h) * decay) : a), 0);
