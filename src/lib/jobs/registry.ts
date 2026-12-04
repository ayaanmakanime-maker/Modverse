/** Job type → handler. Handlers must be idempotent (a job can run again after a worker crash). */
import type { Job } from "./queue";

export interface JobDefinition {
  handler: (payload: unknown, job: Job) => Promise<unknown>;
  /** The run is abandoned (and retried) after this long. */
  timeoutMs: number;
}

const g = globalThis as unknown as { __mvJobs?: Map<string, JobDefinition> };
const registry: Map<string, JobDefinition> = (g.__mvJobs ??= new Map());

export function defineJob<P>(type: string, handler: (payload: P, job: Job) => Promise<unknown>, opts: { timeoutMs?: number } = {}) {
  registry.set(type, { handler: handler as JobDefinition["handler"], timeoutMs: opts.timeoutMs ?? 60_000 });
}

export const jobDefinition = (type: string) => registry.get(type);
export const jobTypes = () => [...registry.keys()];
