/**
 * Procedural 3D building blocks (all deterministic in the Remotion frame):
 *  Ribbon        flowing silk ribbon along any curve: gradient, fresnel sheen, travelling highlights, draw-on
 *  Particles     soft atmospheric particles drifting on seeded orbits
 *  Glow          additive glow sprite (energy cores, node halos)
 *  EnergyTrail   tube that lights up along a curve behind a travelling energy particle
 *  GlowLines     batched line segments with a travelling "activation front" (circuits, networks)
 */
import { useMemo } from "react";
import { useVideoConfig } from "remotion";
import * as THREE from "three";
import { rng } from "../animations/interp";
import { useGlowTexture } from "./Stage3D";
import { useStoryFrame } from "../config/timeline";

export type V3 = [number, number, number];

/* ------------------------------------------------------------------ ribbon */
const ribbonVert = /* glsl */ `
  attribute float aU; attribute float aV;
  varying float vU; varying float vV; varying vec3 vN; varying vec3 vView;
  void main(){
    vU = aU; vV = aV;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vN = normalize(normalMatrix * normal);
    vView = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv;
  }`;
const ribbonFrag = /* glsl */ `
  uniform vec3 cA; uniform vec3 cB; uniform vec3 cC; uniform float uTime; uniform float uHead; uniform float uTail;
  uniform float uGlow; uniform float uOpacity;
  varying float vU; varying float vV; varying vec3 vN; varying vec3 vView;
  void main(){
    if (vU > uHead || vU < uTail) discard;
    vec3 col = vU < 0.5 ? mix(cA, cB, vU * 2.0) : mix(cB, cC, vU * 2.0 - 1.0);
    float facing = abs(dot(normalize(vN), normalize(vView)));
    float sheen = pow(1.0 - facing, 2.2);
    float silk = 0.5 + 0.5 * sin(vV * 3.14159 * 1.0) ;
    float flow = pow(0.5 + 0.5 * sin(vU * 34.0 - uTime * 2.6 + vV * 2.0), 18.0);
    float edge = smoothstep(1.0, 0.72, abs(vV));
    float head = smoothstep(uHead, uHead - 0.04, vU);
    float tail = smoothstep(uTail, uTail + 0.05, vU);
    vec3 c = col * (0.4 + 0.6 * silk) + col * sheen * 1.1 + vec3(1.0, 0.9, 0.78) * flow * 0.7 * uGlow;
    c *= 0.7 + uGlow * 0.6;
    gl_FragColor = vec4(c, edge * head * tail * uOpacity * (0.55 + 0.45 * silk));
    #include <colorspace_fragment>
  }`;

/** Build a ribbon strip along points; `twist` turns the strip around its tangent (radians over its length). */
export function useRibbonGeometry(pts: V3[], width: number, twist = 0, segments = 240) {
  return useMemo(() => {
    const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, "centripetal");
    const frames = curve.computeFrenetFrames(segments, false);
    const pos: number[] = [], nrm: number[] = [], au: number[] = [], av: number[] = [], idx: number[] = [];
    for (let i = 0; i <= segments; i++) {
      const u = i / segments;
      const c = curve.getPointAt(u);
      const ang = twist * u;
      const n = frames.normals[i].clone().multiplyScalar(Math.cos(ang)).add(frames.binormals[i].clone().multiplyScalar(Math.sin(ang)));
      const b = new THREE.Vector3().crossVectors(frames.tangents[i], n).normalize();
      const w = width * (0.35 + 0.65 * Math.sin(Math.PI * Math.min(1, Math.max(0, u * 1.05)))); // tapered ends
      for (const s of [-1, 1]) {
        const p = c.clone().addScaledVector(n, (s * w) / 2);
        pos.push(p.x, p.y, p.z);
        nrm.push(b.x, b.y, b.z);
        au.push(u);
        av.push(s);
      }
      if (i < segments) {
        const k = i * 2;
        idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(nrm, 3));
    g.setAttribute("aU", new THREE.Float32BufferAttribute(au, 1));
    g.setAttribute("aV", new THREE.Float32BufferAttribute(av, 1));
    g.setIndex(idx);
    return g;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [JSON.stringify(pts), width, twist, segments]);
}

export const Ribbon: React.FC<{
  pts: V3[];
  width?: number;
  twist?: number;
  colors: [string, string, string];
  head?: number; // 0..1 how much is drawn
  tail?: number;
  glow?: number;
  opacity?: number;
  speed?: number;
}> = ({ pts, width = 0.4, twist = 2, colors, head = 1, tail = 0, glow = 1, opacity = 1, speed = 1 }) => {
  const f = useStoryFrame();
  const { fps } = useVideoConfig();
  const geo = useRibbonGeometry(pts, width, twist);
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: ribbonVert,
        fragmentShader: ribbonFrag,
        transparent: true,
        depthWrite: false,
        side: THREE.DoubleSide,
        uniforms: {
          cA: { value: new THREE.Color(colors[0]) }, cB: { value: new THREE.Color(colors[1]) }, cC: { value: new THREE.Color(colors[2]) },
          uTime: { value: 0 }, uHead: { value: 1 }, uTail: { value: 0 }, uGlow: { value: 1 }, uOpacity: { value: 1 },
        },
      }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [colors.join()],
  );
  mat.uniforms.uTime.value = (f / fps) * speed;
  mat.uniforms.uHead.value = head * 1.04;
  mat.uniforms.uTail.value = tail;
  mat.uniforms.uGlow.value = glow;
  mat.uniforms.uOpacity.value = opacity;
  return <mesh geometry={geo} material={mat} frustumCulled={false} />;
};

