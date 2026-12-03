/**
 * V4 security hardening: client IP only from a trusted proxy configuration, the shared (Redis) rate limiter with its
 * in-process fallback, size-limited request bodies, and the production start-up checks.
 * The Redis cases run against a real local redis-server when one is installed (skipped otherwise, and reported).
 */
import { spawn, spawnSync, type ChildProcess } from "node:child_process";
import { createServer } from "node:net";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";
import { clientIp, hashIp, trustedProxyHops } from "@/lib/security/request";
import { MemoryStore, rateLimit, resetMemoryRateLimits } from "@/lib/security/rate-limit";
import { closeRedis, redisPing } from "@/lib/infra/redis";
import { BodyTooLargeError, readFormLimited, readJsonLimited, readLimited } from "@/lib/api/body";
import { assertEnvironment, deploymentIssues, environmentReport, modverseEnv } from "@/lib/config/env";

const KEYS = ["TRUST_PROXY", "TRUSTED_PROXY_HOPS", "TRUSTED_CLIENT_IP_HEADER", "REDIS_URL", "MODVERSE_DISABLE_RATE_LIMIT", "MODVERSE_IP_SALT"] as const;
const saved = Object.fromEntries(KEYS.map((k) => [k, process.env[k]]));
afterEach(() => {
  for (const k of KEYS) if (saved[k] === undefined) delete process.env[k]; else process.env[k] = saved[k];
});

const h = (o: Record<string, string>) => new Headers(o);

describe("client IP from forwarded headers", () => {
  it("ignores forwarded headers without a trusted proxy configuration", () => {
    for (const k of ["TRUST_PROXY", "TRUSTED_PROXY_HOPS", "TRUSTED_CLIENT_IP_HEADER"]) delete process.env[k];
    expect(trustedProxyHops()).toBe(0);
    expect(clientIp(h({ "x-forwarded-for": "6.6.6.6", "x-real-ip": "7.7.7.7" }))).toBe("direct");
    expect(clientIp(h({}))).toBe("direct");
  });

  it("takes the address the trusted proxy appended, not what the client sent", () => {
    process.env.TRUSTED_PROXY_HOPS = "1";
    // the client sent "6.6.6.6"; the proxy appended the address it saw
    expect(clientIp(h({ "x-forwarded-for": "6.6.6.6, 203.0.113.9" }))).toBe("203.0.113.9");
    expect(clientIp(h({ "x-forwarded-for": "203.0.113.9" }))).toBe("203.0.113.9");
    process.env.TRUSTED_PROXY_HOPS = "2"; // CDN → load balancer → app
    expect(clientIp(h({ "x-forwarded-for": "6.6.6.6, 198.51.100.4, 10.0.0.2" }))).toBe("198.51.100.4");
    expect(clientIp(h({}))).toBe("unknown");
  });

  it("rejects values that are not IP addresses and normalises ports and mapped IPv4", () => {
    process.env.TRUSTED_PROXY_HOPS = "1";
    expect(clientIp(h({ "x-forwarded-for": "not-an-ip" }))).toBe("unknown");
    expect(clientIp(h({ "x-forwarded-for": "198.51.100.4:51234" }))).toBe("198.51.100.4");
    expect(clientIp(h({ "x-forwarded-for": "::ffff:198.51.100.4" }))).toBe("198.51.100.4");
    expect(clientIp(h({ "x-forwarded-for": "[2001:db8::1]:443" }))).toBe("2001:db8::1");
  });

  it("reads only the configured header when the edge proxy sets one", () => {
    process.env.TRUSTED_CLIENT_IP_HEADER = "CF-Connecting-IP";
    expect(clientIp(h({ "cf-connecting-ip": "192.0.2.7", "x-forwarded-for": "6.6.6.6" }))).toBe("192.0.2.7");
    expect(clientIp(h({ "x-forwarded-for": "6.6.6.6" }))).toBe("unknown");
  });

  it("keeps the legacy TRUST_PROXY=true as one hop", () => {
    delete process.env.TRUSTED_PROXY_HOPS;
    process.env.TRUST_PROXY = "true";
    expect(trustedProxyHops()).toBe(1);
    expect(clientIp(h({ "x-forwarded-for": "6.6.6.6, 203.0.113.9" }))).toBe("203.0.113.9");
  });

  it("hashes IPs with the configured salt", () => {
    process.env.MODVERSE_IP_SALT = "a-long-random-salt-1";
    const a = hashIp("203.0.113.9");
    process.env.MODVERSE_IP_SALT = "a-long-random-salt-2";
    expect(hashIp("203.0.113.9")).not.toBe(a);
    expect(a).toMatch(/^[0-9a-f]{32}$/);
  });
});

