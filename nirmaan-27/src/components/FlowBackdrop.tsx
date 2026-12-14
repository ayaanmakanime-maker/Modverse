/**
 * Full-frame flowing backdrop in the poster's language: deep violet field with silk bands of orange, gold and
 * electric violet (domain-warped noise in a fragment shader). Time is the Remotion frame.
 */
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import React, { useEffect, useMemo } from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { COLORS } from "../config/theme";

const frag = /* glsl */ `
  uniform float uTime; uniform float uWarm; uniform float uCool; uniform float uDim; uniform vec2 uShift; uniform float uZoom;
  uniform vec3 cInk; uniform vec3 cRoyal; uniform vec3 cViolet; uniform vec3 cOrange; uniform vec3 cGold;
  varying vec2 vUv;
  float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float n(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.0-2.0*f);
    return mix(mix(h(i), h(i+vec2(1,0)), u.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), u.x), u.y); }
  float fbm(vec2 p){ float v = 0.0, a = 0.5; for(int i=0;i<5;i++){ v += a*n(p); p = p*2.03 + 17.1; a *= 0.5; } return v; }
  void main(){
    vec2 p = (vUv - 0.5) * vec2(1080.0/1920.0, 1.0) * 2.0 * uZoom + uShift;
    float t = uTime * 0.06;
    vec2 q = vec2(fbm(p*0.9 + t), fbm(p*0.9 - t + 4.7));
    vec2 r = vec2(fbm(p*1.1 + 1.8*q + vec2(1.7, 9.2) + t*1.4), fbm(p*1.1 + 1.8*q + vec2(8.3, 2.8) - t*1.1));
    float f = fbm(p*0.7 + 1.6*r);
    // silk bands: iso-lines of a smooth warped field, sharpened into ribbons
    float s1 = sin((p.y*1.05 - p.x*0.6 + 1.5*r.x) * 2.2 + t*3.0);
    float bandO = pow(smoothstep(0.2, 1.0, s1), 3.0);
    float s2 = sin((p.y*0.8 + p.x*0.9 + 1.8*r.y) * 1.9 - t*2.4 + 1.3);
    float bandV = pow(smoothstep(0.25, 1.0, s2), 2.5);
    vec3 col = mix(cInk, cRoyal, smoothstep(0.3, 0.8, f) * 0.7);
    col = mix(col, cViolet * 0.85, bandV * 0.7 * uCool);
    vec3 warm = mix(cOrange * vec3(1.0, 0.82, 0.72), cGold, smoothstep(0.97, 1.0, s1) * 0.6);
    col = mix(col, warm, bandO * 0.85 * uWarm * smoothstep(0.35, 0.6, r.y));
    col += cOrange * pow(max(s1, 0.0), 60.0) * 0.2 * uWarm;
    float vig = smoothstep(1.35, 0.35, length((vUv - 0.5) * vec2(1.0, 1.35)));
    col *= mix(0.55, 1.0, vig) * uDim;
    gl_FragColor = vec4(col, 1.0);
    #include <colorspace_fragment>
  }`;
const vert = /* glsl */ `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

export type BackdropProps = { warm?: number; cool?: number; dim?: number; shift?: [number, number]; zoom?: number; speed?: number };

/** The backdrop as a screen-filling quad; usable inside any 3D stage (drawn first, behind everything). */
export const BackdropQuad: React.FC<BackdropProps> = ({ warm = 1, cool = 1, dim = 1, shift = [0, 0], zoom = 1, speed = 1 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: vert, fragmentShader: frag, depthTest: false, depthWrite: false,
        uniforms: {
          uTime: { value: 0 }, uWarm: { value: 1 }, uCool: { value: 1 }, uDim: { value: 1 }, uShift: { value: new THREE.Vector2() }, uZoom: { value: 1 },
          cInk: { value: new THREE.Color(COLORS.ink) }, cRoyal: { value: new THREE.Color(COLORS.royal) }, cViolet: { value: new THREE.Color(COLORS.violet) },
          cOrange: { value: new THREE.Color(COLORS.orange) }, cGold: { value: new THREE.Color(COLORS.gold) },
        },
      }),
    [],
  );
  mat.uniforms.uTime.value = (f / fps) * speed + 7.0;
  mat.uniforms.uWarm.value = warm;
  mat.uniforms.uCool.value = cool;
  mat.uniforms.uDim.value = dim;
  mat.uniforms.uShift.value.set(shift[0], shift[1]);
  mat.uniforms.uZoom.value = zoom;
  return (
    <mesh frustumCulled={false} material={mat} renderOrder={-1000}>
      <planeGeometry args={[2, 2]} />
    </mesh>
  );
};

const NoTone: React.FC = () => {
  const { gl } = useThree();
  useEffect(() => {
    gl.toneMapping = THREE.NoToneMapping;
  }, [gl]);
  return null;
};

/** Stand-alone backdrop (its own small canvas, upscaled: it is soft by design). */
export const FlowBackdrop: React.FC<BackdropProps & { style?: React.CSSProperties }> = ({ style, ...p }) => (
  <ThreeCanvas width={1080} height={1920} dpr={0.5} gl={{ antialias: false }} style={{ position: "absolute", inset: 0, ...style }}>
    <NoTone />
    <BackdropQuad {...p} />
  </ThreeCanvas>
);
