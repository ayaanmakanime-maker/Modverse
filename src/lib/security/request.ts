import { createHash } from "node:crypto";
import { isIP } from "node:net";

/**
 * Client IP for rate limiting and (hashed) audit records.
 *
 * Forwarded headers are client-controlled unless a proxy we trust rewrites them, so they are read only when a trusted
 * proxy configuration is present:
 *  · `TRUSTED_CLIENT_IP_HEADER` (e.g. `cf-connecting-ip`, `x-real-ip`): a header the edge proxy always overwrites.
 *  · `TRUSTED_PROXY_HOPS` = N ≥ 1: N reverse proxies append to `X-Forwarded-For`; the client is the Nth address from
 *    the right (anything to its left was supplied by the client and is ignored).
 *  · `TRUST_PROXY=true` (legacy) is read as `TRUSTED_PROXY_HOPS=1`.
 * With none of these, forwarded headers are ignored and every request shares the `direct` bucket. Next.js gives
 * route handlers no socket address, and its own `X-Forwarded-For` keeps any value a client sent, so it cannot be
 * used. Production refuses to start without a proxy configuration (src/lib/config/env.ts).
 */
export function trustedProxyHops(): number {
  const raw = process.env.TRUSTED_PROXY_HOPS;
  if (raw !== undefined && raw !== "") {
    const n = Number(raw);
    return Number.isInteger(n) && n >= 0 && n <= 10 ? n : 0;
  }
  return process.env.TRUST_PROXY === "true" ? 1 : 0;
}

function normalise(value: string | null | undefined): string | null {
  if (!value) return null;
  let v = value.trim();
  if (v.startsWith("[")) v = v.slice(1, v.indexOf("]") > 0 ? v.indexOf("]") : undefined); // [v6]:port
  else if (/^\d{1,3}(\.\d{1,3}){3}:\d+$/.test(v)) v = v.slice(0, v.lastIndexOf(":")); // v4:port
  if (v.toLowerCase().startsWith("::ffff:") && isIP(v.slice(7)) === 4) v = v.slice(7);
  return isIP(v) ? v.toLowerCase() : null;
}

export function clientIp(headers: Headers): string {
  const header = process.env.TRUSTED_CLIENT_IP_HEADER?.trim().toLowerCase();
  if (header) return normalise(headers.get(header)) ?? "unknown";
  const hops = trustedProxyHops();
  if (hops > 0) {
    const chain = (headers.get("x-forwarded-for") ?? "").split(",").map((s) => s.trim()).filter(Boolean);
    if (!chain.length) return "unknown";
    // fewer entries than hops: the request entered behind the outer proxy; the leftmost is the nearest we know
    return normalise(chain[Math.max(0, chain.length - hops)]) ?? "unknown";
  }
  return "direct";
}

const DEV_SALT = "modverse-local-ip-salt";

/** IPs are stored only as salted hashes (privacy / data minimisation). */
export function hashIp(ip: string): string {
  const salt = process.env.MODVERSE_IP_SALT || DEV_SALT;
  return createHash("sha256").update(`${salt}:${ip}`).digest("hex").slice(0, 32);
}

export const isDevIpSalt = () => !process.env.MODVERSE_IP_SALT || process.env.MODVERSE_IP_SALT === DEV_SALT;

export function sha256(value: string): string {
  return createHash("sha256").update(value).digest("hex");
}