/* --------------------------------------------------------------- particles */
const ptVert = /* glsl */ `
  attribute vec3 aSeed; uniform float uTime; uniform float uSize; uniform float uDrift; varying float vA;
  void main(){
    vec3 p = position;
    p.x += sin(uTime * 0.21 * (0.6 + aSeed.x) + aSeed.y * 6.28) * uDrift;
    p.y += sin(uTime * 0.17 * (0.6 + aSeed.y) + aSeed.z * 6.28) * uDrift * 0.8 + uTime * 0.05 * (aSeed.z - 0.3);
    p.z += cos(uTime * 0.19 * (0.6 + aSeed.z) + aSeed.x * 6.28) * uDrift;
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_PointSize = uSize * (0.35 + aSeed.x) * (300.0 / -mv.z);
    vA = 0.35 + 0.65 * (0.5 + 0.5 * sin(uTime * (0.8 + aSeed.y) + aSeed.z * 30.0));
    gl_Position = projectionMatrix * mv;
  }`;
const ptFrag = /* glsl */ `
  uniform vec3 uColor; uniform vec3 uColor2; uniform float uOpacity; varying float vA;
  void main(){
    vec2 d = gl_PointCoord - 0.5; float r = length(d);
    float a = smoothstep(0.5, 0.0, r); a *= a;
    gl_FragColor = vec4(mix(uColor2, uColor, a) * (0.6 + a), a * vA * uOpacity);
    #include <colorspace_fragment>
  }`;

export const Particles: React.FC<{
  count?: number;
  box?: [number, number, number];
  center?: V3;
  color?: string;
  color2?: string;
  size?: number;
  drift?: number;
  opacity?: number;
  seed?: number;
}> = ({ count = 400, box = [10, 10, 10], center = [0, 0, 0], color = "#C9A8FF", color2 = "#773AFF", size = 6, drift = 0.25, opacity = 0.8, seed = 3 }) => {
  const f = useStoryFrame();
  const { fps } = useVideoConfig();
  const geo = useMemo(() => {
    const r = rng(seed);
    const pos = new Float32Array(count * 3), sd = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      pos[i * 3] = center[0] + (r() - 0.5) * box[0];
      pos[i * 3 + 1] = center[1] + (r() - 0.5) * box[1];
      pos[i * 3 + 2] = center[2] + (r() - 0.5) * box[2];
      sd[i * 3] = r(); sd[i * 3 + 1] = r(); sd[i * 3 + 2] = r();
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("aSeed", new THREE.BufferAttribute(sd, 3));
    return g;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [count, seed, JSON.stringify(box), JSON.stringify(center)]);
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: ptVert, fragmentShader: ptFrag, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
        uniforms: { uTime: { value: 0 }, uSize: { value: size }, uDrift: { value: drift }, uColor: { value: new THREE.Color(color) }, uColor2: { value: new THREE.Color(color2) }, uOpacity: { value: opacity } },
      }),
    [size, drift, color, color2],
  );
  mat.uniforms.uTime.value = f / fps;
  mat.uniforms.uOpacity.value = opacity;
  return <points geometry={geo} material={mat} frustumCulled={false} />;
};

