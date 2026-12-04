/**
 * Runs claimed jobs: one handler call per job, with a timeout and a lease heartbeat. Used by the worker process
 * (scripts/worker.ts), the embedded worker in development (src/lib/jobs/embedded.ts) and the tests.
 */
import "./handlers";
import { claim, complete, enqueue, fail, heartbeat, PermanentJobError, type Job, type JobStatus } from "./queue";
import { jobDefinition } from "./registry";

export interface RunSummary { claimed: number; succeeded: number; retried: number; dead: number; lost: number }

const LEASE_MS = 60_000;

async function withTimeout<T>(p: Promise<T>, ms: number, what: string): Promise<T> {
  let t: ReturnType<typeof setTimeout> | undefined;
  try {
    return await Promise.race([p, new Promise<never>((_, rej) => { t = setTimeout(() => rej(new Error(`${what} timed out after ${ms} ms`)), ms); })]);
  } finally {
    clearTimeout(t);
  }
}

export async function runJob(job: Job, worker: string): Promise<JobStatus | "lost"> {
  const def = jobDefinition(job.type);
  const beat = setInterval(() => void heartbeat(job.id, worker, LEASE_MS).catch(() => undefined), LEASE_MS / 3);
  try {
    if (!def) throw new PermanentJobError(`no handler for job type "${job.type}"`);
    const result = await withTimeout(def.handler(job.payload, job), def.timeoutMs, job.type);
    return (await complete(job.id, worker, result)) ? "succeeded" : "lost";
  } catch (e) {
    return (await fail(job, worker, e)) ?? "lost";
  } finally {
    clearInterval(beat);
  }
}

/** Claim and run due jobs until none are left or `max` have run. */
export async function runDue(worker: string, opts: { max?: number; types?: string[]; batch?: number } = {}): Promise<RunSummary> {
  const sum: RunSummary = { claimed: 0, succeeded: 0, retried: 0, dead: 0, lost: 0 };
  const max = opts.max ?? 100;
  while (sum.claimed < max) {
    const batch = await claim(worker, { types: opts.types, limit: Math.min(opts.batch ?? 5, max - sum.claimed), leaseMs: LEASE_MS });
    if (!batch.length) break;
    sum.claimed += batch.length;
    for (const job of batch) {
      const r = await runJob(job, worker);
      if (r === "succeeded") sum.succeeded++;
      else if (r === "queued") sum.retried++;
      else if (r === "dead") sum.dead++;
      else sum.lost++;
    }
  }
  return sum;
}

/** Recurring jobs. Each slot is enqueued once across all workers (idempotency key per slot). */
export const SCHEDULE: { type: string; everyMs: number }[] = [
  { type: "maintenance.purge", everyMs: 6 * 60 * 60_000 },
  { type: "courier.sync-open", everyMs: 30 * 60_000 },
];

export async function enqueueScheduled(now = Date.now()): Promise<number> {
  let n = 0;
  for (const s of SCHEDULE) {
    const slot = Math.floor(now / s.everyMs);
    const job = await enqueue(s.type, {}, { idempotencyKey: `schedule:${s.type}:${slot}`, maxAttempts: 3 });
    if (job.createdAt.getTime() >= now - 5_000) n++;
  }
  return n;
}
