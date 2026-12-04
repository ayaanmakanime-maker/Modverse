/**
 * Durable job queue: success, retries with backoff, dead letter, admin retry/cancel, leases that survive a dead
 * worker, concurrent claims, idempotent enqueueing, timeouts, the recurring schedule, notifications as jobs — and,
 * on real PostgreSQL (DATABASE_URL), a worker process killed mid-job whose job is finished after a restart.
 */
import { spawn } from "node:child_process";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
process.env.MODVERSE_DB = "memory";
process.env.MODVERSE_DATA_DIR = ".data/test-jobs";
process.env.MODVERSE_DEMO_ACCOUNTS = "false";
process.env.ADMIN_PASSWORD = "Integration-Test-Admin-9!";
process.env.MODVERSE_JOBS_INLINE = "true";

import { eq, inArray, sql } from "drizzle-orm";
import { getDb } from "@/lib/db/client";
import * as s from "@/lib/db/schema";
import { backoffMs, cancelJob, claim, complete, enqueue, getJob, jobStats, retryJob, workerId } from "@/lib/jobs/queue";
import { enqueueScheduled, runDue, runJob, SCHEDULE } from "@/lib/jobs/runner";
import { defineJob } from "@/lib/jobs/registry";
import { notifyTeam } from "@/lib/services/notify";

const W = workerId("test");
/** Make every queued job of these ids due now (skips the backoff wait). */
async function dueNow(ids: string[]) {
  const db = await getDb();
  await db.update(s.jobs).set({ runAt: new Date(Date.now() - 1000) }).where(inArray(s.jobs.id, ids));
}
const RUN = Math.random().toString(36).slice(2, 8);

beforeAll(async () => {
  await getDb();
  defineJob("test.slow", async () => { await new Promise((r) => setTimeout(r, 400)); return "late"; }, { timeoutMs: 100 });
});