/* --------------------------------------------------------------------- glow */
export const Glow: React.FC<{ pos: V3; size: number; color: string; opacity?: number; onTop?: boolean }> = ({ pos, size, color, opacity = 1, onTop = false }) => {
  const tex = useGlowTexture(128);
  return (
    <sprite position={pos} scale={[size, size, 1]} renderOrder={onTop ? 10 : 0}>
      <spriteMaterial map={tex} color={color} transparent opacity={opacity} depthWrite={false} depthTest={!onTop} blending={THREE.AdditiveBlending} toneMapped={false} />
    </sprite>
  );
};

/* ------------------------------------------------------------ energy trail */
export function useCurve(pts: V3[], closed = false) {
  // eslint-disable-next-line react-hooks/exhaustive-deps
  return useMemo(() => new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), closed, "centripetal"), [JSON.stringify(pts), closed]);
}

class SubCurve extends THREE.Curve<THREE.Vector3> {
  constructor(private c: THREE.Curve<THREE.Vector3>, private a: number, private b: number) {
    super();
  }
  getPoint(t: number, out = new THREE.Vector3()) {
    return this.c.getPointAt(this.a + (this.b - this.a) * t, out);
  }
}

/** Bright tube from `u0` to `u1` along a curve (rebuilt per frame; small). */
export const TrailTube: React.FC<{ curve: THREE.Curve<THREE.Vector3>; u0: number; u1: number; r?: number; color: string; intensity?: number }> = ({ curve, u0, u1, r = 0.02, color, intensity = 3 }) => {
  const geo = useMemo(() => {
    if (u1 - u0 < 0.002) return null;
    const sub = new SubCurve(curve, u0, u1);
    return new THREE.TubeGeometry(sub, Math.max(8, Math.round((u1 - u0) * 200)), r, 8, false);
  }, [curve, u0, u1, r]);
  if (!geo) return null;
  return (
    <mesh geometry={geo}>
      <meshBasicMaterial color={new THREE.Color(color).multiplyScalar(intensity)} toneMapped={false} transparent opacity={0.95} />
    </mesh>
  );
};

/* ----------------------------------------------------------------- lines */
const lineVert = /* glsl */ `
  attribute float aD; varying float vD; varying float vFog;
  void main(){ vD = aD; vec4 mv = modelViewMatrix * vec4(position,1.0); vFog = -mv.z; gl_Position = projectionMatrix * mv; }`;
const lineFrag = /* glsl */ `
  uniform vec3 uBase; uniform vec3 uLit; uniform vec3 uHot; uniform float uFront; uniform float uWidth; uniform float uBaseA; uniform float uFogFar;
  varying float vD; varying float vFog;
  void main(){
    float lit = step(vD, uFront);
    float hot = smoothstep(uWidth, 0.0, abs(vD - uFront)) * lit;
    vec3 c = mix(uBase, uLit, lit) + uHot * hot * 3.0;
    float a = mix(uBaseA, 0.9, lit) * clamp(1.0 - vFog / uFogFar, 0.0, 1.0);
    gl_FragColor = vec4(c, a);
    #include <colorspace_fragment>
  }`;

/** Line segments with a per-vertex distance `d`; everything with d < front is lit, and a hot band rides the front. */
export const FrontLines: React.FC<{
  segs: { a: V3; b: V3; da: number; db: number }[];
  front: number;
  width?: number;
  base?: string;
  lit?: string;
  hot?: string;
  baseA?: number;
  fogFar?: number;
}> = ({ segs, front, width = 0.6, base = "#3A1C7A", lit = "#8E5BFF", hot = "#FF874F", baseA = 0.35, fogFar = 40 }) => {
  const geo = useMemo(() => {
    const pos: number[] = [], d: number[] = [];
    for (const s of segs) {
      pos.push(...s.a, ...s.b);
      d.push(s.da, s.db);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("aD", new THREE.Float32BufferAttribute(d, 1));
    return g;
  }, [segs]);
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: lineVert, fragmentShader: lineFrag, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
        uniforms: { uBase: { value: new THREE.Color(base) }, uLit: { value: new THREE.Color(lit) }, uHot: { value: new THREE.Color(hot) }, uFront: { value: 0 }, uWidth: { value: width }, uBaseA: { value: baseA }, uFogFar: { value: fogFar } },
      }),
    [base, lit, hot, width, baseA, fogFar],
  );
  mat.uniforms.uFront.value = front;
  return <lineSegments geometry={geo} material={mat} frustumCulled={false} />;
};
