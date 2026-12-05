/**
 * Deterministic procedural motion. Same frame + seed => same value, so renders are reproducible
 * across machines and concurrent render workers.
 */
function hash(n: number): number {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

/** Smooth 1D value noise in [-1, 1]. */
export function noise1(x: number, seed = 0): number {
  const i = Math.floor(x), f = x - i;
  const u = f * f * (3 - 2 * f);
  const a = hash(i + seed * 57.3), b = hash(i + 1 + seed * 57.3);
  return (a + (b - a) * u) * 2 - 1;
}

/** Fractal drift: layered noise, useful for camera float and light drift. */
export function drift(frame: number, seed: number, speed = 0.01, octaves = 2): number {
  let v = 0, amp = 1, freq = 1, norm = 0;
  for (let o = 0; o < octaves; o++) {
    v += noise1(frame * speed * freq, seed + o * 13.7) * amp;
    norm += amp;
    amp *= 0.5;
    freq *= 2.03;
  }
  return v / norm;
}

/** Seeded pseudo-random in [0,1). */
export const rand = (seed: number) => hash(seed);
