/**
 * Access control over HTTP, against the production build: unauthenticated access, horizontal access (one customer
 * reaching another's records), vertical access (customer → staff → admin), role changes ending sessions and
 * mass-assignment on the profile. Cross-organisation partner isolation is covered at the service layer
 * (tests/integration/partners.test.ts) because it needs orders routed to two manufacturers.
 */
import { expect, test, type APIRequestContext } from "@playwright/test";
import { ADMIN, PASSWORD, uniqueEmail } from "./helpers";

const PNG = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAE0lEQVR4nGP4////BQUFBiAGsgA6JAgb+jYMogAAAABJRU5ErkJggg==", "base64");
const ADDRESS = { fullName: "Asha Rao", phone: "9876500002", line1: "3 Marine Drive", city: "Kochi", state: "Kerala", pincode: "682031" };
const denied = (status: number) => status === 403 || status === 404;

type Ctx = APIRequestContext;

test.describe("access control", () => {
  test.setTimeout(240_000);
  let A: Ctx, B: Ctx, anon: Ctx, admin: Ctx;
  let aId = "", bId = "", bEmail = "";
  const ids = { design: "", address: "", profile: "", upload: "", line: "", order: "", item: "" };

  test.beforeAll(async ({ playwright, baseURL }) => {
    const make = () => playwright.request.newContext({ baseURL, extraHTTPHeaders: { origin: baseURL! } });
    const signUp = async (ctx: Ctx, name: string, email = uniqueEmail(name.toLowerCase())) => {
      const r = await ctx.post("/api/auth/register", { data: { name, email, password: PASSWORD, acceptTerms: true } });
      expect(r.status(), await r.text()).toBe(200);
      return { id: (await r.json()).user.id as string, email };
    };
    [A, B, anon, admin] = await Promise.all([make(), make(), make(), make()]);
    aId = (await signUp(A, "Asha")).id;
    ({ id: bId, email: bEmail } = await signUp(B, "Bala"));
    expect((await admin.post("/api/auth/login", { data: ADMIN })).status()).toBe(200);

    // A's records
    const d = await (await A.post("/api/designs", { data: { modelId: "tee-classic-crew", audience: "men", name: "Mine" } })).json();
    ids.design = d.design.id;
    ids.address = (await (await A.post("/api/account/addresses", { data: ADDRESS })).json()).address.id;
    ids.profile = (await (await A.post("/api/account/measurements", { data: { name: "Me", audience: "men", measurements: { height: 175, chest: 96, waist: 82 } } })).json()).profile.id;
    const up = await A.post("/api/uploads", { multipart: { file: { name: "mine.png", mimeType: "image/png", buffer: PNG } } });
    expect(up.status(), await up.text()).toBe(200);
    ids.upload = (await up.json()).upload.id;
    const cart = await (await A.post("/api/cart", { data: { projectId: ids.design, size: "L", quantity: 1 } })).json();
    ids.line = cart.cart.lines[0].id;
    const co = await A.post("/api/checkout", { data: { address: ADDRESS } });
    expect(co.status(), await co.text()).toBe(200);
    ids.order = (await co.json()).order.id;
    ids.item = (await (await A.get(`/api/orders/${ids.order}`)).json()).items[0].id;
    await A.post("/api/cart", { data: { projectId: ids.design, size: "M", quantity: 1 } });
    ids.line = (await (await A.get("/api/cart")).json()).cart.lines[0].id;
  });

  test.afterAll(async () => {
    await Promise.all([A, B, anon, admin].map((c) => c?.dispose()));
  });

  test("unauthenticated requests are refused on every private endpoint", async () => {
    const userOnly = ["/api/account", "/api/designs", "/api/cart", "/api/orders", "/api/uploads", "/api/fonts", "/api/garment-designs", "/api/account/addresses", "/api/account/measurements", "/api/account/fittings", "/api/auth/sessions", "/api/partner/jobs", `/api/designs/${ids.design}`, `/api/orders/${ids.order}`, `/api/uploads/${ids.upload}`];
    for (const p of userOnly) expect((await anon.get(p)).status(), p).toBe(401);
    for (const p of ["/api/admin/users", "/api/admin/orders", "/api/admin/integrations", "/api/admin/settings"]) expect((await anon.get(p)).status(), p).toBe(401);
    expect((await anon.post("/api/checkout", { data: { address: ADDRESS } })).status()).toBe(401);
    expect((await anon.delete(`/api/designs/${ids.design}`)).status()).toBe(401);
  });

  test("a customer cannot read, change or delete another customer's records", async () => {
    const tries: [string, Promise<{ status(): number }>][] = [
      ["design GET", B.get(`/api/designs/${ids.design}`)],
      ["design PUT", B.put(`/api/designs/${ids.design}`, { data: { config: {} } })],
      ["design PATCH", B.patch(`/api/designs/${ids.design}`, { data: { name: "taken" } })],
      ["design versions", B.get(`/api/designs/${ids.design}/versions`)],
      ["design techpack", B.get(`/api/designs/${ids.design}/techpack`)],
      ["design duplicate", B.post(`/api/designs/${ids.design}/duplicate`, { data: {} })],
      ["address PATCH", B.patch(`/api/account/addresses/${ids.address}`, { data: { ...ADDRESS, line1: "Somewhere else 1" } })],
      ["address DELETE", B.delete(`/api/account/addresses/${ids.address}`)],
      ["measurements PATCH", B.patch(`/api/account/measurements/${ids.profile}`, { data: { name: "Taken", audience: "men", measurements: { height: 175, chest: 96, waist: 82 } } })],
      ["measurements DELETE", B.delete(`/api/account/measurements/${ids.profile}`)],
      ["upload GET", B.get(`/api/uploads/${ids.upload}`)],
      ["cart line PATCH", B.patch(`/api/cart/${ids.line}`, { data: { quantity: 5 } })],
      ["cart line DELETE", B.delete(`/api/cart/${ids.line}`)],
      ["order GET", B.get(`/api/orders/${ids.order}`)],
      ["order cancel", B.post(`/api/orders/${ids.order}/cancel`, { data: { reason: "not mine" } })],
      ["order pay", B.post(`/api/orders/${ids.order}/pay`, { data: { method: "simulated" } })],
      ["order reorder", B.post(`/api/orders/${ids.order}/reorder`, { data: {} })],
      ["order redesign", B.post(`/api/orders/${ids.order}/redesign`, { data: { itemId: ids.item } })],
    ];
    const statuses: string[] = [];
    for (const [what, p] of tries) statuses.push(`${what} → ${(await p).status()}`);
    // refused by the ownership check itself (403/404), not by input validation (400)
    expect(statuses.filter((x) => !/→ (403|404)$/.test(x))).toEqual([]);
    // nothing of A's shows up in B's lists, and A's records are intact
    const bLists = await Promise.all(["/api/designs", "/api/account/addresses", "/api/account/measurements", "/api/uploads", "/api/orders", "/api/cart"].map(async (p) => JSON.stringify(await (await B.get(p)).json())));
    for (const id of Object.values(ids)) for (const l of bLists) expect(l).not.toContain(id);
    expect((await A.get(`/api/designs/${ids.design}`)).status()).toBe(200);
    expect((await (await A.get(`/api/designs/${ids.design}`)).json()).design.name).toBe("Mine");
    expect(JSON.stringify(await (await A.get("/api/account/addresses")).json())).toContain(ids.address);
    expect(JSON.stringify(await (await A.get("/api/account/measurements")).json())).toContain(ids.profile);
    const order = await (await A.get(`/api/orders/${ids.order}`)).json();
    expect(order.order.status).toBe("pending_payment");
    expect(JSON.stringify(await (await A.get("/api/account/measurements")).json())).not.toContain("Taken");
    expect((await (await A.get("/api/cart")).json()).cart.lines[0].quantity).toBe(1);
  });

  test("a customer cannot reach staff or admin endpoints, or raise their own role", async () => {
    const adminReads = ["audit", "catalogue", "designs", "discounts", "disputes", "fit-validation", "garment-library", "graphics", "integrations", "muse", "orders", "partners", "pricing", "production", "settings", "settlements", "shipments", "stats", "users"];
    for (const p of adminReads) expect((await B.get(`/api/admin/${p}`)).status(), p).toBe(403);
    const writes: [string, Promise<{ status(): number }>][] = [
      ["self-promotion", B.patch(`/api/admin/users/${bId}`, { data: { role: "admin" } })],
      ["integration credentials", B.put("/api/admin/integrations/razorpay", { data: { credentials: { keyId: "rzp_test_x", keySecret: "x" } } })],
      ["settings", B.patch("/api/admin/settings", { data: {} })],
      ["pricing", B.put("/api/admin/pricing", { data: {} })],
      ["order status", B.patch(`/api/admin/orders/${ids.order}`, { data: { status: "delivered" } })],
      ["discount", B.post("/api/admin/discounts", { data: { code: "FREE100", percentOff: 100 } })],
    ];
    for (const [what, p] of writes) expect((await p).status(), what).toBe(403);
    // mass assignment on the profile cannot change the role or the e-mail verification
    await B.patch("/api/account", { data: { name: "Bala", role: "admin", emailVerified: true, emailVerifiedAt: new Date().toISOString() } });
    const me = (await (await B.get("/api/auth/me")).json()).user;
    expect(me.role).toBe("customer");
    expect(me.emailVerified).toBe(false);
  });

  test("staff reach staff tools only; a role change ends the account's sessions", async ({ playwright, baseURL }) => {
    expect((await admin.patch(`/api/admin/users/${bId}`, { data: { role: "staff" } })).status()).toBe(200);
    // the old session ended with the role change
    expect((await B.get("/api/account")).status()).toBe(401);
    const staff = await playwright.request.newContext({ baseURL, extraHTTPHeaders: { origin: baseURL! } });
    expect((await staff.post("/api/auth/login", { data: { email: bEmail, password: PASSWORD } })).status()).toBe(200);
    expect((await staff.get("/api/admin/orders")).status()).toBe(200);
    expect((await staff.get(`/api/admin/orders/${ids.order}`)).status()).toBe(200);
    for (const p of ["integrations", "settings", "pricing", "discounts", "audit", "muse"]) expect((await staff.get(`/api/admin/${p}`)).status(), p).toBe(403);
    expect((await staff.patch(`/api/admin/users/${bId}`, { data: { role: "admin" } })).status()).toBe(403);
    expect((await staff.patch(`/api/admin/users/${aId}`, { data: { status: "disabled" } })).status()).toBe(403);
    expect((await staff.put("/api/admin/integrations/razorpay", { data: { credentials: {} } })).status()).toBe(403);
    expect((await (await staff.get("/api/auth/me")).json()).user.role).toBe("staff");
    await staff.dispose();
  });

  test("a customer who is not a partner gets nothing from the partner portal", async () => {
    for (const p of ["/api/partner/jobs", "/api/partner/shipments", "/api/partner/payouts", "/api/partner/members"]) {
      const s = (await A.get(p)).status();
      expect(denied(s), `${p} → ${s}`).toBe(true);
    }
    const s = (await A.get("/api/partner/jobs/00000000-0000-4000-8000-000000000000")).status();
    expect(denied(s)).toBe(true);
  });

  test("sign-in rotates the session; the cookie from before stops working", async ({ playwright, baseURL }) => {
    const c = await playwright.request.newContext({ baseURL, extraHTTPHeaders: { origin: baseURL! } });
    const email = uniqueEmail("rotate");
    await c.post("/api/auth/register", { data: { name: "Rota", email, password: PASSWORD, acceptTerms: true } });
    const before = (await c.storageState()).cookies.find((k) => k.name === "mv_session")!.value;
    expect((await c.post("/api/auth/login", { data: { email, password: PASSWORD } })).status()).toBe(200);
    const after = (await c.storageState()).cookies.find((k) => k.name === "mv_session")!.value;
    expect(after).not.toBe(before);
    const old = await playwright.request.newContext({ baseURL, extraHTTPHeaders: { origin: baseURL!, cookie: `mv_session=${before}` } });
    expect((await old.get("/api/account")).status()).toBe(401);
    expect((await c.get("/api/account")).status()).toBe(200);
    await Promise.all([c.dispose(), old.dispose()]);
  });

  test("request bodies over the limit are refused (chunked bodies: tests/unit/security-v4.test.ts)", async () => {
    const big = "x".repeat(2_100_000);
    const r = await A.post("/api/designs", { data: JSON.stringify({ modelId: "tee-classic-crew", audience: "men", name: big }), headers: { "content-type": "application/json" } });
    expect(r.status()).toBe(413);
  });
});
