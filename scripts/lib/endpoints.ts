/**
 * Inventory of every API handler (src/app/api/** /route.ts): method, path, authentication level and rate limit, read
 * from the source. Used by the endpoint policy test (tests/unit/endpoint-policy.test.ts) and to keep the endpoint
 * table in docs/SECURITY_AUDIT.md current (`npm run security:endpoints`).
 */
import { readFileSync, readdirSync, statSync } from "node:fs";
import path from "node:path";

export type Auth = "public" | "user" | "staff" | "admin" | "raw";
export interface Endpoint { path: string; method: string; auth: Auth; rate: string | null; file: string }

function walk(dir: string, out: string[] = []): string[] {
  for (const e of readdirSync(dir)) {
    const p = path.join(dir, e);
    if (statSync(p).isDirectory()) walk(p, out);
    else if (e === "route.ts") out.push(p);
  }
  return out;
}

export function inventory(root = process.cwd()): Endpoint[] {
  const base = path.join(root, "src/app");
  const out: Endpoint[] = [];
  for (const file of walk(path.join(base, "api")).sort()) {
    const src = readFileSync(file, "utf8");
    const p = "/" + path.relative(base, path.dirname(file)).split(path.sep).join("/");
    const re = /export\s+(?:const\s+(GET|POST|PUT|PATCH|DELETE)\s*=\s*([^\n]*)|(?:async\s+)?function\s+(GET|POST|PUT|PATCH|DELETE)\b)/g;
    for (let m; (m = re.exec(src)); ) {
      const method = m[1] ?? m[3];
      if (m[3]) { out.push({ path: p, method, auth: "raw", rate: null, file }); continue; }
      const rest = src.slice(m.index, src.indexOf("async", m.index) > 0 ? src.indexOf("async", m.index) : m.index + 400);
      if (!/^\s*route\s*(<[^>]*>)?\s*\(/.test(m[2])) { out.push({ path: p, method, auth: "raw", rate: null, file }); continue; }
      const auth = (/auth:\s*"(user|staff|admin)"/.exec(rest)?.[1] ?? "public") as Auth;
      const rateName = /rate:\s*\{\s*name:\s*"([^"]+)"/.exec(rest)?.[1] ?? null;
      const by = /by:\s*"(user|ip)"/.exec(rest)?.[1];
      out.push({ path: p, method, auth, rate: rateName ? `${rateName}${by === "user" ? " (per user)" : " (per IP)"}` : null, file });
    }
  }
  return out;
}

/** What each area of the API is scoped to (documentation; enforced by the services and the access-control tests). */
export function scope(e: Endpoint): string {
  const p = e.path;
  if (p.startsWith("/api/admin/")) return e.auth === "admin" ? "admin only" : "staff and admin";
  if (p.startsWith("/api/partner/")) return p === "/api/partner/apply" ? "the signed-in user (application)" : "members of the caller's approved partner organisation";
  if (p.startsWith("/api/webhooks/")) return p.endsWith("razorpay") ? "Razorpay (HMAC-SHA256 signature)" : "Shiprocket (shared token)";
  if (p.startsWith("/api/auth/oauth")) return "Google OAuth (state cookie)";
  if (p === "/api/health") return "anyone (no data)";
  if (e.auth === "user") return "the signed-in user's own records";
  return "anyone";
}

export function markdownTable(eps = inventory()): string {
  const rows = eps.map((e) => `| \`${e.method} ${e.path}\` | ${e.auth} | ${e.rate ?? "—"} | ${scope(e)} |`);
  return ["| Endpoint | Authentication | Rate limit | Access scope |", "|---|---|---|---|", ...rows].join("\n");
}
