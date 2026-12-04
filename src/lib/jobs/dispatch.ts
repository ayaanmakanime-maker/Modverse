/**
 * Where background work goes. With a worker process (production: `npm run worker`) jobs are only enqueued.
 * Without one (development, tests, a local production build) they are also attempted at once, in the request, so
 * behaviour stays immediate; a failed attempt stays queued and is retried by the embedded or separate worker.
 */
import { modverseEnv } from "../config/env";
import { enqueue, type EnqueueOptions, type Job, workerId } from "./queue";

export function inlineJobs(): boolean {
  const v = process.env.MODVERSE_JOBS_INLINE;
  if (v === "true") return true;
  if (v === "false") return false;
  const m = modverseEnv();
  return m !== "production" && m !== "staging";
}

const inlineWorker = workerId("inline");

export async function dispatch(type: string, payload: unknown, opts: EnqueueOptions = {}): Promise<Job> {
  const job = await enqueue(type, payload, opts);
  if (inlineJobs() && job.status === "queued" && !opts.delayMs && !opts.runAt) {
    const { claimById, getJob } = await import("./queue");
    const { runJob } = await import("./runner");
    const mine = await claimById(job.id, inlineWorker); // null if a worker already took it
    if (mine) {
      await runJob(mine, inlineWorker);
      return (await getJob(job.id)) ?? job;
    }
  }
  return job;
}
