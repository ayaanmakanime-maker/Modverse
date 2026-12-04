// Stylised Schwarzschild black hole: horizon, shadow, photon ring, Doppler-beamed
// accretion disk and a lensed image of the disk's far side wrapping over the top.
import React, { useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Glow } from "./core";

const diskVert = /* glsl */ `
  varying vec2 vP;
  void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const diskFrag = /* glsl */ `
  uniform float uTime; uniform float uIn; uniform float uOut; uniform float uLensed; uniform float uOpacity;
  varying vec2 vP;
  void main() {
    float r = length(vP);
    float a = atan(vP.y, vP.x);
    float omega = 1.4 / pow(r, 1.5);
    float ph = a + uTime * omega;
    float lr = log(r);
    float n = 0.5 + 0.25 * sin(ph * 3.0 + lr * 15.0) + 0.15 * sin(ph * 7.0 - lr * 26.0 + 1.3) + 0.1 * sin(ph * 13.0 + lr * 41.0 + 2.1);
    float x = clamp((r - uIn) / (uOut - uIn), 0.0, 1.0);
    float temp = pow(1.0 - x, 1.6);
    vec3 col = mix(vec3(1.0, 0.36, 0.08), vec3(1.0, 0.74, 0.34), smoothstep(0.0, 0.55, temp));
    col = mix(col, vec3(0.92, 0.96, 1.0), smoothstep(0.65, 1.0, temp));
    float edge = smoothstep(0.0, 0.08, x) * (1.0 - smoothstep(0.75, 1.0, x));
    float doppler = 1.0 + 0.75 * cos(a);           // approaching side is beamed brighter
    float lens = mix(1.0, 0.25 + 0.75 * smoothstep(-0.3, 0.9, sin(a)) + 0.35 * smoothstep(-0.4, -0.95, sin(a)), uLensed);
    float b = (0.16 + 1.15 * temp) * (0.45 + 0.65 * n) * doppler * edge * lens * uOpacity;
    gl_FragColor = vec4(col * b, 1.0);
  }`;

const makeDiskMat = (lensed: number) =>
  new THREE.ShaderMaterial({
    vertexShader: diskVert,
    fragmentShader: diskFrag,
    uniforms: { uTime: { value: 0 }, uIn: { value: 1.6 }, uOut: { value: 6 }, uLensed: { value: lensed }, uOpacity: { value: 1 } },
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
  });

/** Faces the camera every frame. */
const Billboard: React.FC<{ children: React.ReactNode; position?: [number, number, number] }> = ({ children, position = [0, 0, 0] }) => {
  const ref = useRef<THREE.Group>(null);
  const camera = useThree((s) => s.camera);
  useLayoutEffect(() => {
    ref.current?.quaternion.copy(camera.quaternion);
  });
  return (
    <group ref={ref} position={position}>
      {children}
    </group>
  );
};

export const BlackHole: React.FC<{ t: number; position?: [number, number, number]; tilt?: number; opacity?: number }> = ({ t, position = [0, 0, 0], tilt = 0.12, opacity = 1 }) => {
  const disk = useMemo(() => makeDiskMat(0), []);
  const halo = useMemo(() => makeDiskMat(1), []);
  disk.uniforms.uTime.value = t;
  halo.uniforms.uTime.value = t * 0.9 + 3;
  disk.uniforms.uOpacity.value = opacity;
  halo.uniforms.uOpacity.value = 0.85 * opacity;
  halo.uniforms.uIn.value = 1.25;
  halo.uniforms.uOut.value = 2.9;
  return (
    <group position={position}>
      {/* horizon (r = r_s = 1) and the dark shadow region around it */}
      <mesh renderOrder={2}>
        <sphereGeometry args={[1, 48, 32]} />
        <meshBasicMaterial color="#000" />
      </mesh>
      <Billboard>
        <mesh position={[0, 0, -0.02]} renderOrder={1}>
          <ringGeometry args={[1.25, 2.95, 128, 1]} />
          <primitive object={halo} attach="material" />
        </mesh>
        <mesh renderOrder={3}>
          <circleGeometry args={[1.22, 96]} />
          <meshBasicMaterial color="#000" />
        </mesh>
        {/* photon ring */}
        <mesh renderOrder={4}>
          <ringGeometry args={[1.22, 1.29, 160, 1]} />
          <meshBasicMaterial color="#ffe2b0" transparent opacity={0.9 * opacity} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
        </mesh>
        <mesh renderOrder={4}>
          <ringGeometry args={[1.2, 1.45, 160, 1]} />
          <meshBasicMaterial color="#ffb35a" transparent opacity={0.22 * opacity} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
        </mesh>
      </Billboard>
      {/* accretion disk in the equatorial plane */}
      <mesh rotation={[-Math.PI / 2 + tilt, 0, 0]} renderOrder={5}>
        <ringGeometry args={[1.6, 6, 192, 8]} />
        <primitive object={disk} attach="material" />
      </mesh>
      <Glow color="#ff9a3c" scale={14} opacity={0.12 * opacity} />
      <Glow color="#7ab8ff" scale={30} opacity={0.08 * opacity} />
    </group>
  );
};
