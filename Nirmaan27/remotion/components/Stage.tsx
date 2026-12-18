/**
 * 3D stage: a Remotion ThreeCanvas (React Three Fiber, advanced once per Remotion frame) driven by a camera function of
 * the frame, with a postprocessing chain written on three.js's own EffectComposer:
 *   scene -> depth of field (focus racks per shot) -> bloom (luminance threshold) -> tone map / sRGB -> grade, vignette, grain -> FXAA
 */
import { useFrame, useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import React, { useEffect, useMemo } from "react";
import { useCurrentFrame } from "remotion";
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { BokehPass } from "three/examples/jsm/postprocessing/BokehPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { FXAAShader } from "three/examples/jsm/shaders/FXAAShader.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import type { CamState } from "./camera";

/** Depth of field that ignores additive glows and particles (userData.noDepth), so sprites never punch holes in the blur. */
class DofPass extends BokehPass {
  render(renderer: THREE.WebGLRenderer, writeBuffer: THREE.WebGLRenderTarget, readBuffer: THREE.WebGLRenderTarget, deltaTime: number, maskActive: boolean) {
    const s = (this as unknown as { scene: THREE.Scene }).scene;
    const hidden: THREE.Object3D[] = [];
    s.traverseVisible((o) => {
      if (o.userData.noDepth) hidden.push(o);
    });
    hidden.forEach((o) => (o.visible = false));
    super.render(renderer, writeBuffer, readBuffer, deltaTime, maskActive);
    hidden.forEach((o) => (o.visible = true));
  }
}

const GradeShader = {
  uniforms: { tDiffuse: { value: null }, uVig: { value: 0.5 }, uGrain: { value: 0.035 }, uSeed: { value: 0 }, uLift: { value: new THREE.Color("#100820") }, uFade: { value: 1 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse; uniform float uVig; uniform float uGrain; uniform float uSeed; uniform vec3 uLift; uniform float uFade;
    varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + uSeed) * 43758.5453); }
    void main(){
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      // split-tone: shadows lean violet, highlights lean champagne (subtle)
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
      c = mix(c, c * vec3(0.94, 0.9, 1.08) + uLift * 0.35, (1.0 - smoothstep(0.0, 0.35, l)) * 0.6);
      c = mix(c, c * vec3(1.05, 1.0, 0.92), smoothstep(0.55, 1.0, l) * 0.5);
      vec2 d = (vUv - 0.5) * vec2(1.0, 1.15);
      float v = smoothstep(0.88, 0.2, length(d));
      c *= mix(1.0 - uVig, 1.0, v);
      float g = (h(vUv * 1000.0) - 0.5) * uGrain;
      c += g * (0.35 + 0.65 * (1.0 - l));
      gl_FragColor = vec4(c * uFade, 1.0);
    }`,
};

export type PostFx = { bloom: number; threshold: number; radius: number; vignette: number; grain: number };

const Rig: React.FC<{ cam: (f: number, aspect: number) => CamState; fx: PostFx }> = ({ cam, fx }) => {
  const frame = useCurrentFrame();
  const { gl, scene, camera, size } = useThree();
  const aspect = size.width / size.height;
  const k = cam(frame, aspect);

  const pipe = useMemo(() => {
    const c = new EffectComposer(gl);
    c.addPass(new RenderPass(scene, camera));
    const dof = new DofPass(scene, camera, { focus: 2, aperture: 0.002, maxblur: 0.008 });
    c.addPass(dof);
    const bloom = new UnrealBloomPass(new THREE.Vector2(size.width / 2, size.height / 2), fx.bloom, fx.radius, fx.threshold);
    c.addPass(bloom);
    c.addPass(new OutputPass());
    const grade = new ShaderPass(GradeShader);
    c.addPass(grade);
    const aa = new ShaderPass(FXAAShader);
    aa.uniforms.resolution.value.set(1 / size.width, 1 / size.height);
    c.addPass(aa);
    c.setSize(size.width, size.height);
    return { c, dof, bloom, grade };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gl, scene, camera, size.width, size.height]);
  useEffect(() => () => pipe.c.dispose(), [pipe]);

  // camera
  const p = camera as THREE.PerspectiveCamera;
  p.position.set(...k.pos);
  p.up.set(Math.sin(k.roll), Math.cos(k.roll), 0);
  p.lookAt(...k.at);
  if (p.fov !== k.fov || p.near !== k.near) {
    p.fov = k.fov;
    p.near = k.near;
    p.far = k.far;
    p.updateProjectionMatrix();
  }
  p.updateMatrixWorld();
  // post uniforms
  const u = pipe.dof.uniforms as Record<string, { value: number }>;
  pipe.dof.enabled = k.aperture > 0;
  u.focus.value = k.focus;
  u.aperture.value = k.aperture;
  u.maxblur.value = k.maxblur;
  u.nearClip.value = p.near;
  u.farClip.value = p.far;
  pipe.bloom.strength = fx.bloom * k.bloom;
  const g = pipe.grade.uniforms as Record<string, { value: number }>;
  g.uVig.value = fx.vignette;
  g.uGrain.value = fx.grain;
  g.uSeed.value = (frame % 97) * 1.37;
  g.uFade.value = k.fade;

  useFrame(() => pipe.c.render(), 1);
  return null;
};

const Env: React.FC<{ bg: string }> = ({ bg }) => {
  const { gl, scene } = useThree();
  useEffect(() => {
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.0;
    gl.outputColorSpace = THREE.SRGBColorSpace;
    scene.background = new THREE.Color(bg);
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    scene.environmentIntensity = 0.18; // reflections only; the room stays dark
    return () => {
      env.dispose();
      pm.dispose();
    };
  }, [gl, scene, bg]);
  return null;
};

export const Stage: React.FC<{ width: number; height: number; cam: (f: number, aspect: number) => CamState; fx: PostFx; bg: string; children: React.ReactNode }> = ({ width, height, cam, fx, bg, children }) => {
  const camera = useMemo(() => ({ fov: 40, near: 0.02, far: 400, position: [0, 1.5, 3] as [number, number, number] }), []);
  return (
    <ThreeCanvas width={width} height={height} camera={camera} gl={{ antialias: false, powerPreference: "high-performance", stencil: false }} dpr={1} style={{ position: "absolute", inset: 0 }}>
      <Env bg={bg} />
      <Rig cam={cam} fx={fx} />
      {children}
    </ThreeCanvas>
  );
};
