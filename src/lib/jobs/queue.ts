/**
 * Durable job queue on PostgreSQL (the `jobs` table).
 *
 *  · enqueue: persists the job before anything runs; an idempotency key makes repeated enqueueing return the first job.
 *  · claim: `FOR UPDATE SKIP LOCKED`, so concurrent workers never take the same job; a claim holds a lease
 *    (`locked_until`). A job whose worker died is claimed again once its lease has expired — jobs survive restarts.
 *  · complete / fail: only the lease holder can finish a job. Failures retry with exponential backoff and jitter
 *    until `max_attempts`, then the job is "dead" (dead letter) and waits for an admin to retry or cancel it.
 *  · Handlers must be idempotent: a job can run more than once if a worker dies after doing the work but before
 *    recording it.
 */
import { randomBytes } from "node:crypto";
import { and, desc, eq, inArray, sql } from "drizzle-orm";
import { getDb } from "../db/client";
import { jobs } from "../db/schema";

export type Job = typeof jobs.$inferSelect;
export type JobStatus = Job["status"];

export interface EnqueueOptions {
  runAt?: Date;
  delayMs?: number;
  maxAttempts?: number;
  priority?: number;
  idempotencyKey?: string;
}

export const workerId = (name = "worker") => `${name}:${process.pid}:${randomBytes(3).toString("hex")}`;

export async function enqueue(type: string, payload: unknown = {}, opts: EnqueueOptions = {}): Promise<Job> {
  const db = await getDb();
  const runAt = opts.runAt ?? new Date(Date.now() + (opts.delayMs ?? 0));
  const values = { type, payload: payload as object, runAt, maxAttempts: opts.maxAttempts ?? 5, priority: opts.priority ?? 0, idempotencyKey: opts.idempotencyKey ?? null };
  if (!opts.idempotencyKey) return (await db.insert(jobs).values(values).returning())[0];
  const [row] = await db.insert(jobs).values(values).onConflictDoNothing({ target: jobs.idempotencyKey }).returning();
  if (row) return row;
  return (await db.select().from(jobs).where(eq(jobs.idempotencyKey, opts.idempotencyKey)))[0];
}

/** Claim up to `limit` due jobs (queued and due, or running with an expired lease). */
export async function claim(worker: string, opts: { types?: string[]; limit?: number; leaseMs?: number } = {}): Promise<Job[]> {
  const db = await getDb();
  const limit = Math.max(1, Math.min(opts.limit ?? 1, 50));
  const leaseMs = opts.leaseMs ?? 60_000;
  const typeFilter = opts.types?.length ? sql`and type in (${sql.join(opts.types.map((t) => sql`${t}`), sql`, `)})` : sql``;
  const res = await db.execute(sql`
    update jobs set status = 'running', locked_by = ${worker}, locked_until = now() + (${leaseMs} * interval '1 millisecond'),
      attempts = attempts + 1, started_at = coalesce(started_at, now()), updated_at = now()
    where id in (
      select id from jobs
      where ((status = 'queued' and run_at <= now()) or (status = 'running' and locked_until < now())) ${typeFilter}
      order by priority desc, run_at asc
      limit ${limit}
      for update skip locked
    )
    returning id`);
  const ids = (res as unknown as { rows: { id: string }[] }).rows.map((r) => r.id);
  if (!ids.length) return [];
  return db.select().from(jobs).where(inArray(jobs.id, ids));
}

/** Claim one specific job if it is due and free (used to attempt a just-enqueued job at once). */
export async function claimById(id: string, worker: string, leaseMs = 60_000): Promise<Job | null> {
  const db = await getDb();
  const res = await db.execute(sql`
    update jobs set status = 'running', locked_by = ${worker}, locked_until = now() + (${leaseMs} * interval '1 millisecond'),
      attempts = attempts + 1, started_at = coalesce(started_at, now()), updated_at = now()
    where id = (select id from jobs where id = ${id} and ((status = 'queued' and run_at <= now()) or (status = 'running' and locked_until < now())) for update skip locked)
    returning id`);
  if (!(res as unknown as { rows: unknown[] }).rows.length) return null;
  return getJob(id);
}

/** Extend the lease of a long-running job. False if the lease was lost (another worker may now hold it). */
export async function heartbeat(id: string, worker: string, leaseMs = 60_000): Promise<boolean> {
  const db = await getDb();
  const r = await db.update(jobs).set({ lockedUntil: new Date(Date.now() + leaseMs), updatedAt: new Date() }).where(and(eq(jobs.id, id), eq(jobs.lockedBy, worker), eq(jobs.status, "running"))).returning({ id: jobs.id });
  return r.length === 1;
}

