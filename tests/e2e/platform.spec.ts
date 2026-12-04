/** Platform probes and response hardening on the production build. */
import { expect, test } from "@playwright/test";
import { PASSWORD, uniqueEmail } from "./helpers";

test("health and readiness probes", async ({ request }) => {
  const h = await request.get("/api/health");
  expect(h.status()).toBe(200);
  const r = await request.get("/api/ready");
  expect(r.status()).toBe(200);
  const body = await r.json();
  expect(body.ok).toBe(true);
  expect(body.mode).toBe("test");
  expect(body.checks.database.ok).toBe(true);
  expect(body.queue).toMatchObject({ dead: expect.any(Number), due: expect.any(Number) });
  expect(r.headers()["cache-control"]).toContain("no-store");
  expect(JSON.stringify(body)).not.toMatch(/postgres:\/\/|redis:\/\/|password/i);
});

test("security headers and session cookie flags", async ({ request, baseURL }) => {
  const page = await request.get("/");
  const hd = page.headers();
  expect(hd["content-security-policy"]).toContain("frame-ancestors 'none'");
  expect(hd["x-frame-options"]).toBe("DENY");
  expect(hd["x-content-type-options"]).toBe("nosniff");
  expect(hd["x-powered-by"]).toBeUndefined();
  const reg = await request.post("/api/auth/register", { headers: { origin: baseURL! }, data: { name: "Cookie Check", email: uniqueEmail("cookie"), password: PASSWORD, acceptTerms: true } });
  const set = reg.headers()["set-cookie"] ?? "";
  expect(set).toMatch(/mv_session=/);
  expect(set).toMatch(/HttpOnly/i);
  expect(set).toMatch(/SameSite=lax/i);
});

test("cross-site writes are refused", async ({ request }) => {
  const r = await request.post("/api/auth/login", { headers: { origin: "https://evil.example" }, data: { email: "x@example.com", password: "x" } });
  expect(r.status()).toBe(403);
});
