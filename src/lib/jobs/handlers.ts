/** The job types ModVerse runs in the background. */
import { and, eq, inArray, isNotNull, lt } from "drizzle-orm";
import { z } from "zod";
import { getDb } from "../db/client";
import * as s from "../db/schema";
import { sendEmail } from "../email";
import { getActiveIntegration } from "../integrations/config";
import { defineJob } from "./registry";
import { PermanentJobError, purgeFinished } from "./queue";

const emailPayload = z.object({ to: z.string().email().max(320), subject: z.string().max(300), body: z.string().max(50_000), userId: z.string().uuid().nullable().optional() });

/** One e-mail. Resend failures throw (retried); the job id is the Resend idempotency key. */
defineJob<unknown>("email.send", async (raw, job) => {
  const p = emailPayload.safeParse(raw);
  if (!p.success) throw new PermanentJobError("invalid e-mail payload");
  return sendEmail(p.data, { strict: true, idempotencyKey: `job-${job.id}` });
}, { timeoutMs: 30_000 });

/** Housekeeping: expired sessions, expired verification/reset tokens, old finished jobs. */
defineJob("maintenance.purge", async () => {
  const db = await getDb();
  const now = new Date();
  const sessions = await db.delete(s.sessions).where(lt(s.sessions.expiresAt, now)).returning({ id: s.sessions.id });
  const tokens = await db.delete(s.authTokens).where(lt(s.authTokens.expiresAt, now)).returning({ id: s.authTokens.id });
  const jobs = await purgeFinished(14);
  return { sessions: sessions.length, tokens: tokens.length, jobs };
});

/** Pull tracking for open Shiprocket shipments (the webhook is the primary path; this catches missed events). */
defineJob("courier.sync-open", async () => {
  if (!(await getActiveIntegration("shiprocket"))) return { skipped: "shiprocket inactive" };
  const { syncCourierTracking } = await import("../services/courier");
  const db = await getDb();
  const open = await db.select({ id: s.shipments.id }).from(s.shipments).where(and(eq(s.shipments.provider, "shiprocket"), isNotNull(s.shipments.awb), inArray(s.shipments.status, ["label_created", "pickup_scheduled", "picked_up", "in_transit", "out_for_delivery", "failed_delivery"]))).limit(200);
  let applied = 0, failed = 0;
  for (const sh of open) {
    try { applied += (await syncCourierTracking(null, sh.id)).applied; } catch { failed++; }
  }
  if (failed && failed === open.length) throw new Error(`tracking sync failed for all ${failed} shipments`);
  return { shipments: open.length, applied, failed };
}, { timeoutMs: 5 * 60_000 });

/** Test-only job types (used by the queue tests and the restart drill). */
defineJob<{ fail?: number; permanent?: boolean; sleepMs?: number }>("test.echo", async (p, job) => {
  if (p.sleepMs) await new Promise((r) => setTimeout(r, p.sleepMs));
  if (p.permanent) throw new PermanentJobError("permanent failure requested");
  if (p.fail && job.attempts <= p.fail) throw new Error(`failure ${job.attempts} of ${p.fail}`);
  return { ok: true, attempt: job.attempts };
}, { timeoutMs: 10_000 });