describe("rate limiter (memory store)", () => {
  it("allows `limit` hits per sliding window, then refuses with Retry-After", async () => {
    delete process.env.REDIS_URL;
    delete process.env.MODVERSE_DISABLE_RATE_LIMIT;
    resetMemoryRateLimits();
    const results = [];
    for (let i = 0; i < 4; i++) results.push(await rateLimit("t:mem", 3, 60_000));
    expect(results.map((r) => r.ok)).toEqual([true, true, true, false]);
    expect(results[3].retryAfterSec).toBeGreaterThan(0);
    expect(results[3].retryAfterSec).toBeLessThanOrEqual(60);
    expect(results[0].store).toBe("memory");
  });

  it("frees capacity as hits leave the window", async () => {
    const s = new MemoryStore(new Map());
    expect((await s.hit("k", 2, 1000, 0)).allowed).toBe(true);
    expect((await s.hit("k", 2, 1000, 500)).allowed).toBe(true);
    expect((await s.hit("k", 2, 1000, 900)).allowed).toBe(false);
    expect((await s.hit("k", 2, 1000, 1001)).allowed).toBe(true); // the hit at 0 has expired
  });

  it("can be switched off only by the explicit flag", async () => {
    process.env.MODVERSE_DISABLE_RATE_LIMIT = "true";
    const r = await rateLimit("t:off", 0, 1000);
    expect(r).toMatchObject({ ok: true, store: "disabled" });
  });

  it("falls back to this instance when Redis cannot be reached", async () => {
    delete process.env.MODVERSE_DISABLE_RATE_LIMIT;
    process.env.REDIS_URL = "redis://127.0.0.1:1"; // nothing listens on port 1
    resetMemoryRateLimits();
    const r1 = await rateLimit("t:fallback", 1, 60_000);
    const r2 = await rateLimit("t:fallback", 1, 60_000);
    expect(r1).toMatchObject({ ok: true, store: "memory" });
    expect(r2).toMatchObject({ ok: false, store: "memory" });
    expect((await redisPing()).ok).toBe(false);
    await closeRedis();
  });
});

const hasRedis = spawnSync("redis-server", ["--version"]).status === 0;
async function freePort(): Promise<number> {
  return new Promise((res) => { const s = createServer(); s.listen(0, "127.0.0.1", () => { const p = (s.address() as { port: number }).port; s.close(() => res(p)); }); });
}

