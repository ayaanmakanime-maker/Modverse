/**
 * 3D stage: a Remotion ThreeCanvas (React Three Fiber, advanced once per Remotion frame) with a keyframed camera,
 * a procedural studio environment for reflections (drei Environment + Lightformers, rendered once), fog, and a
 * postprocessing chain (bloom with a luminance threshold, optional depth of field, SMAA, vignette).
 */
import { useFrame, useThree } from "@react-three/fiber";
import { Environment, Lightformer } from "@react-three/drei";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { BokehPass } from "three/examples/jsm/postprocessing/BokehPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { FXAAShader } from "three/examples/jsm/shaders/FXAAShader.js";
import { ThreeCanvas } from "@remotion/three";
import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { ease, Ease } from "../animations/easing";
import { lerp } from "../animations/interp";
import { COLORS } from "../config/theme";
import { useStoryFrame } from "../config/timeline";

export type V3 = [number, number, number];
export type CamKey = { f: number; pos: V3; at: V3; fov?: number; roll?: number; e?: Ease };

/** Camera from keyframes (frames are scene-relative). Positions and targets glide with a cinematic curve. */
export function camAt(frame: number, keys: CamKey[]) {
  if (frame <= keys[0].f) return keys[0];
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1], b = keys[i];
    if (frame <= b.f) {
      const t = (b.e ?? ease.cinematic)((frame - a.f) / (b.f - a.f));
      const L = (x: V3, y: V3) => x.map((v, j) => lerp(v, y[j], t)) as V3;
      return { f: frame, pos: L(a.pos, b.pos), at: L(a.at, b.at), fov: lerp(a.fov ?? 35, b.fov ?? 35, t), roll: lerp(a.roll ?? 0, b.roll ?? 0, t) };
    }
  }
  return keys[keys.length - 1];
}

const CamRig: React.FC<{ keys: CamKey[] }> = ({ keys }) => {
  const f = useStoryFrame();
  const { camera } = useThree();
  const k = camAt(f, keys);
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.set(...k.pos);
  cam.up.set(Math.sin(k.roll ?? 0), Math.cos(k.roll ?? 0), 0);
  cam.lookAt(...k.at);
  if (cam.fov !== (k.fov ?? 35)) {
    cam.fov = k.fov ?? 35;
    cam.updateProjectionMatrix();
  }
  cam.updateMatrixWorld();
  return null;
};

const GL: React.FC<{ exposure: number; fog?: [string, number, number]; bg: string }> = ({ exposure, fog, bg }) => {
  const { gl, scene } = useThree();
  useEffect(() => {
    gl.toneMapping = THREE.NeutralToneMapping; // keeps the palette's saturation (AgX greys out the orange)
    gl.toneMappingExposure = exposure;
    gl.outputColorSpace = THREE.SRGBColorSpace;
    scene.background = new THREE.Color(bg);
    scene.fog = fog ? new THREE.Fog(fog[0], fog[1], fog[2]) : null;
  }, [gl, scene, exposure, fog, bg]);
  return null;
};

