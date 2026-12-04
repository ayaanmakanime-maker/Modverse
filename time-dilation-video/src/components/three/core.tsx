// Shared Three.js building blocks (React Three Fiber inside Remotion's <ThreeCanvas>).
import React, { useLayoutEffect, useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { mulberry32 } from "../../lib/math";
import { earthAuxTexture, earthDayTexture, glowTexture, nebulaTexture } from "../../lib/textures";

export const BLUE = new THREE.Color("#4fb3ff");
export const GOLD = new THREE.Color("#ffc65c");

/** Imperatively positions the default camera every frame (deterministic camera moves). */
export const CameraRig: React.FC<{
  position: [number, number, number];
  lookAt: [number, number, number];
  fov?: number;
  roll?: number;
}> = ({ position, lookAt, fov = 45, roll = 0 }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  useLayoutEffect(() => {
    camera.position.set(...position);
    camera.up.set(Math.sin(roll), Math.cos(roll), 0);
    camera.lookAt(...lookAt);
    if (camera.fov !== fov) {
      camera.fov = fov;
    }
    camera.near = 0.05;
    camera.far = 4000;
    camera.updateProjectionMatrix();
  });
  return null;
};

const starVert = /* glsl */ `
  attribute float size; attribute vec3 color; attribute float phase;
  uniform float uTime; uniform float uOpacity; uniform float uHalfH;
  varying vec3 vColor; varying float vAlpha;
  void main() {
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    float tw = 0.72 + 0.28 * sin(uTime * (0.8 + phase * 2.2) + phase * 40.0);
    float px = size * projectionMatrix[1][1] * uHalfH / max(0.001, -mv.z);
    vAlpha = tw * uOpacity * clamp(px / 1.6, 0.25, 1.0);
    gl_PointSize = clamp(px, 1.6, 90.0);
    vColor = color;
    gl_Position = projectionMatrix * mv;
  }`;
const starFrag = /* glsl */ `
  varying vec3 vColor; varying float vAlpha;
  void main() {
    vec2 c = gl_PointCoord - 0.5;
    float r2 = dot(c, c) * 4.0;
    float a = (exp(-r2 * 14.0) * 1.25 + exp(-r2 * 3.0) * 0.28) * vAlpha;
    if (a < 0.008) discard;
    gl_FragColor = vec4(vColor * a, a);
  }`;

/** Procedural starfield: blue/white/gold stars, a few bright ones with halos, twinkling. */
export const Starfield: React.FC<{
  count?: number;
  radius?: number;
  depth?: number;
  seed?: number;
  t: number;
  opacity?: number;
  shell?: boolean;
  sizeScale?: number;
}> = ({ count = 5000, radius = 400, depth = 0, seed = 7, t, opacity = 1, shell = true, sizeScale = 1 }) => {
  const geom = useMemo(() => {
    const r = mulberry32(seed);
    const pos = new Float32Array(count * 3), col = new Float32Array(count * 3);
    const size = new Float32Array(count), phase = new Float32Array(count);
    const palette = [new THREE.Color("#cfe6ff"), new THREE.Color("#8fc8ff"), new THREE.Color("#ffd98a"), new THREE.Color("#ffffff"), new THREE.Color("#6fa8ff")];
    for (let i = 0; i < count; i++) {
      let x, y, z;
      if (shell) {
        const u = r() * 2 - 1, th = r() * Math.PI * 2;
        const rr = radius * (0.55 + 0.45 * r());
        const s = Math.sqrt(1 - u * u);
        x = rr * s * Math.cos(th); y = rr * u; z = rr * s * Math.sin(th);
      } else {
        x = (r() - 0.5) * radius * 2; y = (r() - 0.5) * radius * 2; z = -r() * depth;
      }
      pos.set([x, y, z], i * 3);
      const c = palette[Math.floor(Math.pow(r(), 1.4) * palette.length)];
      col.set([c.r, c.g, c.b], i * 3);
      const big = r() < 0.025;
      size[i] = (big ? 1.8 + r() * 2.8 : 0.5 + Math.pow(r(), 3) * 1.1) * (radius / 400) * sizeScale;
      phase[i] = r();
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    g.setAttribute("size", new THREE.BufferAttribute(size, 1));
    g.setAttribute("phase", new THREE.BufferAttribute(phase, 1));
    return g;
  }, [count, radius, depth, seed, shell, sizeScale]);
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: starVert,
        fragmentShader: starFrag,
        uniforms: { uTime: { value: 0 }, uOpacity: { value: 1 }, uHalfH: { value: 960 } },
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
      }),
    []
  );
  mat.uniforms.uTime.value = t;
  mat.uniforms.uOpacity.value = opacity;
  return <points geometry={geom} material={mat} frustumCulled={false} />;
};

