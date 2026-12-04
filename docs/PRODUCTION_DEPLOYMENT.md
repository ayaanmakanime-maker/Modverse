# Production deployment

How to run ModVerse for real customers, and what has and has not been verified. Nothing here has been deployed
publicly; no cloud resources were created.

## Architecture

```
            ┌──────────── TLS reverse proxy (Caddy / nginx / load balancer) ────────────┐
 browsers → │  appends the client address to X-Forwarded-For  → TRUSTED_PROXY_HOPS=1     │
            └───────────────┬─────────────────────────────────────────────────────────────┘
                            │
          ┌─────────────────┴─────────────────┐            ┌───────────────────────────┐
          │ web (npm start) × N               │            │ worker (npm run worker) ≥1 │
          │ Next.js; MODVERSE_ENV=production  │            │ e-mail, courier sync,      │
          └───────┬───────────────┬───────────┘            │ housekeeping               │
                  │               │                        └──────┬──────────┬─────────┘
            PostgreSQL 16      Redis 7  ◄─────────────────────────┘          │
       (data + job queue)  (rate limits)                         shared /data volume (uploads)
```

* **PostgreSQL** holds all data and the job queue (`jobs` table). The embedded PGlite database is for development
  and tests only; production refuses to start without `DATABASE_URL`.
* **Redis** holds rate-limit counters shared by every web instance. If it becomes unreachable the limiter falls back
  to per-instance memory and logs it; `/api/ready` reports Redis as down (503) so a load balancer can react.
* **Worker**: runs queued jobs with retries and a dead letter (Admin → Background jobs). Any number of workers can
  run; they coordinate through `FOR UPDATE SKIP LOCKED` and leases. Web processes then only enqueue
  (`MODVERSE_EMBEDDED_WORKER=false`, the default in production).
* **Uploads** are files under `MODVERSE_DATA_DIR` (`/data` in the image). Web and worker must share it. A single host
  with a volume works; several hosts need a shared file system — object storage is **not implemented**.

## Required settings

The server exits at start-up, listing every problem, unless these hold (`src/lib/config/env.ts`):

| Setting | Requirement |
|---|---|
| `MODVERSE_ENV` | `production` (or `staging`, equally strict) |
| `DATABASE_URL` | `postgres://…` — external PostgreSQL |
| `MODVERSE_SECRET_KEY` | 32 random bytes, base64 (`openssl rand -base64 32`). Encrypts integration credentials; keep it in a secret store and back it up — losing it makes stored credentials unreadable |
| `MODVERSE_IP_SALT` | random, ≥ 16 characters (`openssl rand -hex 16`) |
| `REDIS_URL` | `redis://…` or `rediss://…` |
| `TRUSTED_PROXY_HOPS` or `TRUSTED_CLIENT_IP_HEADER` | number of proxies appending to `X-Forwarded-For` (1 for one Caddy/nginx/ALB), or a header the edge always overwrites (`cf-connecting-ip`) |
| `MODVERSE_PUBLIC_URL` | `https://…` |
| `MODVERSE_DEMO_ACCOUNTS` | `false` |
| not set | `MODVERSE_DISABLE_RATE_LIMIT=true`, `MODVERSE_INSECURE_COOKIES=true`, `MODVERSE_DB=memory` |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | for the first start only (creates the admin if missing; ≥ 14 characters). Remove `ADMIN_PASSWORD` afterwards |

Warnings (not fatal): guest mode on (`MODVERSE_GUEST_MODE`), live payments not approved (`MODVERSE_LIVE_PAYMENTS`).

## Run with Docker Compose (single host)

```bash
cat > .env <<EOF          # never commit this file
POSTGRES_PASSWORD=$(openssl rand -hex 24)
MODVERSE_SECRET_KEY=$(openssl rand -base64 32)
MODVERSE_IP_SALT=$(openssl rand -hex 16)
MODVERSE_DOMAIN=shop.example.in
MODVERSE_PUBLIC_URL=https://shop.example.in
ADMIN_EMAIL=ops@example.in
ADMIN_PASSWORD=$(openssl rand -base64 18)
EOF
docker compose up -d --build
docker compose logs -f app worker
```

`docker-compose.yml` runs the proxy (Caddy, automatic HTTPS for a real domain), the web app, one worker, PostgreSQL
and Redis, with volumes for the database, uploads and certificates. Where Docker Hub rate-limits pulls, set
`NODE_IMAGE`, `POSTGRES_IMAGE`, `REDIS_IMAGE`, `CADDY_IMAGE` to a mirror (e.g. `mirror.gcr.io/library/postgres:16-alpine`).

## Database migrations

* Migrations in `drizzle/` apply automatically when a web or worker process first connects. To run them as a separate
  release step instead, set `MODVERSE_AUTO_MIGRATE=false` on the app and run `npm run db:migrate` before rolling out.
* **Rollback:** `npm run db:rollback -- --yes` reverses the latest migration with its script in `drizzle/down/`
  (V4 migrations onwards; older ones require restoring a backup). Take a backup and stop the app and worker first.
  See `drizzle/down/README.md`.

## Health and readiness

* `GET /api/health` — liveness (the process answers).
* `GET /api/ready` — 200 when PostgreSQL (and Redis) answer, otherwise 503; also reports the job queue (`due`,
  `dead`, `oldestDueAgeSec`). No data or configuration values. The image's `HEALTHCHECK` uses it.
* Alert on: `/api/ready` 503, `queue.dead > 0`, `queue.oldestDueAgeSec > 600` (worker not running or overloaded).

## Backups

Not set up (no deployment exists). Before launch: automated daily PostgreSQL backups with point-in-time recovery
(managed PostgreSQL provides this), a backup of the uploads volume, the secret key stored separately, and a restore
drill. Tracked in `docs/LAUNCH_CHECKLIST.md`.

## Verification status

| Item | Status | Evidence |
|---|---|---|
| Strict start-up refuses an unsafe configuration | Implemented and verified | `next start` with `MODVERSE_ENV=production` and no settings exits 1 listing 7 problems |
| Production mode on PostgreSQL 16 + Redis 7 | Implemented and locally tested | local PostgreSQL 16 + redis-server: `/api/ready` 200 with both; rate limit shared in Redis; integration suite 42/42 on PostgreSQL |
| Job queue survives a killed worker | Implemented and locally tested | `tests/integration/jobs.test.ts` restart drill on PostgreSQL (SIGKILL mid-job, finished by a new worker) |
| Migration rollback | Implemented and locally tested | `db:migrate` → `db:rollback` → `db:migrate` on PostgreSQL 16 |
| Docker image builds and the compose stack runs | Implemented and locally tested | image built (`next build` inside the container) and `docker compose up` run in a sandbox with throwaway secrets: app, worker, PostgreSQL 16, Redis 7 and Caddy all up, app health check `healthy`, `/api/ready` 200 with database + Redis through the TLS proxy, worker ran the scheduled jobs, 12 login attempts with forged `X-Forwarded-For` → 10 × 401 then 429. Not run on a cloud host. Building behind a corporate or sandbox proxy needs that proxy's CA passed to the build (the stock `Dockerfile` assumes direct registry access) |
| CI (`.github/workflows/ci.yml`) | Written | runs on GitHub-hosted runners; results visible on the repository's Actions tab |
| Object storage for uploads, CDN, monitoring/alerting, e-mail domain, backups | Not implemented | — |
