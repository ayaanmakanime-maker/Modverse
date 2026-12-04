// Procedurally generated textures, baked once per render tab and cached.
// Baking avoids per-pixel fractal noise in shaders, which is costly on software WebGL.
import * as THREE from "three";
import { fbm3, mulberry32, noise3, smooth, clamp } from "./math";

const cache = new Map<string, THREE.Texture>();
const memo = <T extends THREE.Texture>(key: string, make: () => T): T => {
  if (!cache.has(key)) cache.set(key, make());
  return cache.get(key) as T;
};

const dirFromUV = (u: number, v: number): [number, number, number] => {
  const lon = (u - 0.5) * Math.PI * 2;
  const lat = (0.5 - v) * Math.PI;
  return [Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon)];
};

function dataTex(w: number, h: number, fill: (u: number, v: number, out: number[]) => void) {
  const data = new Uint8Array(w * h * 4);
  const px = [0, 0, 0, 0];
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      fill((x + 0.5) / w, (y + 0.5) / h, px);
      const o = (y * w + x) * 4;
      data[o] = clamp(px[0]) * 255;
      data[o + 1] = clamp(px[1]) * 255;
      data[o + 2] = clamp(px[2]) * 255;
      data[o + 3] = clamp(px[3]) * 255;
    }
  }
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.flipY = true;
  t.needsUpdate = true;
  return t;
}

/** Deep-space nebula: dark blue gas with faint gold dust lanes (equirectangular). */
export const nebulaTexture = (seed = 1, hueShift = 0) =>
  memo(`nebula-${seed}-${hueShift}`, () =>
    dataTex(1024, 512, (u, v, o) => {
      const [x, y, z] = dirFromUV(u, v);
      const s = seed * 7.13;
      const wx = fbm3(x * 1.6 + s, y * 1.6, z * 1.6, 4);
      const wy = fbm3(x * 1.6, y * 1.6 + s, z * 1.6 + 3.1, 4);
      const n = fbm3(x * 2.2 + wx * 1.8, y * 2.2 + wy * 1.8, z * 2.2 + s, 5);
      const dust = fbm3(x * 9 + 11, y * 9 + s, z * 9, 4);
      const band = Math.exp(-Math.pow(y * 2.4 - 0.25 * Math.sin(x * 3 + s), 2)); // galactic-plane band
      const gas = smooth((n - 0.42) / 0.38) * (0.35 + 0.65 * band);
      const gold = Math.pow(smooth((dust - 0.6) / 0.22), 2) * band * 0.3;
      const r = 0.008 + gas * (0.05 + hueShift * 0.14) + gold * 0.5;
      const g = 0.012 + gas * 0.13 + gold * 0.36;
      const b = 0.035 + gas * 0.4 + gold * 0.12;
      o[0] = r; o[1] = g; o[2] = b; o[3] = 1;
    })
  );

/** Earth: RGB albedo, A = land mask. */
export const earthDayTexture = () =>
  memo("earth-day", () =>
    dataTex(2048, 1024, (u, v, o) => {
      const [x, y, z] = dirFromUV(u, v);
      const e = fbm3(x * 1.7 + 3, y * 1.7, z * 1.7 - 2, 7) + 0.12 * (noise3(x * 9, y * 9, z * 9) - 0.5);
      const lat = Math.abs(y);
      const land = smooth((e - 0.525) / 0.012); // anti-aliased coastline
      const coast = smooth((e - 0.49) / 0.035);
      const h = smooth((e - 0.53) / 0.2);
      const dry = smooth((fbm3(x * 4, y * 4 + 5, z * 4, 4) - 0.45) / 0.2) * (1 - smooth((lat - 0.55) / 0.2));
      const lr = 0.09 + 0.2 * dry + 0.15 * h, lg = 0.16 + 0.1 * dry + 0.1 * h, lb = 0.08 + 0.04 * dry + 0.06 * h;
      const d = smooth((0.53 - e) / 0.25);
      const or = 0.01 + 0.035 * coast, og = 0.05 + 0.1 * coast - 0.02 * d, ob = 0.15 + 0.12 * coast - 0.05 * d;
      let r = or + (lr - or) * land, g = og + (lg - og) * land, b = ob + (lb - ob) * land;
      const ice = smooth((lat - 0.94 + 0.03 * noise3(x * 6, y * 6, z * 6)) / 0.025);
      r += (0.62 - r) * ice; g += (0.68 - g) * ice; b += (0.75 - b) * ice;
      o[0] = r; o[1] = g; o[2] = b; o[3] = land;
    })
  );

/** Earth aux: R = clouds, G = city lights. */
export const earthAuxTexture = () =>
  memo("earth-aux", () =>
    dataTex(1024, 512, (u, v, o) => {
      const [x, y, z] = dirFromUV(u, v);
      const c = fbm3(x * 3.8 + 9, y * 7.0, z * 3.8, 6);
      const clouds = Math.pow(smooth((c - 0.47) / 0.3), 1.6) * 0.7 * (1 - smooth((Math.abs(y) - 0.7) / 0.2));
      const e = fbm3(x * 1.7 + 3, y * 1.7, z * 1.7 - 2, 6) + 0.12 * (noise3(x * 9, y * 9, z * 9) - 0.5);
      const land = e > 0.545 && Math.abs(y) < 0.8;
      const city = land ? Math.pow(noise3(x * 60, y * 60, z * 60), 6) * 3 * smooth((noise3(x * 7, y * 7, z * 7) - 0.4) / 0.3) : 0;
      o[0] = clouds; o[1] = city; o[2] = 0; o[3] = 1;
    })
  );

/** Soft radial glow sprite. */
export const glowTexture = () =>
  memo("glow", () => {
    const n = 128;
    const data = new Uint8Array(n * n * 4);
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const dx = (x + 0.5) / n - 0.5, dy = (y + 0.5) / n - 0.5;
        const r = Math.sqrt(dx * dx + dy * dy) * 2;
        const a = clamp(Math.exp(-r * r * 9) * 0.9 + Math.exp(-r * 3.5) * 0.25 - 0.012) * (r < 1 ? 1 : 0);
        const o = (y * n + x) * 4;
        data[o] = data[o + 1] = data[o + 2] = 255;
        data[o + 3] = a * 255;
      }
    const t = new THREE.DataTexture(data, n, n, THREE.RGBAFormat);
    t.magFilter = THREE.LinearFilter;
    t.minFilter = THREE.LinearFilter;
    t.needsUpdate = true;
    return t;
  });

export const seeded = mulberry32;
