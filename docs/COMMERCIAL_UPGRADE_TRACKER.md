# ModVerse V4 — commercial readiness tracker

Branch: `commercial-readiness-v4` (from `02d1390`). Each phase lists its acceptance criteria and status. A phase is
**Done** only when every criterion is met and verified by the named check; otherwise it is **In progress**,
**Not started**, or blocked (**Awaiting credentials / physical validation / business or legal approval**).

Status vocabulary for features (used here and in `docs/COMMERCIAL_READINESS.md`): Implemented and verified ·
Implemented and locally tested · Experimental · Awaiting credentials · Awaiting physical validation · Awaiting legal
or business approval · Not implemented.

## Baseline (before V4 changes, commit `02d1390`)

| Check | Result |
|---|---|
| `npm run lint` | clean |
| `npm run typecheck` | clean |
| Vitest | 262 / 262 (38 files) |
| Playwright (desktop + phone, production build) | 58 / 58 at `cafef80`; 8 / 8 targeted after `02d1390` |
| `npm run build` | passes |
| API handlers | 177 in 118 route files |

## Requirement conflict noted

The V4 brief asks for a public storefront that browses without an account; an earlier brief asked for sign-in at the
start (the login gate, default on). V4 is the newer instruction: the storefront phase makes catalogue and product
pages public; the gate stays configurable (`MODVERSE_LOGIN_GATE`).

## Phases

### 1 · Baseline and audit — Done
* [x] Baseline checks recorded (table above).
* [x] Endpoint inventory generated from the code (`docs/SECURITY_AUDIT.md`, `npm run security:endpoints`).

### 2 · Security — In progress
* [x] Client IP only from a trusted proxy configuration (`TRUSTED_PROXY_HOPS` / `TRUSTED_CLIENT_IP_HEADER`); spoofed entries ignored — unit tests; checked on a production start (12 spoofed attempts → one bucket, 429 after 10).
* [x] Distributed rate limiter (Redis, atomic Lua sliding window) with memory fallback; all callers async — tested against a real redis-server (shared across connections, 40 concurrent hits → 10 allowed, expiry, fallback).
* [x] Streaming body limits for JSON, multipart uploads and webhooks — unit tests (chunked, lying length) + HTTP 413.
* [x] Session rotation on every sign-in; sessions end on role change or disable — HTTP tests.
* [x] Production start-up validation (`MODVERSE_ENV=production|staging` exits with a list of problems) — unit tests + real `next start` (exit 1 without config; ready on PostgreSQL + Redis with config).
* [x] Endpoint policy test over all handlers + HTTP tests for unauthenticated, horizontal, vertical access, mass assignment.
* [x] Cross-organisation partner isolation — existing service tests (`tests/integration/partners.test.ts`).
* [x] Credential exposure reviewed: history scanned for key patterns (none); rotation of the key shared in chat recorded as an owner action.
* [ ] Nonce-based CSP (remove `'unsafe-inline'` scripts).
* [ ] Upload malware scanning — Not implemented.
* [ ] Independent penetration test — Awaiting business approval.

### 3 · Production database and infrastructure — In progress
* [x] External PostgreSQL mandatory in production; PGlite kept for development and tests.
* [x] Integration suite passes on real PostgreSQL 16 (42 / 42) as well as PGlite.
* [x] Readiness probe `/api/ready` (database, Redis).
* [x] Durable job queue on PostgreSQL (`jobs` table, `FOR UPDATE SKIP LOCKED` claims, leases, exponential backoff with jitter, dead letter, idempotency keys, schedule slots) + worker (`npm run worker`) + Admin → Background jobs (retry / cancel). E-mail now goes through it. 13 integration tests incl. a worker killed mid-job and finished by a new worker on PostgreSQL 16.
* [x] Reversible migrations: `drizzle/down/<tag>.sql` + `npm run db:rollback` (V4 migrations onward; migrate → rollback → migrate verified on PostgreSQL 16).
* [x] Dockerfile + compose (app, worker, PostgreSQL, Redis, Caddy proxy) written; CI workflow written (runs on GitHub's runners — not yet seen to run).
* [x] Docker image built and compose stack (app, worker, PostgreSQL 16, Redis 7, Caddy) run end to end in a sandbox: healthy, `/api/ready` 200 through the proxy, worker running scheduled jobs, forged `X-Forwarded-For` does not evade the login rate limit. Building the image exposed a real defect (`pg` bundled for the Edge runtime via `instrumentation.ts`), fixed in `15bcd23`. HSTS added to the Caddyfile for real domains.
* [ ] Shared storage for uploads (object storage or volume).
* [ ] Backups and restore drill — Awaiting deployment.

### 4 · Payments and commerce integrity — Not started
* [ ] Webhook idempotency (event id), amount/currency check, order state from verified events only.
* [ ] Live keys refused unless `MODVERSE_LIVE_PAYMENTS=approved`.
* [ ] Idempotent checkout (no duplicate orders on retry).
* [ ] Razorpay against the real test API — Awaiting credentials.

### 5 · Premium storefront — Not started
### 6 · Garment rendering and physics — Not started
### 7 · Human Studio and fit accuracy — In progress
* [x] `sizeFits()` returns an explicit verdict (`fits` / `above-range` / `below-range`) with the shortfall per measurement instead of the largest size; Human Studio, garment size advice, account page and Muse use it (unit tests with measured inputs).
* [ ] Fit accuracy against real garments and real bodies — Awaiting physical validation.
### 8 · Virtual try-on — Not started
### 9 · Manufacturing approval gates — Not started
### 10 · Logistics and partners — Not started
### 11 · AI reliability — Not started
### 12 · Mobile and performance — Not started
### 13 · Growth features — Not started
### 14 · Regression testing — In progress (run at every milestone)
### 15 · Documentation and readiness assessment — In progress
* [x] `SECURITY_AUDIT.md`, `SECURITY_THREAT_MODEL.md`, this tracker.
* [ ] `COMMERCIAL_READINESS.md`, `PRODUCTION_DEPLOYMENT.md`, `3D_ENGINE_UPGRADE.md`, `CLOTH_SIMULATION_VALIDATION.md`, `HUMAN_STUDIO_VALIDATION.md`, `MANUFACTURING_READINESS.md`, `PAYMENT_INTEGRATION.md`, `LOGISTICS_INTEGRATION.md`, `PERFORMANCE_BENCHMARKS.md`, `TEST_REPORT.md`, `LAUNCH_CHECKLIST.md`, `OPERATING_COSTS.md`.

## Milestone log

| Commit | Milestone | Checks |
|---|---|---|
| 0737f39 | V4 security: trusted proxy IP, Redis rate limiter, streaming body limits, session rotation, production start-up checks, readiness probe, endpoint policy + access-control tests | lint, typecheck, build; Vitest 292 / 292 (40 files); integration 42 / 42 on PostgreSQL 16; Playwright authz + platform 10 / 10 |
| (this commit) | V4 durable job queue + worker + admin jobs page, migration rollback, Dockerfile / compose / Caddy, CI workflow, `PRODUCTION_DEPLOYMENT.md`, explicit out-of-range size verdict, instrumentation split so `next build` works with PostgreSQL code in start-up | lint, typecheck, `next build`; Vitest 307 passed / 1 skipped (41 files; the skipped one is the restart drill, which needs PostgreSQL); jobs 13 / 13 on PostgreSQL 16 |
| (next commit) | Docker stack verified end to end; HSTS for real domains in the Caddyfile | `docker compose up` smoke test as described in `PRODUCTION_DEPLOYMENT.md` |