/** Inside-out sphere carrying the baked nebula texture. */
export const NebulaSky: React.FC<{ seed?: number; opacity?: number; rotation?: [number, number, number]; hue?: number }> = ({
  seed = 1,
  opacity = 1,
  rotation = [0, 0, 0],
  hue = 0,
}) => {
  const tex = nebulaTexture(seed, hue);
  return (
    <mesh rotation={rotation} renderOrder={-10}>
      <sphereGeometry args={[1500, 48, 24]} />
      <meshBasicMaterial map={tex} side={THREE.BackSide} transparent opacity={opacity} depthWrite={false} toneMapped={false} />
    </mesh>
  );
};

/** Additive glow sprite. */
export const Glow: React.FC<{
  position?: [number, number, number];
  color?: THREE.ColorRepresentation;
  scale?: number | [number, number];
  opacity?: number;
}> = ({ position = [0, 0, 0], color = "#7ad7ff", scale = 1, opacity = 1 }) => {
  const tex = glowTexture();
  const s: [number, number, number] = Array.isArray(scale) ? [scale[0], scale[1], 1] : [scale, scale, 1];
  return (
    <sprite position={position} scale={s}>
      <spriteMaterial map={tex} color={color} transparent opacity={opacity} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
    </sprite>
  );
};

const earthVert = /* glsl */ `
  varying vec2 vUv; varying vec3 vN; varying vec3 vV;
  void main() {
    vUv = uv;
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vN = normalize(mat3(modelMatrix) * normal);
    vV = normalize(cameraPosition - wp.xyz);
    gl_Position = projectionMatrix * viewMatrix * wp;
  }`;
const earthFrag = /* glsl */ `
  uniform sampler2D uDay; uniform sampler2D uAux; uniform vec3 uSun; uniform float uCloudShift;
  varying vec2 vUv; varying vec3 vN; varying vec3 vV;
  void main() {
    vec4 day = texture2D(uDay, vUv);
    float clouds = texture2D(uAux, vUv + vec2(uCloudShift, 0.0)).r;
    float city = texture2D(uAux, vUv).g;
    vec3 N = normalize(vN); vec3 L = normalize(uSun); vec3 V = normalize(vV);
    float d = dot(N, L);
    float lit = smoothstep(-0.12, 0.35, d);
    vec3 col = day.rgb * (0.03 + 1.25 * lit);
    vec3 H = normalize(L + V);
    col += (1.0 - day.a) * pow(max(dot(N, H), 0.0), 320.0) * vec3(1.0, 0.86, 0.6) * 0.25 * lit;
    col = mix(col, vec3(0.92, 0.95, 1.0) * (0.04 + 1.1 * lit), clouds * 0.9);
    float night = 1.0 - smoothstep(-0.25, 0.05, d);
    col += vec3(1.0, 0.72, 0.32) * city * night * (1.0 - clouds) * 1.6;
    float fr = pow(1.0 - max(dot(N, V), 0.0), 2.5);
    col += vec3(0.25, 0.6, 1.0) * fr * (0.15 + 0.85 * smoothstep(-0.3, 0.4, d));
    gl_FragColor = vec4(col, 1.0);
  }`;
const atmoFrag = /* glsl */ `
  uniform vec3 uSun; varying vec3 vN; varying vec3 vV;
  void main() {
    // back faces of a 1.075x shell: d = 0 at the outer silhouette, ~0.37 at the planet's limb
    vec3 N = normalize(vN); vec3 V = normalize(vV);
    float d = -dot(N, V);
    float a = pow(smoothstep(0.0, 0.4, d), 2.2);
    float lit = smoothstep(-0.5, 0.5, dot(N, normalize(uSun)));
    gl_FragColor = vec4(vec3(0.3, 0.65, 1.0) * a * (0.12 + 1.1 * lit), 1.0);
  }`;

