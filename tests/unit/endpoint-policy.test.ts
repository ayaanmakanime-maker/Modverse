/**
 * Endpoint policy, checked against the route sources: every API handler has a reviewed authentication level, public
 * write endpoints are rate limited, admin areas need staff or admin, configuration and money need admin, and the
 * endpoint table in docs/SECURITY_AUDIT.md matches the code. Adding a public or unwrapped endpoint fails here until
 * it is reviewed and listed below with a reason.
 */
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { inventory, markdownTable, type Endpoint } from "../../scripts/lib/endpoints";

const eps = inventory();
const key = (e: Endpoint) => `${e.method} ${e.path}`;

/** Reviewed public endpoints and why they are public. */
const PUBLIC: Record<string, string> = {
  "GET /api/ai/capabilities": "which AI features are configured (no keys or prompts)",
  "GET /api/ai/generate-image": "image provider status (no keys)",
  "GET /api/auth/guest": "whether guest mode is on",
  "POST /api/auth/guest": "creates a guest account (rate limited; off with MODVERSE_GUEST_MODE=false)",
  "POST /api/auth/login": "sign-in (rate limited per IP and per e-mail)",
  "POST /api/auth/logout": "ends the caller's own session",
  "GET /api/auth/me": "the caller's own session, or null",
  "POST /api/auth/password-reset": "reset request/confirm (rate limited; no account enumeration)",
  "POST /api/auth/register": "sign-up (rate limited)",
  "POST /api/auth/verify-email": "e-mail verification token (rate limited)",
  "GET /api/catalogue": "public product catalogue",
  "GET /api/export/usdc": "whether the USDC converter is installed",
  "GET /api/integrations/status": "which integrations are active (no credentials)",
  "GET /api/library": "public graphics library",
  "GET /api/library/sources": "library licences and attributions",
  "POST /api/muse": "local design assistant (no paid provider; rate limited)",
  "POST /api/muse/compile": "turns a brief into a design locally (rate limited)",
  "GET /api/muse/puter": "Puter image settings (user-pays, no keys)",
  "POST /api/muse/puter": "records a user-pays Puter generation request (rate limited)",
  "GET /api/pricing/rules": "published price rules",
  "POST /api/validate": "manufacturability check of a design sent by the caller (rate limited)",
};

/** Reviewed handlers outside the route() wrapper and how each one authenticates. */
const RAW: Record<string, string> = {
  "GET /api/health": "liveness probe, no data",
  "GET /api/ready": "readiness probe: dependency status only, no data",
  "GET /api/auth/oauth/google": "starts Google sign-in with a state cookie; inactive until configured",
  "GET /api/auth/oauth/google/callback": "checks the state cookie, exchanges the code server-side",
  "POST /api/webhooks/razorpay": "HMAC-SHA256 signature over the raw body, size limited",
  "POST /api/webhooks/shiprocket": "shared token, size limited",
};

/** Admin-area paths only admins may read (configuration, money, audit, AI providers). */
const ADMIN_READS = ["/api/admin/audit", "/api/admin/discounts", "/api/admin/integrations", "/api/admin/muse", "/api/admin/pricing", "/api/admin/settings"];
/** Admin-area writes staff may make (day-to-day operations), everything else needs admin. */
const STAFF_WRITES = new Set([
  "POST /api/admin/designs/[id]/review",
  "PATCH /api/admin/disputes/[id]",
  "POST /api/admin/order-items/[id]/review",
  "PATCH /api/admin/orders/[id]",
  "POST /api/admin/orders/[id]/fulfilment",
  "POST /api/admin/production/[id]",
  "PATCH /api/admin/shipments/[id]",
  "POST /api/admin/shipments/[id]/sync",
]);
const OWNER_SCOPED = ["/api/account", "/api/cart", "/api/checkout", "/api/orders", "/api/designs", "/api/garment-designs", "/api/uploads", "/api/fonts", "/api/fit-validation", "/api/disputes", "/api/partner", "/api/muse/generations", "/api/muse/models", "/api/library/compositions", "/api/library/favorites", "/api/library/recent", "/api/auth/sessions"];

describe("endpoint policy", () => {
  it("finds the API handlers", () => {
    expect(eps.length).toBeGreaterThan(150);
    expect(new Set(eps.map(key)).size).toBe(eps.length);
  });

  it("every public handler is reviewed", () => {
    const unreviewed = eps.filter((e) => e.auth === "public" && !PUBLIC[key(e)]).map(key);
    expect(unreviewed).toEqual([]);
    const stale = Object.keys(PUBLIC).filter((k) => !eps.some((e) => key(e) === k && e.auth === "public"));
    expect(stale).toEqual([]);
  });

  it("every handler outside the route() wrapper is reviewed", () => {
    expect(eps.filter((e) => e.auth === "raw" && !RAW[key(e)]).map(key)).toEqual([]);
  });

  it("public writes are rate limited", () => {
    const missing = eps.filter((e) => e.auth === "public" && e.method !== "GET" && e.path !== "/api/auth/logout" && !e.rate).map(key);
    expect(missing).toEqual([]);
    for (const k of ["POST /api/auth/login", "POST /api/auth/register", "POST /api/auth/password-reset", "POST /api/auth/guest"]) expect(eps.find((e) => key(e) === k)?.rate, k).toBeTruthy();
  });

  it("the admin area needs staff or admin; configuration, money and audit need admin", () => {
    const admin = eps.filter((e) => e.path.startsWith("/api/admin/"));
    expect(admin.filter((e) => e.auth !== "staff" && e.auth !== "admin").map(key)).toEqual([]);
    expect(admin.filter((e) => ADMIN_READS.some((p) => e.path === p || e.path.startsWith(p + "/")) && e.auth !== "admin").map(key)).toEqual([]);
    expect(admin.filter((e) => e.method !== "GET" && e.auth !== "admin" && !STAFF_WRITES.has(key(e))).map(key)).toEqual([]);
  });

  it("owner-scoped areas need a signed-in user", () => {
    const open = eps.filter((e) => OWNER_SCOPED.some((p) => e.path === p || e.path.startsWith(p + "/")) && e.auth === "public").map(key);
    expect(open).toEqual([]);
  });

  it("docs/SECURITY_AUDIT.md lists every endpoint as the code has it (npm run security:endpoints)", () => {
    const doc = readFileSync("docs/SECURITY_AUDIT.md", "utf8");
    const block = doc.slice(doc.indexOf("<!-- endpoints:start -->") + "<!-- endpoints:start -->".length, doc.indexOf("<!-- endpoints:end -->")).trim();
    expect(block).toBe(markdownTable(eps));
  });
});
