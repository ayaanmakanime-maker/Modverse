/**
 * Deployment mode and start-up configuration checks.
 *
 * MODVERSE_ENV = development | test | staging | production. When it is unset, a `next dev` server is "development"
 * and a production build (`next start`) is "local-production": the same checks run but only warn, so a local
 * production build keeps working with no configuration. "staging" and "production" are strict: the server refuses
 * to start while any error-level check fails (src/instrumentation.ts). Deployments set MODVERSE_ENV explicitly
 * (the Dockerfile sets production).
 */
export type ModverseEnv = "development" | "test" | "staging" | "production" | "local-production";

type Env = Record<string, string | undefined>;

export function modverseEnv(env: Env = process.env): ModverseEnv {
  const v = env.MODVERSE_ENV?.trim().toLowerCase();
  if (v === "development" || v === "test" || v === "staging" || v === "production") return v;
  return env.NODE_ENV === "production" ? "local-production" : "development";
}

export const isStrict = (env: Env = process.env) => {
  const m = modverseEnv(env);
  return m === "production" || m === "staging";
};

export interface EnvIssue { key: string; level: "error" | "warning"; message: string }

const DEV_IP_SALT = "modverse-local-ip-salt";

function base64Key32(v: string): boolean {
  try {
    return Buffer.from(v, "base64").length === 32;
  } catch {
    return false;
  }
}

/** Every configuration problem for a public deployment. `level` is what it means in strict mode. */
export function deploymentIssues(env: Env = process.env): EnvIssue[] {
  const out: EnvIssue[] = [];
  const err = (key: string, message: string) => out.push({ key, level: "error", message });
  const warn = (key: string, message: string) => out.push({ key, level: "warning", message });

  const db = env.DATABASE_URL ?? "";
  if (!db) err("DATABASE_URL", "an external PostgreSQL database is required (the embedded PGlite database is for development and tests only)");
  else if (!/^postgres(ql)?:\/\//.test(db)) err("DATABASE_URL", "must be a postgres:// or postgresql:// connection string");
  if (env.MODVERSE_DB === "memory") err("MODVERSE_DB", "the in-memory database cannot be used outside tests");

  const key = env.MODVERSE_SECRET_KEY ?? "";
  if (!key) err("MODVERSE_SECRET_KEY", "set a 32-byte base64 key (openssl rand -base64 32); an auto-generated key on local disk is lost with the container and differs between instances");
  else if (!base64Key32(key)) err("MODVERSE_SECRET_KEY", "must be exactly 32 bytes, base64-encoded");

  const salt = env.MODVERSE_IP_SALT ?? "";
  if (!salt || salt === DEV_IP_SALT) err("MODVERSE_IP_SALT", "set a random value of at least 16 characters (IP hashes are otherwise reversible by anyone who knows the default)");
  else if (salt.length < 16) err("MODVERSE_IP_SALT", "use at least 16 characters");

  const redis = env.REDIS_URL ?? "";
  if (!redis) err("REDIS_URL", "Redis is required for rate limits shared by every instance");
  else if (!/^rediss?:\/\//.test(redis)) err("REDIS_URL", "must be a redis:// or rediss:// URL");

  const hops = env.TRUSTED_PROXY_HOPS;
  const proxyConfigured = !!env.TRUSTED_CLIENT_IP_HEADER || (hops !== undefined && Number(hops) >= 1) || env.TRUST_PROXY === "true";
  if (!proxyConfigured) err("TRUSTED_PROXY_HOPS", "run behind a TLS-terminating reverse proxy and set TRUSTED_PROXY_HOPS (or TRUSTED_CLIENT_IP_HEADER); without it all clients share one rate-limit bucket");
  if (hops !== undefined && hops !== "" && !(Number.isInteger(Number(hops)) && Number(hops) >= 0 && Number(hops) <= 10)) err("TRUSTED_PROXY_HOPS", "must be a whole number from 0 to 10");

  if (env.MODVERSE_DEMO_ACCOUNTS !== "false") err("MODVERSE_DEMO_ACCOUNTS", "set to false (demo staff and customer accounts must not exist on a public deployment)");
  if (env.MODVERSE_DISABLE_RATE_LIMIT === "true") err("MODVERSE_DISABLE_RATE_LIMIT", "rate limiting cannot be disabled outside tests");
  if (env.MODVERSE_INSECURE_COOKIES === "true") err("MODVERSE_INSECURE_COOKIES", "session cookies must keep the Secure flag");

  const pub = env.MODVERSE_PUBLIC_URL ?? "";
  if (!pub) err("MODVERSE_PUBLIC_URL", "set the public https:// address (used in e-mails and payment callbacks)");
  else if (!pub.startsWith("https://")) err("MODVERSE_PUBLIC_URL", "must use https://");
  for (const o of (env.MODVERSE_ALLOWED_ORIGINS ?? "").split(",").map((s) => s.trim()).filter(Boolean))
    if (!o.startsWith("https://")) err("MODVERSE_ALLOWED_ORIGINS", `${o} is not an https:// origin`);

  if (env.ADMIN_PASSWORD !== undefined && env.ADMIN_PASSWORD.length < 14) err("ADMIN_PASSWORD", "use at least 14 characters (it is only read when the admin account does not exist yet)");
  if (!env.ADMIN_EMAIL) warn("ADMIN_EMAIL", "the first admin is created as admin@modverse.local with a random password written to the data directory; set ADMIN_EMAIL and ADMIN_PASSWORD for the first start, then remove ADMIN_PASSWORD");
  if (env.MODVERSE_GUEST_MODE !== "false") warn("MODVERSE_GUEST_MODE", "one-click guest accounts are on; set MODVERSE_GUEST_MODE=false unless guest checkout is intended");
  if (env.MODVERSE_LIVE_PAYMENTS !== "approved") warn("MODVERSE_LIVE_PAYMENTS", "live payment capture is not approved: Razorpay test keys only (see docs/PAYMENT_INTEGRATION.md)");
  return out;
}

export interface EnvReport { mode: ModverseEnv; strict: boolean; errors: EnvIssue[]; warnings: EnvIssue[] }

export function environmentReport(env: Env = process.env): EnvReport {
  const mode = modverseEnv(env);
  const strict = mode === "production" || mode === "staging";
  if (mode === "development" || mode === "test") return { mode, strict, errors: [], warnings: [] };
  const issues = deploymentIssues(env);
  if (strict) return { mode, strict, errors: issues.filter((i) => i.level === "error"), warnings: issues.filter((i) => i.level === "warning") };
  return { mode, strict, errors: [], warnings: issues }; // local production build: everything is a warning
}

/** Called once at server start. Throws in strict mode when the configuration is unsafe. */
export function assertEnvironment(env: Env = process.env, log: (msg: string) => void = (m) => console.warn(m)): EnvReport {
  const r = environmentReport(env);
  if (r.mode === "local-production" && r.warnings.length)
    log(`[modverse] production build running without MODVERSE_ENV: ${r.warnings.length} setting(s) would block a production start (${r.warnings.filter((w) => w.level === "error").map((w) => w.key).join(", ") || "none"}). Fine for local use; see docs/PRODUCTION_DEPLOYMENT.md.`);
  else for (const w of r.warnings) log(`[modverse] ${w.key}: ${w.message}`);
  if (r.errors.length) {
    const lines = r.errors.map((e) => `  · ${e.key}: ${e.message}`).join("\n");
    throw new Error(`[modverse] refusing to start in ${r.mode} mode — fix the configuration:\n${lines}\nSee docs/PRODUCTION_DEPLOYMENT.md.`);
  }
  return r;
}