/** Procedural Earth with clouds, ocean glint, night-side city lights and an atmosphere halo. */
export const Earth: React.FC<{
  radius?: number;
  spin?: number;
  sun?: [number, number, number];
  position?: [number, number, number];
  tilt?: number;
  t?: number;
}> = ({ radius = 1, spin = 0, sun = [1, 0.3, 0.6], position = [0, 0, 0], tilt = 0.41, t = 0 }) => {
  const day = earthDayTexture();
  const aux = earthAuxTexture();
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: earthVert,
        fragmentShader: earthFrag,
        uniforms: { uDay: { value: day }, uAux: { value: aux }, uSun: { value: new THREE.Vector3() }, uCloudShift: { value: 0 } },
      }),
    [day, aux]
  );
  const atmo = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: earthVert,
        fragmentShader: atmoFrag,
        uniforms: { uSun: { value: new THREE.Vector3() } },
        side: THREE.BackSide,
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      }),
    []
  );
  mat.uniforms.uSun.value.set(...sun);
  mat.uniforms.uCloudShift.value = t * 0.004;
  atmo.uniforms.uSun.value.set(...sun);
  return (
    <group position={position} rotation={[-0.4, 0, tilt]}>
      <mesh material={mat} rotation={[0, spin, 0]}>
        <sphereGeometry args={[radius, 96, 64]} />
      </mesh>
      <mesh material={atmo} scale={1.075}>
        <sphereGeometry args={[radius, 64, 32]} />
      </mesh>
    </group>
  );
};

/** Procedural interstellar spacecraft (nose along +Y): hull, habitat ring, engine glow scaled by thrust. */
export const Spacecraft: React.FC<{
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
  thrust?: number;
  t?: number;
}> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, thrust = 1, t = 0 }) => {
  const hull = useMemo(() => {
    const pts = [
      [0, -1.0], [0.16, -1.0], [0.2, -0.85], [0.2, 0.2], [0.17, 0.6], [0.1, 0.95], [0.035, 1.15], [0, 1.2],
    ].map(([x, y]) => new THREE.Vector2(x, y));
    return new THREE.LatheGeometry(pts, 36);
  }, []);
  const bell = useMemo(() => new THREE.LatheGeometry([[0.08, 0], [0.13, -0.12], [0.2, -0.28]].map(([x, y]) => new THREE.Vector2(x, y)), 28), []);
  const flicker = 0.85 + 0.15 * Math.sin(t * 47) * Math.sin(t * 31);
  const th = Math.max(0, thrust);
  return (
    <group position={position} rotation={rotation} scale={scale}>
      <mesh geometry={hull}>
        <meshStandardMaterial color="#dfe7f2" metalness={0.55} roughness={0.3} />
      </mesh>
      {/* habitat ring + spokes */}
      <group position={[0, 0.05, 0]} rotation={[0, t * 0.6, 0]}>
        <mesh rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.62, 0.06, 14, 64]} />
          <meshStandardMaterial color="#c9d4e4" metalness={0.6} roughness={0.35} />
        </mesh>
        <mesh rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.62, 0.064, 6, 64, Math.PI * 2]} />
          <meshBasicMaterial color="#8fdcff" wireframe transparent opacity={0.35} toneMapped={false} />
        </mesh>
        {[0, 1, 2, 3].map((i) => (
          <mesh key={i} rotation={[0, (i * Math.PI) / 2, Math.PI / 2]}>
            <cylinderGeometry args={[0.018, 0.018, 1.24, 8]} />
            <meshStandardMaterial color="#9fb0c6" metalness={0.7} roughness={0.4} />
          </mesh>
        ))}
      </group>
      {/* window band */}
      <mesh position={[0, 0.62, 0]}>
        <cylinderGeometry args={[0.172, 0.178, 0.06, 36]} />
        <meshBasicMaterial color="#8fdcff" toneMapped={false} />
      </mesh>
      {/* radiator fins */}
      {[0, 1].map((i) => (
        <mesh key={i} rotation={[0, i * Math.PI, 0]} position={[0, -0.55, 0]}>
          <boxGeometry args={[0.9, 0.36, 0.015]} />
          <meshStandardMaterial color="#7f8ea3" metalness={0.5} roughness={0.5} emissive="#1a3a66" emissiveIntensity={0.4} />
        </mesh>
      ))}
      <mesh geometry={bell} position={[0, -1.0, 0]}>
        <meshStandardMaterial color="#8a93a3" metalness={0.8} roughness={0.3} side={THREE.DoubleSide} />
      </mesh>
      <group position={[0, -1.3, 0]}>
        <Glow position={[0, 0, 0]} color="#fff0c8" scale={0.9 * th * flicker + 0.05} opacity={Math.min(1, th * 1.5)} />
        <Glow position={[0, -0.5 * th, 0]} color="#ffb44a" scale={[1.0 * th + 0.05, 2.6 * th + 0.05]} opacity={0.8 * Math.min(1, th)} />
        <Glow position={[0, -1.4 * th, 0]} color="#4fb3ff" scale={[1.3 * th + 0.05, 3.4 * th + 0.05]} opacity={0.45 * Math.min(1, th)} />
      </group>
    </group>
  );
};

