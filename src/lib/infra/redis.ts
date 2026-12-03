/**
 * Shared Redis connection (REDIS_URL). Optional in development and tests, required in production
 * (src/lib/config/env.ts) for the distributed rate limiter. Commands fail fast instead of queueing while Redis is
 * unreachable, so callers can fall back (the rate limiter) or report it (the readiness check).
 */
import Redis from "ioredis";

const g = globalThis as unknown as { __mvRedis?: { url: string; client: Redis } };

export function redisConfigured(): boolean {
  return !!process.env.REDIS_URL;
}

export function getRedis(): Redis | null {
  const url = process.env.REDIS_URL;
  if (!url) return null;
  if (g.__mvRedis?.url === url) return g.__mvRedis.client;
  g.__mvRedis?.client.disconnect();
  const client = new Redis(url, {
    lazyConnect: false,
    enableOfflineQueue: false,
    maxRetriesPerRequest: 1,
    connectTimeout: 2_000,
    commandTimeout: 1_500,
    retryStrategy: (times) => Math.min(times * 200, 5_000),
  });
  client.on("error", (e) => {
    const now = Date.now();
    const s = g as unknown as { __mvRedisWarned?: number };
    if (!s.__mvRedisWarned || now - s.__mvRedisWarned > 60_000) {
      s.__mvRedisWarned = now;
      console.warn("[redis] connection problem:", e.message);
    }
  });
  g.__mvRedis = { url, client };
  return client;
}

/**
 * The shared client once it is ready. A connection still being opened (first use, or after a restart) is waited for
 * up to `timeoutMs`; a connection already known to be down (reconnecting / closed) fails at once, so callers do not
 * add latency to every request while Redis is unavailable.
 */
export async function readyRedis(timeoutMs = 2_000): Promise<Redis> {
  const r = getRedis();
  if (!r) throw new Error("redis_not_configured");
  const status = () => r.status as string; // changes while awaiting
  if (status() === "ready") return r;
  if (status() === "wait") await r.connect().catch(() => undefined);
  if (status() === "ready") return r;
  if (status() !== "connecting" && status() !== "connect") throw new Error(`redis_${status()}`);
  await new Promise<void>((resolve, reject) => {
    const done = (err?: Error) => { clearTimeout(t); r.off("ready", onReady); r.off("end", onEnd); if (err) reject(err); else resolve(); };
    const onReady = () => done();
    const onEnd = () => done(new Error("redis_end"));
    const t = setTimeout(() => done(new Error("redis_connect_timeout")), timeoutMs);
    r.once("ready", onReady);
    r.once("end", onEnd);
  });
  return r;
}

export async function redisPing(): Promise<{ ok: boolean; ms?: number; error?: string }> {
  const r = getRedis();
  if (!r) return { ok: false, error: "not_configured" };
  const t = Date.now();
  try {
    await (await readyRedis()).ping();
    return { ok: true, ms: Date.now() - t };
  } catch (e) {
    return { ok: false, error: (e as Error).message.slice(0, 120) };
  }
}

/** Tests: close the shared connection. */
export async function closeRedis(): Promise<void> {
  const c = g.__mvRedis?.client;
  g.__mvRedis = undefined;
  if (c) await c.quit().catch(() => c.disconnect());
}