describe.skipIf(!hasRedis)("rate limiter (Redis store, real redis-server)", () => {
  let server: ChildProcess;
  let url = "";
  beforeAll(async () => {
    const port = await freePort();
    server = spawn("redis-server", ["--port", String(port), "--save", "", "--appendonly", "no"], { stdio: "ignore" });
    url = `redis://127.0.0.1:${port}`;
    process.env.REDIS_URL = url;
    for (let i = 0; i < 50; i++) { if ((await redisPing()).ok) break; await new Promise((r) => setTimeout(r, 100)); }
  });
  afterAll(async () => {
    await closeRedis();
    server?.kill();
  });

  it("shares one counter across instances (two separate connections)", async () => {
    process.env.REDIS_URL = url;
    delete process.env.MODVERSE_DISABLE_RATE_LIMIT;
    resetMemoryRateLimits();
    const key = `t:shared:${Date.now()}`;
    const a = await rateLimit(key, 3, 60_000);
    expect(a.store).toBe("redis");
    // a second "instance": its own memory is empty and its own Redis connection
    await closeRedis();
    resetMemoryRateLimits();
    const b = await rateLimit(key, 3, 60_000);
    const c = await rateLimit(key, 3, 60_000);
    const d = await rateLimit(key, 3, 60_000);
    expect([a.ok, b.ok, c.ok, d.ok]).toEqual([true, true, true, false]);
    expect(d.store).toBe("redis");
    expect(d.retryAfterSec).toBeGreaterThan(0);
  });

  it("is atomic under concurrent hits", async () => {
    process.env.REDIS_URL = url;
    const key = `t:race:${Date.now()}`;
    const rs = await Promise.all(Array.from({ length: 40 }, () => rateLimit(key, 10, 60_000)));
    expect(rs.filter((r) => r.ok)).toHaveLength(10);
  });

  it("expires hits after the window", async () => {
    process.env.REDIS_URL = url;
    const key = `t:expire:${Date.now()}`;
    expect((await rateLimit(key, 1, 300)).ok).toBe(true);
    expect((await rateLimit(key, 1, 300)).ok).toBe(false);
    await new Promise((r) => setTimeout(r, 350));
    expect((await rateLimit(key, 1, 300)).ok).toBe(true);
  });
});

describe("size-limited request bodies", () => {
  const chunked = (parts: string[]) =>
    new Request("http://x/api", {
      method: "POST",
      body: new ReadableStream({ start(c) { for (const p of parts) c.enqueue(new TextEncoder().encode(p)); c.close(); } }),
      // @ts-expect-error Node's fetch needs duplex for a streamed body
      duplex: "half",
    });

  it("refuses a chunked body without Content-Length once it passes the limit", async () => {
    const r = chunked(["{\"a\":\"", "x".repeat(600), "x".repeat(600), "\"}"]);
    expect(r.headers.get("content-length")).toBeNull();
    await expect(readLimited(r, 1000)).rejects.toBeInstanceOf(BodyTooLargeError);
  });

  it("refuses a declared Content-Length over the limit without reading", async () => {
    const r = new Request("http://x/api", { method: "POST", body: "{}", headers: { "content-length": "5000000" } });
    await expect(readLimited(r, 1000)).rejects.toBeInstanceOf(BodyTooLargeError);
  });

  it("does not trust a Content-Length smaller than the body", async () => {
    const r = chunked(["x".repeat(3000)]);
    const lying = new Request(r, { headers: { "content-length": "10" } });
    await expect(readLimited(lying, 1000)).rejects.toBeInstanceOf(BodyTooLargeError);
  });

  it("reads JSON and multipart bodies within the limit", async () => {
    expect(await readJsonLimited(chunked(["{\"ok\":", "true}"]), 1000)).toEqual({ ok: true });
    const fd = new FormData();
    fd.set("file", new Blob([new Uint8Array(100)], { type: "image/png" }), "a.png");
    const form = await readFormLimited(new Request("http://x/api", { method: "POST", body: fd }), 10_000);
    expect((form.get("file") as File).size).toBe(100);
    await expect(readFormLimited(new Request("http://x/api", { method: "POST", body: fd }), 50)).rejects.toBeInstanceOf(BodyTooLargeError);
  });
});