/** Lighting rig for the few lit (standard material) objects. */
export const Lights: React.FC<{ sun?: [number, number, number] }> = ({ sun = [5, 3, 6] }) => (
  <>
    <ambientLight intensity={0.25} color="#8fb4ff" />
    <directionalLight position={sun} intensity={2.6} color="#fff1d6" />
    <directionalLight position={[-sun[0], -1, -sun[2]]} intensity={0.8} color="#4fb3ff" />
  </>
);

/**
 * Glowing grid of lines on the plane y = height(x, z), fading toward its edges.
 * Positions are recomputed every frame, so the surface can warp over time.
 */
export const WarpGrid: React.FC<{
  extent?: number;
  lines?: number;
  seg?: number;
  height?: (x: number, z: number) => number;
  color?: THREE.ColorRepresentation;
  opacity?: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
  fadePower?: number;
  version?: number;
}> = ({ extent = 10, lines = 41, seg = 120, height = () => 0, color = "#4fb3ff", opacity = 1, position = [0, 0, 0], rotation = [0, 0, 0], fadePower = 1.6, version = 0 }) => {
  const nVerts = lines * 2 * seg * 2;
  const geom = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(nVerts * 3), 3));
    g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(nVerts * 3), 3));
    return g;
  }, [nVerts]);
  const base = useMemo(() => new THREE.Color(color), [color]);
  useMemo(() => {
    const pos = geom.attributes.position.array as Float32Array;
    const col = geom.attributes.color.array as Float32Array;
    let k = 0;
    const put = (x: number, z: number) => {
      const y = height(x, z);
      pos[k * 3] = x; pos[k * 3 + 1] = y; pos[k * 3 + 2] = z;
      const r = Math.min(1, Math.sqrt(x * x + z * z) / extent);
      const f = Math.pow(1 - r, fadePower) * opacity;
      col[k * 3] = base.r * f; col[k * 3 + 1] = base.g * f; col[k * 3 + 2] = base.b * f;
      k++;
    };
    for (let axis = 0; axis < 2; axis++)
      for (let i = 0; i < lines; i++) {
        const u = -extent + (2 * extent * i) / (lines - 1);
        for (let s = 0; s < seg; s++) {
          const a = -extent + (2 * extent * s) / seg, b = -extent + (2 * extent * (s + 1)) / seg;
          if (axis === 0) { put(u, a); put(u, b); } else { put(a, u); put(b, u); }
        }
      }
    geom.attributes.position.needsUpdate = true;
    geom.attributes.color.needsUpdate = true;
    geom.computeBoundingSphere();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [geom, height, base, opacity, extent, lines, seg, fadePower, version]);
  return (
    <lineSegments geometry={geom} position={position} rotation={rotation} frustumCulled={false}>
      <lineBasicMaterial vertexColors transparent blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
    </lineSegments>
  );
};

/** Star streaks flying past the camera (looking down -z); `warp` 0..1 stretches them. */
export const WarpStreaks: React.FC<{ count?: number; t: number; travel: number; warp: number; seed?: number; opacity?: number }> = ({ count = 900, t, travel, warp, seed = 3, opacity = 1 }) => {
  const DEPTH = 220;
  const base = useMemo(() => {
    const r = mulberry32(seed);
    return Array.from({ length: count }, () => {
      const a = r() * Math.PI * 2, rad = 3 + Math.pow(r(), 0.7) * 60;
      return { x: Math.cos(a) * rad, y: Math.sin(a) * rad, z: r() * DEPTH, gold: r() < 0.3 };
    });
  }, [count, seed]);
  const geom = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(count * 6), 3));
    g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(count * 6), 3));
    return g;
  }, [count]);
  const pos = geom.attributes.position.array as Float32Array;
  const col = geom.attributes.color.array as Float32Array;
  const len = 0.3 + warp * 26;
  base.forEach((s, i) => {
    const z = -(((s.z + travel) % DEPTH + DEPTH) % DEPTH);
    pos.set([s.x, s.y, z, s.x, s.y, z - len], i * 6);
    const fade = Math.min(1, (DEPTH + z) / 40) * opacity * (0.35 + 0.65 * Math.min(1, warp * 3));
    const c = s.gold ? [1, 0.78, 0.36] : [0.55, 0.8, 1];
    col.set([c[0] * fade, c[1] * fade, c[2] * fade, 0, 0, 0], i * 6);
  });
  geom.attributes.position.needsUpdate = true;
  geom.attributes.color.needsUpdate = true;
  void t;
  return (
    <lineSegments geometry={geom} frustumCulled={false}>
      <lineBasicMaterial vertexColors transparent blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
    </lineSegments>
  );
};
