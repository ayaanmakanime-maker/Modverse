import { z } from "zod";
import { route } from "@/lib/api/handler";
import { jobStats, listJobs } from "@/lib/jobs/queue";

const q = z.object({ status: z.enum(["queued", "running", "succeeded", "dead", "cancelled"]).optional(), type: z.string().max(80).optional() });

/** Background job queue: totals by status and type, and the latest jobs (payloads omitted: they can hold addresses). */
export const GET = route({ auth: "admin" }, async ({ query }) => {
  const f = query(q);
  const [stats, rows] = await Promise.all([jobStats(), listJobs({ status: f.status, type: f.type, limit: 100 })]);
  return { stats, jobs: rows.map(({ payload: _p, result: _r, ...j }) => { void _p; void _r; return j; }) };
});