describe("production start-up checks", () => {
  const good = {
    NODE_ENV: "production",
    MODVERSE_ENV: "production",
    DATABASE_URL: "postgres://modverse:x@db:5432/modverse",
    MODVERSE_SECRET_KEY: Buffer.alloc(32, 7).toString("base64"),
    MODVERSE_IP_SALT: "0123456789abcdef-salt",
    REDIS_URL: "redis://redis:6379",
    TRUSTED_PROXY_HOPS: "1",
    MODVERSE_DEMO_ACCOUNTS: "false",
    MODVERSE_PUBLIC_URL: "https://modverse.example",
    ADMIN_EMAIL: "ops@modverse.example",
    MODVERSE_GUEST_MODE: "false",
  };

  it("derives the mode", () => {
    expect(modverseEnv({ NODE_ENV: "development" })).toBe("development");
    expect(modverseEnv({ NODE_ENV: "production" })).toBe("local-production");
    expect(modverseEnv({ NODE_ENV: "production", MODVERSE_ENV: "test" })).toBe("test");
    expect(modverseEnv({ MODVERSE_ENV: "Production" })).toBe("production");
  });

  it("starts with a complete production configuration", () => {
    const r = assertEnvironment(good, () => undefined);
    expect(r.errors).toEqual([]);
  });

  it("refuses to start in production without external PostgreSQL, Redis, keys or a proxy configuration", () => {
    const bad = { NODE_ENV: "production", MODVERSE_ENV: "production" };
    const keys = environmentReport(bad).errors.map((e) => e.key);
    for (const k of ["DATABASE_URL", "MODVERSE_SECRET_KEY", "MODVERSE_IP_SALT", "REDIS_URL", "TRUSTED_PROXY_HOPS", "MODVERSE_DEMO_ACCOUNTS", "MODVERSE_PUBLIC_URL"]) expect(keys).toContain(k);
    expect(() => assertEnvironment(bad, () => undefined)).toThrow(/refusing to start in production/);
  });

  it("refuses unsafe switches and malformed values", () => {
    const keys = (o: Record<string, string>) => deploymentIssues({ ...good, ...o }).filter((i) => i.level === "error").map((i) => i.key);
    expect(keys({ MODVERSE_DISABLE_RATE_LIMIT: "true" })).toContain("MODVERSE_DISABLE_RATE_LIMIT");
    expect(keys({ MODVERSE_INSECURE_COOKIES: "true" })).toContain("MODVERSE_INSECURE_COOKIES");
    expect(keys({ MODVERSE_DB: "memory" })).toContain("MODVERSE_DB");
    expect(keys({ DATABASE_URL: "mysql://x" })).toContain("DATABASE_URL");
    expect(keys({ MODVERSE_SECRET_KEY: "c2hvcnQ=" })).toContain("MODVERSE_SECRET_KEY");
    expect(keys({ MODVERSE_IP_SALT: "modverse-local-ip-salt" })).toContain("MODVERSE_IP_SALT");
    expect(keys({ MODVERSE_PUBLIC_URL: "http://modverse.example" })).toContain("MODVERSE_PUBLIC_URL");
    expect(keys({ MODVERSE_ALLOWED_ORIGINS: "http://evil.example" })).toContain("MODVERSE_ALLOWED_ORIGINS");
    expect(keys({ ADMIN_PASSWORD: "short" })).toContain("ADMIN_PASSWORD");
    expect(keys({ TRUSTED_PROXY_HOPS: "0" })).toContain("TRUSTED_PROXY_HOPS");
    expect(keys({ TRUSTED_PROXY_HOPS: "0", TRUSTED_CLIENT_IP_HEADER: "cf-connecting-ip" })).not.toContain("TRUSTED_PROXY_HOPS");
  });

  it("only warns for a local production build and checks nothing in development or tests", () => {
    const local = environmentReport({ NODE_ENV: "production" });
    expect(local.errors).toEqual([]);
    expect(local.warnings.length).toBeGreaterThan(0);
    expect(environmentReport({ NODE_ENV: "development" }).warnings).toEqual([]);
    expect(environmentReport({ NODE_ENV: "production", MODVERSE_ENV: "test" }).warnings).toEqual([]);
  });

  it("staging is as strict as production", () => {
    expect(environmentReport({ NODE_ENV: "production", MODVERSE_ENV: "staging" }).errors.length).toBeGreaterThan(0);
  });
});
