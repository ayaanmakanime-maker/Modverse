/**
 * In-process worker for deployments without a separate worker process (development, tests, a local production
 * build, or a single-instance deployment with MODVERSE_EMBEDDED_WORKER=true). Retries failed jobs and runs the
 * recurring schedule. Production runs `npm run worker` instead.
 */
import { inlineJobs } from "./dispatch";
import { workerId } from "./queue";

const g = globalThis as unknown as { __mvEmbeddedWorker?: ReturnType<typeof setInterval> };

export function embeddedWorkerWanted(): boolean {
  const v = process.env.MODVERSE_EMBEDDED_WORKER;
  if (v === "true") return true;
  if (v === "false") return false;
  return inlineJobs();
}

export function startEmbeddedWorker(intervalMs = Number(process.env.MODVERSE_WORKER_POLL_MS ?? 15_000)) {
  if (g.__mvEmbeddedWorker || !embeddedWorkerWanted()) return;
  const id = workerId("embedded");
  let busy = false;
  const tick = async () => {
    if (busy) return;
    busy = true;
    try {
      const { enqueueScheduled, runDue } = await import("./runner");
      await enqueueScheduled();
      await runDue(id, { max: 20 });
    } catch (e) {
      console.warn("[jobs] embedded worker:", (e as Error).message);
    } finally {
      busy = false;
    }
  };
  g.__mvEmbeddedWorker = setInterval(() => void tick(), intervalMs);
  g.__mvEmbeddedWorker.unref?.();
  setTimeout(() => void tick(), 5_000).unref?.();
}
