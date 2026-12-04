import "server-only";
import { getDb } from "./db/client";
import { outboxEmails } from "./db/schema";
import { getActiveIntegration } from "./integrations/config";

/**
 * Sends transactional email. With no email provider configured, messages are
 * stored in the local simulated mailbox (Account → Mailbox) — clearly labelled.
 */
/**
 * `strict` (used by the job queue): when Resend is active, a failed delivery throws so the job is retried, and the
 * job id is sent as Resend's Idempotency-Key so a retry after a lost acknowledgement does not send twice.
 * Without it, a failed delivery falls back to the in-app mailbox.
 */
export async function sendEmail(msg: { to: string; subject: string; body: string; userId?: string | null }, opts: { strict?: boolean; idempotencyKey?: string } = {}): Promise<{ provider: string; delivered: boolean }> {
  const db = await getDb();
  // Guest accounts use unroutable throw-away addresses: their messages stay in the in-app mailbox.
  const resend = msg.to.toLowerCase().endsWith("@guest.modverse.local") ? null : await getActiveIntegration("resend");
  if (resend) {
    try {
      const res = await fetch("https://api.resend.com/emails", {
        method: "POST",
        headers: { Authorization: `Bearer ${resend.credentials.apiKey}`, "Content-Type": "application/json", ...(opts.idempotencyKey ? { "Idempotency-Key": opts.idempotencyKey } : {}) },
        body: JSON.stringify({ from: resend.credentials.from, to: [msg.to], subject: msg.subject, text: msg.body }),
        signal: AbortSignal.timeout(10_000),
      });
      if (res.ok) {
        await db.insert(outboxEmails).values({ userId: msg.userId ?? null, to: msg.to, subject: msg.subject, body: "[sent via Resend]", provider: "resend" });
        return { provider: "resend", delivered: true };
      }
      console.error("[email] Resend error", res.status);
      if (opts.strict) throw new Error(`Resend answered HTTP ${res.status}`);
    } catch (e) {
      if (opts.strict) throw e;
      console.error("[email] Resend request failed", e);
    }
  }
  await db.insert(outboxEmails).values({ userId: msg.userId ?? null, to: msg.to, subject: msg.subject, body: msg.body, provider: "local-simulated" });
  return { provider: "local-simulated", delivered: false };
}