describe("job queue", () => {
  it("runs a job and records the result", async () => {
    const j = await enqueue("test.echo", {});
    expect(j.status).toBe("queued");
    const sum = await runDue(W, { types: ["test.echo"] });
    expect(sum.succeeded).toBeGreaterThanOrEqual(1);
    const done = await getJob(j.id);
    expect(done).toMatchObject({ status: "succeeded", attempts: 1, lockedBy: null, result: { ok: true, attempt: 1 } });
    expect(done!.finishedAt).toBeInstanceOf(Date);
  });

  it("retries failures with exponential backoff, then succeeds", async () => {
    const j = await enqueue("test.echo", { fail: 2 }, { maxAttempts: 5 });
    await runDue(W, { types: ["test.echo"] });
    let r = await getJob(j.id);
    expect(r).toMatchObject({ status: "queued", attempts: 1, lastError: "failure 1 of 2" });
    expect(r!.runAt.getTime()).toBeGreaterThan(Date.now() + 2_000); // ~5 s later, not immediately
    expect((await runDue(W, { types: ["test.echo"] })).claimed).toBe(0); // not due yet
    await dueNow([j.id]);
    await runDue(W, { types: ["test.echo"] });
    r = await getJob(j.id);
    expect(r).toMatchObject({ status: "queued", attempts: 2 });
    await dueNow([j.id]);
    await runDue(W, { types: ["test.echo"] });
    expect(await getJob(j.id)).toMatchObject({ status: "succeeded", attempts: 3, lastError: null });
  });

  it("backoff doubles per attempt with jitter and a cap", () => {
    const mid = () => 0.5;
    expect(backoffMs(1, 5_000, 1e9, mid)).toBe(5_000);
    expect(backoffMs(2, 5_000, 1e9, mid)).toBe(10_000);
    expect(backoffMs(5, 5_000, 1e9, mid)).toBe(80_000);
    expect(backoffMs(30, 5_000, 60_000, mid)).toBe(60_000);
    expect(backoffMs(1, 5_000, 1e9, () => 0)).toBe(4_000);
    expect(backoffMs(1, 5_000, 1e9, () => 1)).toBe(6_000);
  });

  it("moves a job to the dead letter after its last attempt; an admin can retry or cancel it", async () => {
    const j = await enqueue("test.echo", { fail: 99 }, { maxAttempts: 2 });
    await runDue(W, { types: ["test.echo"] });
    await dueNow([j.id]);
    await runDue(W, { types: ["test.echo"] });
    expect(await getJob(j.id)).toMatchObject({ status: "dead", attempts: 2, lastError: "failure 2 of 99" });
    await dueNow([j.id]);
    expect((await runDue(W, { types: ["test.echo"] })).claimed).toBe(0); // dead jobs are not picked up
    expect((await retryJob(j.id))?.status).toBe("queued");
    expect(await getJob(j.id)).toMatchObject({ attempts: 0 });
    expect((await cancelJob(j.id))?.status).toBe("cancelled");
    expect((await runDue(W, { types: ["test.echo"] })).claimed).toBe(0);
    expect(await retryJob((await enqueue("test.echo", {})).id)).toBeNull(); // only dead/cancelled jobs can be retried
  });

  it("dead-letters permanent errors and unknown job types at once", async () => {
    const p = await enqueue("test.echo", { permanent: true }, { maxAttempts: 5 });
    const u = await enqueue(`test.unknown-${RUN}`, {});
    await runDue(W, { types: ["test.echo", `test.unknown-${RUN}`] });
    expect(await getJob(p.id)).toMatchObject({ status: "dead", attempts: 1 });
    expect((await getJob(u.id))?.lastError).toMatch(/no handler/);
  });

  it("times out a handler that runs too long and retries it", async () => {
    const j = await enqueue("test.slow", {}, { maxAttempts: 3 });
    await runDue(W, { types: ["test.slow"] });
    expect(await getJob(j.id)).toMatchObject({ status: "queued", attempts: 1 });
    expect((await getJob(j.id))?.lastError).toMatch(/timed out/);
  });

  it("returns the first job for a repeated idempotency key", async () => {
    const a = await enqueue("test.echo", { n: 1 }, { idempotencyKey: `once-${RUN}` });
    const b = await enqueue("test.echo", { n: 2 }, { idempotencyKey: `once-${RUN}` });
    expect(b.id).toBe(a.id);
    expect(b.payload).toEqual({ n: 1 });
  });

  it("never gives the same job to two workers", async () => {
    const created = await Promise.all(Array.from({ length: 12 }, () => enqueue("test.echo", { c: RUN })));
    const ids = new Set(created.map((j) => j.id));
    const [a, b, c] = await Promise.all([claim("w-a", { types: ["test.echo"], limit: 8 }), claim("w-b", { types: ["test.echo"], limit: 8 }), claim("w-c", { types: ["test.echo"], limit: 8 })]);
    const mine = [...a, ...b, ...c].filter((j) => ids.has(j.id));
    expect(new Set(mine.map((j) => j.id)).size).toBe(mine.length); // no duplicates
    expect(mine.length).toBe(12);
    for (const [w, list] of [["w-a", a], ["w-b", b], ["w-c", c]] as const) for (const j of list) await complete(j.id, w, null);
  });

  it("re-claims a job whose worker died (expired lease); the old worker cannot finish it", async () => {
    const j = await enqueue("test.echo", { lease: RUN });
    const [held] = (await claim("dead-worker", { types: ["test.echo"], limit: 20, leaseMs: 50 })).filter((x) => x.id === j.id);
    expect(held).toBeDefined();
    expect((await claim("other", { types: ["test.echo"], limit: 20 })).some((x) => x.id === j.id)).toBe(false); // lease still valid
    await new Promise((r) => setTimeout(r, 120));
    const again = (await claim("rescuer", { types: ["test.echo"], limit: 20 })).find((x) => x.id === j.id);
    expect(again).toMatchObject({ lockedBy: "rescuer", attempts: 2 });
    expect(await complete(j.id, "dead-worker", "stale")).toBe(false);
    expect(await runJob(again!, "rescuer")).toBe("succeeded");
  });

  it("enqueues each scheduled slot once, however many workers ask", async () => {
    const now = Date.UTC(2031, 0, 1, 12, 0, 0);
    await enqueueScheduled(now);
    await enqueueScheduled(now + 1000);
    const db = await getDb();
    const rows = await db.select().from(s.jobs).where(sql`idempotency_key like ${"schedule:%"}`);
    for (const sch of SCHEDULE) expect(rows.filter((r) => r.idempotencyKey === `schedule:${sch.type}:${Math.floor(now / sch.everyMs)}`)).toHaveLength(1);
  });

  it("runs housekeeping: expired sessions are purged", async () => {
    const db = await getDb();
    const [u] = await db.insert(s.users).values({ email: `purge-${RUN}@example.com`, name: "Purge", passwordHash: "x" }).returning();
    await db.insert(s.sessions).values({ id: `expired-${RUN}`, userId: u.id, expiresAt: new Date(Date.now() - 1000) });
    const j = await enqueue("maintenance.purge", {});
    await runDue(W, { types: ["maintenance.purge"] });
    expect((await getJob(j.id))?.status).toBe("succeeded");
    // a scheduled purge from an earlier test may run in the same batch and remove the session first
    const purges = await db.select().from(s.jobs).where(sql`type = 'maintenance.purge' and status = 'succeeded'`);
    expect(purges.reduce((n, p) => n + ((p.result as { sessions?: number } | null)?.sessions ?? 0), 0)).toBeGreaterThanOrEqual(1);
    expect(await db.select().from(s.sessions).where(eq(s.sessions.id, `expired-${RUN}`))).toHaveLength(0);
  });

  it("sends workflow notifications as durable e-mail jobs", async () => {
    const db = await getDb();
    await db.insert(s.users).values({ email: `ops-${RUN}@example.com`, name: "Ops", passwordHash: "x", role: "staff" });
    await notifyTeam({ subject: `Queue check ${RUN}`, body: "hello" });
    const sent = await db.select().from(s.jobs).where(sql`type = 'email.send' and payload->>'subject' = ${`Queue check ${RUN}`}`);
    expect(sent.length).toBeGreaterThanOrEqual(1);
    expect(sent.every((j) => j.status === "succeeded")).toBe(true); // attempted inline here (no worker)
    const mail = await db.select().from(s.outboxEmails).where(eq(s.outboxEmails.subject, `Queue check ${RUN}`));
    expect(mail.length).toBe(sent.length);
    const st = await jobStats();
    expect(st.totals.succeeded).toBeGreaterThan(0);
  });
});

