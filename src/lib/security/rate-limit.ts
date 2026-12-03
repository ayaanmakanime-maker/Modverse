/**
 * Sliding-window rate limiter with a pluggable store.
 *  · Redis (REDIS_URL set): one sorted set per key, trimmed and counted atomically in a Lua script, so every
 *    application instance shares the same counters. Required in production (src/lib/config/env.ts).
 *  · Memory: the same algorithm in-process, for local development and tests, and as the fallback while Redis is
 *    unreachable (each instance then limits on its own; the readiness check reports Redis as down).
 */
import { randomBytes } from "node:crypto";
import { readyRedis } from "../infra/redis";

export interface RateLimitResult {
  ok: boolean;
  remaining: number;
  retryAfterSec: number;
  store: "memory" | "redis" | "disabled";
}

export interface RateLimitStore {
  readonly name: "memory" | "redis";
  hit(key: string, limit: number, windowMs: number, now: number): Promise<{ count: number; oldest: number; allowed: boolean }>;
}

interface Bucket { hits: number[] }
const g = globalThis as unknown as { __mvRate?: Map<string, Bucket> };

export class MemoryStore implements RateLimitStore {
  readonly name = "memory" as const;
  constructor(private readonly map: Map<string, Bucket> = (g.__mvRate ??= new Map<string, Bucket>())) {}
  async hit(key: string, limit: number, windowMs: number, now: number) {
    const b = this.map.get(key) ?? { hits: [] };
    b.hits = b.hits.filter((t) => now - t < windowMs);
    const allowed = b.hits.length < limit;
    if (allowed) b.hits.push(now);
    this.map.set(key, b);
    if (this.map.size > 50_000) for (const [k, v] of this.map) if (!v.hits.some((t) => now - t < 3_600_000)) this.map.delete(k);
    return { count: b.hits.length, oldest: b.hits[0] ?? now, allowed };
  }
  clear() { this.map.clear(); }
}

// KEYS[1] bucket · ARGV now, window, limit, member. Returns {allowed, count, oldest}.
const LUA = `
local key = KEYS[1]
local now = tonumber(ARGV[1])
local window = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
redis.call('ZREMRANGEBYSCORE', key, '-inf', now - window)
local count = redis.call('ZCARD', key)
local allowed = 0
if count < limit then
  redis.call('ZADD', key, now, ARGV[4])
  count = count + 1
  allowed = 1
end
redis.call('PEXPIRE', key, window)
local first = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
local oldest = now
if first[2] then oldest = tonumber(first[2]) end
return {allowed, count, oldest}
`;

export class RedisStore implements RateLimitStore {
  readonly name = "redis" as const;
  constructor(private readonly prefix = "mv:rl:") {}
  async hit(key: string, limit: number, windowMs: number, now: number) {
    const r = await readyRedis();
    const member = `${now}-${randomBytes(6).toString("hex")}`;
    const [allowed, count, oldest] = (await r.eval(LUA, 1, this.prefix + key, now, windowMs, limit, member)) as [number, number, number];
    return { allowed: allowed === 1, count, oldest: Number(oldest) };
  }
}

const memory = new MemoryStore();
const redis = new RedisStore();
let lastFallbackWarn = 0;

export function activeStore(): "memory" | "redis" {
  return process.env.REDIS_URL ? "redis" : "memory";
}

export async function rateLimit(key: string, limit: number, windowMs: number): Promise<RateLimitResult> {
  if (process.env.MODVERSE_DISABLE_RATE_LIMIT === "true") return { ok: true, remaining: limit, retryAfterSec: 0, store: "disabled" };
  const now = Date.now();
  let store: RateLimitStore = process.env.REDIS_URL ? redis : memory;
  let res;
  try {
    res = await store.hit(key, limit, windowMs, now);
  } catch (e) {
    if (Date.now() - lastFallbackWarn > 60_000) {
      lastFallbackWarn = Date.now();
      console.warn("[rate-limit] Redis unavailable, limiting in this instance only:", (e as Error).message);
    }
    store = memory;
    res = await memory.hit(key, limit, windowMs, now);
  }
  if (!res.allowed) return { ok: false, remaining: 0, retryAfterSec: Math.max(1, Math.ceil((windowMs - (now - res.oldest)) / 1000)), store: store.name };
  return { ok: true, remaining: Math.max(0, limit - res.count), retryAfterSec: 0, store: store.name };
}

/** Tests only. */
export function resetMemoryRateLimits() { memory.clear(); }

export const LIMITS = {
  login: { limit: 10, windowMs: 15 * 60_000 },
  register: { limit: 6, windowMs: 60 * 60_000 },
  passwordReset: { limit: 5, windowMs: 60 * 60_000 },
  muse: { limit: 60, windowMs: 60_000 },
  upload: { limit: 150, windowMs: 60 * 60_000 },
  write: { limit: 240, windowMs: 60_000 },
  techpack: { limit: 30, windowMs: 60_000 },
  integrationTest: { limit: 20, windowMs: 60 * 60_000 },
  guest: { limit: 20, windowMs: 60 * 60_000 },
  webhook: { limit: 600, windowMs: 60_000 },
  payment: { limit: 30, windowMs: 10 * 60_000 },
} as const;