/** Studio reflections: soft violet and warm gold strip lights, rendered once into a cube map. */
export const StudioEnv: React.FC<{ warm?: number; cool?: number }> = ({ warm = 1, cool = 1 }) => (
  <Environment resolution={256} frames={1}>
    <Lightformer form="rect" intensity={2.2 * warm} color={COLORS.gold} position={[0, 4, -3]} rotation={[Math.PI / 2.4, 0, 0]} scale={[8, 1.2, 1]} />
    <Lightformer form="rect" intensity={1.6 * cool} color={COLORS.violet} position={[-5, 1, 1]} rotation={[0, Math.PI / 2, 0]} scale={[6, 3, 1]} />
    <Lightformer form="rect" intensity={1.4 * warm} color={COLORS.orange} position={[5, 0.5, 0]} rotation={[0, -Math.PI / 2, 0]} scale={[5, 2, 1]} />
    <Lightformer form="ring" intensity={2.5} color="#ffffff" position={[0, 6, 2]} scale={2.5} />
    <Lightformer form="rect" intensity={1.8} color="#FFF1DE" position={[0, 7, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[7, 7, 1]} />
    <Lightformer form="rect" intensity={0.6} color={COLORS.royal} position={[0, -4, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[10, 10, 1]} />
  </Environment>
);

const VignetteShader = {
  uniforms: { tDiffuse: { value: null }, darkness: { value: 0.55 }, offset: { value: 0.28 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float darkness; uniform float offset; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tDiffuse, vUv); vec2 d = (vUv - 0.5) * vec2(1.0, 1.25); float v = smoothstep(0.85, offset, length(d));
      gl_FragColor = vec4(c.rgb * mix(1.0 - darkness, 1.0, v), c.a); }`,
};

/**
 * Postprocessing with three.js's own EffectComposer, rendered from R3F's frame callback (priority 1), so it runs exactly
 * once per Remotion frame: scene -> (depth of field) -> bloom (luminance threshold) -> tone mapping/sRGB -> vignette -> FXAA.
 */
const Post: React.FC<{ fx: PostFx }> = ({ fx }) => {
  const { gl, scene, camera, size } = useThree();
  const composer = useMemo(() => {
    const c = new EffectComposer(gl);
    c.addPass(new RenderPass(scene, camera));
    if (fx.dof) c.addPass(new BokehPass(scene, camera, { focus: fx.dof.focus, aperture: fx.dof.range, maxblur: fx.dof.bokeh }));
    const bloom = new UnrealBloomPass(new THREE.Vector2(size.width / 2, size.height / 2), fx.bloom ?? 1.1, fx.radius ?? 0.72, fx.threshold ?? 0.62);
    c.addPass(bloom);
    c.addPass(new OutputPass());
    const v = new ShaderPass(VignetteShader);
    v.uniforms.darkness.value = fx.vignette ?? 0.55;
    c.addPass(v);
    const aa = new ShaderPass(FXAAShader);
    aa.uniforms.resolution.value.set(1 / size.width, 1 / size.height);
    c.addPass(aa);
    c.setSize(size.width, size.height);
    return c;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gl, scene, camera, size.width, size.height, JSON.stringify(fx)]);
  useEffect(() => () => composer.dispose(), [composer]);
  useFrame(() => composer.render(), 1);
  return null;
};

export type PostFx = { bloom?: number; threshold?: number; radius?: number; dof?: { focus: number; range: number; bokeh: number } | null; vignette?: number };

export const Stage3D: React.FC<{
  cam: CamKey[];
  children: React.ReactNode;
  bg?: string;
  fog?: [string, number, number];
  exposure?: number;
  fx?: PostFx;
  env?: boolean;
  envWarm?: number;
  style?: React.CSSProperties;
}> = ({ cam, children, bg = COLORS.ink, fog, exposure = 1, fx = {}, env = true, envWarm = 1, style }) => {
  const k0 = cam[0];
  const camera = useMemo(() => ({ fov: k0.fov ?? 35, near: 0.05, far: 300, position: k0.pos }), [k0]);
  return (
    <ThreeCanvas width={1080} height={1920} camera={camera} gl={{ antialias: false, powerPreference: "high-performance", stencil: false }} dpr={1} style={{ position: "absolute", inset: 0, ...style }}>
      <GL exposure={exposure} fog={fog} bg={bg} />
      <CamRig keys={cam} />
      {env && <StudioEnv warm={envWarm} />}
      {children}
      <Post fx={fx} />
    </ThreeCanvas>
  );
};

/** Radial soft sprite texture (glows, particles). */
export function useGlowTexture(size = 128, inner = "rgba(255,255,255,1)", outer = "rgba(255,255,255,0)") {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = c.height = size;
    const g = c.getContext("2d")!;
    const r = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    r.addColorStop(0, inner);
    r.addColorStop(0.25, inner.replace(/[\d.]+\)$/, "0.45)"));
    r.addColorStop(1, outer);
    g.fillStyle = r;
    g.fillRect(0, 0, size, size);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [size, inner, outer]);
}

/** Canvas texture redrawn only when `key` changes. */
export function useCanvasTexture(w: number, h: number, key: string | number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void) {
  const { canvas, tex } = useMemo(() => {
    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    return { canvas, tex };
  }, [w, h]);
  useMemo(() => {
    const g = canvas.getContext("2d")!;
    g.clearRect(0, 0, w, h);
    draw(g, w, h);
    tex.needsUpdate = true;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, canvas, tex]);
  return tex;
}