const PG = process.env.DATABASE_URL;
describe.skipIf(!PG)("worker restart drill (PostgreSQL)", () => {
  afterAll(async () => {
    const db = await getDb();
    await db.delete(s.jobs).where(sql`payload->>'drill' = ${RUN}`);
  });

  it("finishes a job after its worker process is killed mid-job and a new worker starts", async () => {
    const j = await enqueue("test.echo", { drill: RUN, sleepMs: 4_000 }, { maxAttempts: 3 });
    const env = { ...process.env, MODVERSE_ENV: "test", MODVERSE_DB: "", MODVERSE_WORKER_POLL_MS: "200" };
    const w1 = spawn("npx", ["tsx", "--conditions=react-server", "scripts/worker.ts"], { env, stdio: "ignore", detached: true });
    // wait until the first worker holds the job, then kill it hard (no graceful shutdown)
    for (let i = 0; i < 100 && (await getJob(j.id))?.status !== "running"; i++) await new Promise((r) => setTimeout(r, 100));
    expect((await getJob(j.id))?.status).toBe("running");
    process.kill(-w1.pid!, "SIGKILL");
    // simulate the lease running out (60 s in production) instead of waiting for it
    const db = await getDb();
    await db.update(s.jobs).set({ lockedUntil: new Date(Date.now() - 1000) }).where(eq(s.jobs.id, j.id));
    const w2 = spawn("npx", ["tsx", "--conditions=react-server", "scripts/worker.ts"], { env, stdio: "ignore", detached: true });
    try {
      for (let i = 0; i < 200 && (await getJob(j.id))?.status !== "succeeded"; i++) await new Promise((r) => setTimeout(r, 100));
      expect(await getJob(j.id)).toMatchObject({ status: "succeeded", attempts: 2 });
    } finally {
      process.kill(-w2.pid!, "SIGTERM");
    }
  }, 60_000);
});
