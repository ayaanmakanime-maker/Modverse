import { sql } from "drizzle-orm";
import { NextResponse } from "next/server";
import { getDbState } from "@/lib/db/client";
import { redisConfigured, redisPing } from "@/lib/infra/redis";
import { modverseEnv } from "@/lib/config/env";
import { jobStats } from "@/lib/jobs/queue";

export const dynamic = "force-dynamic";

/**
 * Readiness probe for load balancers and orchestrators: 200 when the database answers (and Redis, where configured),
 * 503 otherwise. Reports dependency status only — no data, versions or configuration values.
 */
export async function GET() {
  const checks: Record<string, { ok: boolean; ms?: number; driver?: string; error?: string }> = {};
  const t = Date.now();
  try {
    const s = await getDbState();
    await s.db.execute(sql`select 1`);
    checks.database = { ok: true, ms: Date.now() - t, driver: s.driver };
  } catch {
    checks.database = { ok: false, error: "unreachable" };
  }
  if (redisConfigured()) {
    const r = await redisPing();
    checks.redis = r.ok ? { ok: true, ms: r.ms } : { ok: false, error: "unreachable" };
  }
  const ok = Object.values(checks).every((c) => c.ok);
  // background queue: informational (the web tier can serve while the worker catches up)
  let queue: { dead: number; due: number; oldestDueAgeSec: number } | null = null;
  if (checks.database.ok) {
    try {
      const st = await jobStats();
      queue = { dead: st.totals.dead ?? 0, due: st.totals.queued ?? 0, oldestDueAgeSec: st.oldestDueAgeSec };
    } catch {
      queue = null;
    }
  }
  return NextResponse.json({ ok, mode: modverseEnv(), checks, queue }, { status: ok ? 200 : 503, headers: { "cache-control": "no-store" } });
}
