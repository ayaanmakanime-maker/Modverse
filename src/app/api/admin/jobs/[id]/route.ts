import { z } from "zod";
import { route, notFound } from "@/lib/api/handler";
import { cancelJob, retryJob } from "@/lib/jobs/queue";
import { audit } from "@/lib/audit";

const schema = z.object({ action: z.enum(["retry", "cancel"]) });

/** Retry a dead job with a fresh attempt budget, or cancel a job that has not finished. */
export const POST = route<{ id: string }>({ auth: "admin" }, async ({ user, params, body, ipHash }) => {
  const { action } = await body(schema);
  const id = z.string().uuid().parse(params.id);
  const job = action === "retry" ? await retryJob(id) : await cancelJob(id);
  if (!job) throw notFound("Job in a state that allows this");
  await audit({ actorUserId: user.id, action: `admin.job_${action}`, entityType: "job", entityId: id, details: { type: job.type }, ipHash });
  return { job: { id: job.id, type: job.type, status: job.status } };
});