export async function complete(id: string, worker: string, result?: unknown): Promise<boolean> {
  const db = await getDb();
  const r = await db.update(jobs).set({ status: "succeeded", result: (result ?? null) as object, lockedBy: null, lockedUntil: null, lastError: null, finishedAt: new Date(), updatedAt: new Date() }).where(and(eq(jobs.id, id), eq(jobs.lockedBy, worker), eq(jobs.status, "running"))).returning({ id: jobs.id });
  return r.length === 1;
}

/** Delay before attempt n+1 after n failed attempts: base·2^(n-1), capped, ±20 % jitter. */
export function backoffMs(attempts: number, baseMs = 5_000, maxMs = 30 * 60_000, rand = Math.random): number {
  const d = Math.min(maxMs, baseMs * 2 ** Math.max(0, attempts - 1));
  return Math.round(d * (0.8 + 0.4 * rand()));
}

export class PermanentJobError extends Error {}

export async function fail(job: Pick<Job, "id" | "attempts" | "maxAttempts">, worker: string, error: unknown): Promise<JobStatus | null> {
  const db = await getDb();
  const message = (error instanceof Error ? error.message : String(error)).slice(0, 1000);
  const dead = error instanceof PermanentJobError || job.attempts >= job.maxAttempts;
  const set = dead
    ? { status: "dead" as const, lockedBy: null, lockedUntil: null, lastError: message, finishedAt: new Date(), updatedAt: new Date() }
    : { status: "queued" as const, lockedBy: null, lockedUntil: null, lastError: message, runAt: new Date(Date.now() + backoffMs(job.attempts)), updatedAt: new Date() };
  const r = await db.update(jobs).set(set).where(and(eq(jobs.id, job.id), eq(jobs.lockedBy, worker), eq(jobs.status, "running"))).returning({ status: jobs.status });
  return r[0]?.status ?? null;
}

/** Admin: put a dead (or cancelled) job back in the queue with a fresh attempt budget. */
export async function retryJob(id: string): Promise<Job | null> {
  const db = await getDb();
  const [r] = await db.update(jobs).set({ status: "queued", attempts: 0, runAt: new Date(), lockedBy: null, lockedUntil: null, finishedAt: null, updatedAt: new Date() }).where(and(eq(jobs.id, id), inArray(jobs.status, ["dead", "cancelled"]))).returning();
  return r ?? null;
}

/** Admin: cancel a job that has not finished. A running job's handler is not interrupted; its result is discarded. */
export async function cancelJob(id: string): Promise<Job | null> {
  const db = await getDb();
  const [r] = await db.update(jobs).set({ status: "cancelled", lockedBy: null, lockedUntil: null, finishedAt: new Date(), updatedAt: new Date() }).where(and(eq(jobs.id, id), inArray(jobs.status, ["queued", "running", "dead"]))).returning();
  return r ?? null;
}

export async function getJob(id: string): Promise<Job | null> {
  const db = await getDb();
  return (await db.select().from(jobs).where(eq(jobs.id, id)))[0] ?? null;
}

export async function jobStats() {
  const db = await getDb();
  const rows = await db.select({ type: jobs.type, status: jobs.status, n: sql<number>`count(*)::int` }).from(jobs).groupBy(jobs.type, jobs.status);
  const totals: Record<string, number> = { queued: 0, running: 0, succeeded: 0, dead: 0, cancelled: 0 };
  for (const r of rows) totals[r.status] = (totals[r.status] ?? 0) + r.n;
  const [oldest] = await db.select({ runAt: jobs.runAt }).from(jobs).where(and(eq(jobs.status, "queued"), sql`run_at <= now()`)).orderBy(jobs.runAt).limit(1);
  return { totals, byType: rows, oldestDueAgeSec: oldest ? Math.max(0, Math.round((Date.now() - oldest.runAt.getTime()) / 1000)) : 0 };
}

export async function listJobs(opts: { status?: JobStatus; type?: string; limit?: number } = {}) {
  const db = await getDb();
  const conds = [opts.status ? eq(jobs.status, opts.status) : undefined, opts.type ? eq(jobs.type, opts.type) : undefined].filter(Boolean);
  return db.select().from(jobs).where(conds.length ? and(...conds) : undefined).orderBy(desc(jobs.updatedAt)).limit(Math.min(opts.limit ?? 50, 200));
}

/** Delete finished jobs older than `days` (succeeded and cancelled; dead jobs are kept for review). */
export async function purgeFinished(days = 14): Promise<number> {
  const db = await getDb();
  const r = await db.delete(jobs).where(and(inArray(jobs.status, ["succeeded", "cancelled"]), sql`finished_at < now() - (${days} * interval '1 day')`)).returning({ id: jobs.id });
  return r.length;
}
