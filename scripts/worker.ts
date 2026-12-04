/**
 * Background worker: runs queued jobs and the recurring schedule (npm run worker). Run one or more next to the web
 * processes; they coordinate through the database (SKIP LOCKED claims, leases), so any number is safe.
 * SIGTERM/SIGINT: finishes the current job, then exits. A worker killed mid-job leaves its lease to expire and the
 * job is picked up again by another worker (or this one after a restart).
 */
import { assertEnvironment } from "../src/lib/config/env";
import { closeDb } from "../src/lib/db/client";
import { workerId } from "../src/lib/jobs/queue";
import { enqueueScheduled, runDue } from "../src/lib/jobs/runner";

assertEnvironment();
const id = workerId(process.env.MODVERSE_WORKER_NAME ?? "worker");
const pollMs = Number(process.env.MODVERSE_WORKER_POLL_MS ?? 2_000);
const once = process.argv.includes("--once");
let stopping = false;
let lastSchedule = 0;

for (const sig of ["SIGTERM", "SIGINT"] as const) process.on(sig, () => { if (!stopping) console.log(`[worker] ${sig}: finishing the current job`); stopping = true; });

(async () => {
  console.log(`[worker] ${id} started (poll ${pollMs} ms)`);
  while (!stopping) {
    if (Date.now() - lastSchedule > 60_000) {
      lastSchedule = Date.now();
      await enqueueScheduled().catch((e) => console.warn("[worker] schedule:", (e as Error).message));
    }
    const sum = await runDue(id, { max: 50 }).catch((e) => { console.warn("[worker] run:", (e as Error).message); return null; });
    if (sum?.claimed) console.log(`[worker] ran ${sum.claimed}: ${sum.succeeded} ok, ${sum.retried} retrying, ${sum.dead} dead${sum.lost ? `, ${sum.lost} lease lost` : ""}`);
    if (once) break;
    if (!sum?.claimed) await new Promise((r) => setTimeout(r, pollMs));
  }
  await closeDb();
  console.log("[worker] stopped");
  process.exit(0);
})().catch(async (e) => {
  console.error("[worker] fatal:", e);
  await closeDb().catch(() => undefined);
  process.exit(1);
});
