# Security audit (V4)

Scope: the ModVerse web application in this repository (Next.js API routes, server services, database access,
uploads, webhooks, configuration). Status as of the `commercial-readiness-v4` branch. This is an engineering audit by
the development team with automated tests; **it is not an independent penetration test**, and passing tests do not
make the application "secure". An external assessment is required before handling real customer payments
(see `docs/LAUNCH_CHECKLIST.md`).

Threats and trust boundaries: `docs/SECURITY_THREAT_MODEL.md`. Earlier controls: `docs/SECURITY.md`.

## Findings fixed in V4

| # | Finding | Severity | Fix | Verified by |
|---|---|---|---|---|
| 1 | **Spoofable client IP.** `clientIp()` fell back to the first `X-Forwarded-For` value even without a trusted proxy, so any client could choose its own IP and get a fresh rate-limit bucket per request (login brute force, registration spam) and write false IPs into the audit log. | High | Forwarded headers are read only with a trusted-proxy configuration: `TRUSTED_PROXY_HOPS` (client = Nth address from the right, so client-supplied entries are ignored) or `TRUSTED_CLIENT_IP_HEADER`. Without one, all requests share the `direct` bucket; production refuses to start without one. Values that are not IP addresses are rejected. | `tests/unit/security-v4.test.ts` (client IP) |
| 2 | **In-process rate limiter.** Counters lived in a `Map` per Node process: limits multiplied with every instance and reset on restart. | High (multi-instance) | Pluggable sliding-window limiter. Redis store (`REDIS_URL`): one sorted set per key, trimmed/counted/added atomically in a Lua script, shared by all instances. Memory store for development and as a logged fallback while Redis is down. Production requires `REDIS_URL`. | Real `redis-server` in `tests/unit/security-v4.test.ts`: shared counter across two connections, 40 concurrent hits → exactly 10 allowed, window expiry, fallback |
| 3 | **Body-size limit bypass.** JSON bodies were limited only by `Content-Length`; a chunked request (no length) or a false length was read in full. Multipart uploads and webhooks were read in full before their size check. | Medium (memory exhaustion) | `readLimited()` counts bytes while streaming and cancels at the limit; used for JSON (`ctx.body`, 2 MB), multipart (`ctx.form(max)`, all five upload routes) and both webhooks. | Unit tests (chunked, lying length, declared length); `tests/e2e/authz.spec.ts` (413 over HTTP) |
| 4 | **Session not rotated on sign-in.** Signing in while carrying another session cookie (guest, another account, stale) left that session valid. | Medium | `createSession()` deletes the session the browser carried before issuing a new one (register, login, guest, OAuth, password change). | `tests/e2e/authz.spec.ts` ("sign-in rotates the session") |
| 5 | **Role change kept sessions.** Changing a user's role left their sessions open (roles are re-read per request, so this mattered mainly for demotions recorded in session-bound state). | Low | A role change or disable ends all of that user's sessions. | `tests/e2e/authz.spec.ts` (staff test: old cookie → 401) |
| 6 | **Unsafe production defaults accepted silently.** A production build ran with PGlite, an auto-generated encryption key on local disk, the public default IP salt, demo accounts, disabled rate limits or insecure cookies. | High | `src/lib/config/env.ts` + `src/instrumentation.ts`: with `MODVERSE_ENV=production` or `staging` the server exits at start-up listing each problem (external PostgreSQL, 32-byte key, salt, Redis, trusted proxy, demo accounts off, no rate-limit bypass, secure cookies, https public URL/origins, admin password length). A production build without `MODVERSE_ENV` (local use) only warns. The encryption module also refuses to auto-generate a key in strict modes. | `tests/unit/security-v4.test.ts` (start-up checks) |
| 7 | **No readiness probe.** `/api/health` always answered 200. | Low (operations) | `/api/ready`: 200 only when the database (and Redis, where configured) answer; dependency status only. | `tests/e2e/platform.spec.ts` |
| 8 | **Forwarded host trusted without a proxy.** The cross-site write check compared the Origin with `X-Forwarded-Host` whenever present. Browsers cannot set it cross-site without a CORS preflight (which fails), so this was not exploitable from a browser, but it was inconsistent with the proxy model. | Low | `X-Forwarded-Host` is used only with a trusted-proxy configuration; otherwise `Host`. | `tests/e2e/platform.spec.ts` (cross-site write refused) |

## Access-control verification

* **Policy test** (`tests/unit/endpoint-policy.test.ts`) reads every handler from the source and fails when: a public
  or unwrapped handler is not in the reviewed list (with its reason); a public write has no rate limit; an `/api/admin`
  handler is reachable below staff; configuration, money, audit or AI-provider admin handlers are reachable below admin;
  an owner-scoped area (account, cart, orders, designs, uploads, partner…) is public; or the table below differs from
  the code.
* **HTTP tests** (`tests/e2e/authz.spec.ts`, production build): unauthenticated → 401 on private endpoints; customer B
  against customer A's design, versions, tech pack, address, measurements, upload, cart line and order (read, change,
  delete, cancel, pay, reorder) → 403/404, A's records unchanged and absent from B's lists; customer → every admin read
  and the sensitive admin writes (self-promotion, integration credentials, settings, pricing, order status, discounts)
  → 403; profile mass-assignment cannot set role or verification; staff → operations yes, configuration/users no;
  non-partners → nothing from the partner portal.
* **Cross-organisation isolation** for manufacturers and logistics partners is tested at the service layer
  (`tests/integration/partners.test.ts`: jobs, shipments, payouts, designs/prices hidden from logistics, suspension).

## Open items (not fixed, tracked)

| Item | Risk | Status |
|---|---|---|
| Credential shared during development: an integration API key (Meta Muse) was pasted into a development chat. It is not in the repository or its history (checked), but it must be treated as exposed. | High until rotated | **Owner action required:** revoke it in the provider console and enter a new key only through Admin → Integrations. Not reproduced here. |
| CSP allows `'unsafe-inline'` scripts (Next.js inline bootstrap, Razorpay/Puter widgets). | Medium (XSS impact) | Nonce-based CSP not implemented yet. |
| Registration answers "email taken" (account enumeration), rate limited. | Low | Accepted trade-off for usability; revisit with e-mail-first sign-up. |
| Uploads stored on the local filesystem (`MODVERSE_DATA_DIR`). | Medium (multi-instance, backups) | Needs a shared volume or object storage; see `docs/PRODUCTION_DEPLOYMENT.md`. |
| No malware scanning of uploads (type is checked by magic bytes, SVG sanitised, size limited). | Medium | Not implemented. |
| No independent penetration test, dependency audit triage (`npm audit` reports advisories in dev tooling) or bug-bounty. | — | Awaiting business approval. |

## Endpoint inventory

Generated from the route sources by `npm run security:endpoints`; `tests/unit/endpoint-policy.test.ts` fails if it is
out of date. "user" = signed-in; "staff"/"admin" = role at least; "raw" = outside the `route()` wrapper with its own
authentication (see the scope column). Ownership inside "user" endpoints is enforced by the services (every query is
filtered by the caller's id or organisation) and tested as described above.

<!-- endpoints:start -->
| Endpoint | Authentication | Rate limit | Access scope |
|---|---|---|---|
| `PATCH /api/account/addresses/[id]` | user | — | the signed-in user's own records |
| `DELETE /api/account/addresses/[id]` | user | — | the signed-in user's own records |
| `GET /api/account/addresses` | user | — | the signed-in user's own records |
| `POST /api/account/addresses` | user | — | the signed-in user's own records |
| `PATCH /api/account/avatars/[id]` | user | — | the signed-in user's own records |
| `DELETE /api/account/avatars/[id]` | user | — | the signed-in user's own records |
| `GET /api/account/avatars` | user | — | the signed-in user's own records |
| `POST /api/account/avatars` | user | — | the signed-in user's own records |
| `POST /api/account/claim` | user | claim (per user) | the signed-in user's own records |
| `GET /api/account/fit-feedback` | user | — | the signed-in user's own records |
| `POST /api/account/fit-feedback` | user | — | the signed-in user's own records |
| `GET /api/account/fittings/[id]` | user | — | the signed-in user's own records |
| `DELETE /api/account/fittings/[id]` | user | — | the signed-in user's own records |
| `GET /api/account/fittings` | user | — | the signed-in user's own records |
| `POST /api/account/fittings` | user | write (per user) | the signed-in user's own records |
| `GET /api/account/mailbox` | user | — | the signed-in user's own records |
| `PATCH /api/account/measurements/[id]` | user | — | the signed-in user's own records |
| `DELETE /api/account/measurements/[id]` | user | — | the signed-in user's own records |
| `GET /api/account/measurements` | user | — | the signed-in user's own records |
| `POST /api/account/measurements` | user | — | the signed-in user's own records |
| `POST /api/account/password` | user | change-password (per IP) | the signed-in user's own records |
| `GET /api/account` | user | — | the signed-in user's own records |
| `PATCH /api/account` | user | — | the signed-in user's own records |
| `DELETE /api/account` | user | delete-account (per IP) | the signed-in user's own records |
| `GET /api/account/wishlist` | user | — | the signed-in user's own records |
| `POST /api/account/wishlist` | user | — | the signed-in user's own records |
| `DELETE /api/account/wishlist` | user | — | the signed-in user's own records |
| `GET /api/admin/audit` | admin | — | admin only |
| `GET /api/admin/catalogue` | staff | — | staff and admin |
| `PATCH /api/admin/catalogue` | admin | — | admin only |
| `POST /api/admin/designs/[id]/review` | staff | — | staff and admin |
| `GET /api/admin/designs` | staff | — | staff and admin |
| `PATCH /api/admin/discounts/[id]` | admin | — | admin only |
| `DELETE /api/admin/discounts/[id]` | admin | — | admin only |
| `GET /api/admin/discounts` | admin | — | admin only |
| `POST /api/admin/discounts` | admin | — | admin only |
| `PATCH /api/admin/disputes/[id]` | staff | — | staff and admin |
| `GET /api/admin/disputes` | staff | — | staff and admin |
| `GET /api/admin/fit-validation` | staff | — | staff and admin |
| `GET /api/admin/garment-library` | staff | — | staff and admin |
| `PATCH /api/admin/garment-library` | admin | — | admin only |
| `GET /api/admin/graphics` | staff | — | staff and admin |
| `PATCH /api/admin/graphics` | admin | — | admin only |
| `PUT /api/admin/integrations/[id]` | admin | — | admin only |
| `POST /api/admin/integrations/[id]` | admin | integration-test (per IP) | admin only |
| `PATCH /api/admin/integrations/[id]` | admin | — | admin only |
| `DELETE /api/admin/integrations/[id]` | admin | — | admin only |
| `GET /api/admin/integrations` | admin | — | admin only |
| `POST /api/admin/jobs/[id]` | admin | — | admin only |
| `GET /api/admin/jobs` | admin | — | admin only |
| `PATCH /api/admin/library` | admin | — | admin only |
| `GET /api/admin/muse` | admin | — | admin only |
| `POST /api/admin/order-items/[id]/review` | staff | — | staff and admin |
| `GET /api/admin/orders/[id]/courier` | staff | — | staff and admin |
| `POST /api/admin/orders/[id]/courier` | admin | courier-book (per user) | admin only |
| `GET /api/admin/orders/[id]/fulfilment` | staff | — | staff and admin |
| `POST /api/admin/orders/[id]/fulfilment` | staff | — | staff and admin |
| `GET /api/admin/orders/[id]` | staff | — | staff and admin |
| `PATCH /api/admin/orders/[id]` | staff | — | staff and admin |
| `GET /api/admin/orders` | staff | — | staff and admin |
| `PATCH /api/admin/partners/[id]` | admin | — | admin only |
| `GET /api/admin/partners` | staff | — | staff and admin |
| `GET /api/admin/pricing` | admin | — | admin only |
| `PUT /api/admin/pricing` | admin | — | admin only |
| `DELETE /api/admin/pricing` | admin | — | admin only |
| `POST /api/admin/production/[id]` | staff | — | staff and admin |
| `GET /api/admin/production` | staff | — | staff and admin |
| `POST /api/admin/quotations/[id]` | admin | — | admin only |
| `GET /api/admin/settings` | admin | — | admin only |
| `PATCH /api/admin/settings` | admin | — | admin only |
| `PATCH /api/admin/settlements/[id]` | admin | — | admin only |
| `GET /api/admin/settlements` | staff | — | staff and admin |
| `PATCH /api/admin/shipments/[id]` | staff | — | staff and admin |
| `POST /api/admin/shipments/[id]/sync` | staff | courier-sync (per user) | staff and admin |
| `GET /api/admin/shipments` | staff | — | staff and admin |
| `GET /api/admin/stats` | staff | — | staff and admin |
| `PATCH /api/admin/users/[id]` | admin | — | admin only |
| `GET /api/admin/users` | staff | — | staff and admin |
| `GET /api/ai/capabilities` | public | — | anyone |
| `GET /api/ai/generate-image` | public | — | anyone |
| `POST /api/ai/generate-image` | user | gen-image (per user) | the signed-in user's own records |
| `GET /api/auth/guest` | public | — | anyone |
| `POST /api/auth/guest` | public | guest (per IP) | anyone |
| `POST /api/auth/login` | public | login (per IP) | anyone |
| `POST /api/auth/logout` | public | — | anyone |
| `GET /api/auth/me` | public | — | anyone |
| `GET /api/auth/oauth/google/callback` | raw | — | Google OAuth (state cookie) |
| `GET /api/auth/oauth/google` | raw | — | Google OAuth (state cookie) |
| `POST /api/auth/password-reset` | public | password-reset (per IP) | anyone |
| `POST /api/auth/register` | public | register (per IP) | anyone |
| `GET /api/auth/sessions` | user | — | the signed-in user's own records |
| `DELETE /api/auth/sessions` | user | — | the signed-in user's own records |
| `POST /api/auth/verify-email` | public | verify (per IP) | anyone |
| `PATCH /api/cart/[itemId]` | user | — | the signed-in user's own records |
| `DELETE /api/cart/[itemId]` | user | — | the signed-in user's own records |
| `POST /api/cart/discount` | user | discount (per user) | the signed-in user's own records |
| `DELETE /api/cart/discount` | user | — | the signed-in user's own records |
| `GET /api/cart` | user | — | the signed-in user's own records |
| `POST /api/cart` | user | — | the signed-in user's own records |
| `GET /api/catalogue` | public | — | anyone |
| `POST /api/checkout` | user | checkout (per user) | the signed-in user's own records |
| `POST /api/designs/[id]/duplicate` | user | — | the signed-in user's own records |
| `POST /api/designs/[id]/revert` | user | — | the signed-in user's own records |
| `POST /api/designs/[id]/review` | user | — | the signed-in user's own records |
| `GET /api/designs/[id]` | user | — | the signed-in user's own records |
| `PUT /api/designs/[id]` | user | write (per user) | the signed-in user's own records |
| `PATCH /api/designs/[id]` | user | — | the signed-in user's own records |
| `DELETE /api/designs/[id]` | user | — | the signed-in user's own records |
| `GET /api/designs/[id]/techpack` | user | techpack (per user) | the signed-in user's own records |
| `GET /api/designs/[id]/versions` | user | — | the signed-in user's own records |
| `GET /api/designs` | user | — | the signed-in user's own records |
| `POST /api/designs` | user | write (per user) | the signed-in user's own records |
| `GET /api/disputes` | user | — | the signed-in user's own records |
| `POST /api/disputes` | user | dispute (per user) | the signed-in user's own records |
| `GET /api/export/usdc` | public | — | anyone |
| `POST /api/export/usdc` | user | upload (per user) | the signed-in user's own records |
| `POST /api/fit-validation` | user | — | the signed-in user's own records |
| `GET /api/fit-validation` | user | — | the signed-in user's own records |
| `DELETE /api/fit-validation` | user | — | the signed-in user's own records |
| `GET /api/fonts` | user | — | the signed-in user's own records |
| `POST /api/fonts` | user | upload (per user) | the signed-in user's own records |
| `DELETE /api/fonts` | user | — | the signed-in user's own records |
| `GET /api/garment-designs/[id]` | user | — | the signed-in user's own records |
| `PUT /api/garment-designs/[id]` | user | write (per user) | the signed-in user's own records |
| `DELETE /api/garment-designs/[id]` | user | — | the signed-in user's own records |
| `GET /api/garment-designs` | user | — | the signed-in user's own records |
| `POST /api/garment-designs` | user | write (per user) | the signed-in user's own records |
| `GET /api/health` | raw | — | anyone (no data) |
| `GET /api/integrations/status` | public | — | anyone |
| `GET /api/library/compositions` | user | — | the signed-in user's own records |
| `POST /api/library/compositions` | user | — | the signed-in user's own records |
| `DELETE /api/library/compositions` | user | — | the signed-in user's own records |
| `GET /api/library/favorites` | user | — | the signed-in user's own records |
| `POST /api/library/favorites` | user | — | the signed-in user's own records |
| `DELETE /api/library/favorites` | user | — | the signed-in user's own records |
| `GET /api/library/recent` | user | — | the signed-in user's own records |
| `POST /api/library/recent` | user | — | the signed-in user's own records |
| `GET /api/library` | public | — | anyone |
| `GET /api/library/sources` | public | — | anyone |
| `POST /api/muse/compile` | public | muse (per IP) | anyone |
| `POST /api/muse/generations/[id]/cancel` | user | — | the signed-in user's own records |
| `POST /api/muse/generations/[id]/rerun` | user | muse-generate (per user) | the signed-in user's own records |
| `GET /api/muse/generations/[id]` | user | muse-status (per user) | the signed-in user's own records |
| `PATCH /api/muse/generations/[id]` | user | — | the signed-in user's own records |
| `DELETE /api/muse/generations/[id]` | user | — | the signed-in user's own records |
| `GET /api/muse/generations` | user | — | the signed-in user's own records |
| `POST /api/muse/generations` | user | muse-generate (per user) | the signed-in user's own records |
| `GET /api/muse/models` | user | — | the signed-in user's own records |
| `GET /api/muse/puter` | public | — | anyone |
| `POST /api/muse/puter` | public | muse (per IP) | anyone |
| `POST /api/muse` | public | muse (per IP) | anyone |
| `POST /api/orders/[id]/cancel` | user | — | the signed-in user's own records |
| `POST /api/orders/[id]/pay` | user | pay (per user) | the signed-in user's own records |
| `POST /api/orders/[id]/redesign` | user | write (per user) | the signed-in user's own records |
| `POST /api/orders/[id]/reorder` | user | write (per user) | the signed-in user's own records |
| `GET /api/orders/[id]` | user | — | the signed-in user's own records |
| `GET /api/orders` | user | — | the signed-in user's own records |
| `POST /api/partner/apply` | user | partner-apply (per user) | the signed-in user (application) |
| `POST /api/partner/jobs/[id]/photos` | user | upload (per user) | members of the caller's approved partner organisation |
| `GET /api/partner/jobs/[id]` | user | — | members of the caller's approved partner organisation |
| `POST /api/partner/jobs/[id]` | user | partner-write (per user) | members of the caller's approved partner organisation |
| `GET /api/partner/jobs/[id]/techpack` | user | techpack (per user) | members of the caller's approved partner organisation |
| `GET /api/partner/jobs` | user | — | members of the caller's approved partner organisation |
| `GET /api/partner/me` | user | — | members of the caller's approved partner organisation |
| `PATCH /api/partner/me` | user | partner-write (per user) | members of the caller's approved partner organisation |
| `GET /api/partner/members` | user | — | members of the caller's approved partner organisation |
| `POST /api/partner/members` | user | partner-member (per user) | members of the caller's approved partner organisation |
| `GET /api/partner/payouts` | user | — | members of the caller's approved partner organisation |
| `GET /api/partner/shipments/[id]/label` | user | — | members of the caller's approved partner organisation |
| `POST /api/partner/shipments/[id]/pod` | user | upload (per user) | members of the caller's approved partner organisation |
| `GET /api/partner/shipments/[id]` | user | — | members of the caller's approved partner organisation |
| `POST /api/partner/shipments/[id]` | user | partner-write (per user) | members of the caller's approved partner organisation |
| `GET /api/partner/shipments` | user | — | members of the caller's approved partner organisation |
| `GET /api/pricing/rules` | public | — | anyone |
| `GET /api/ready` | raw | — | anyone |
| `GET /api/uploads/[id]` | user | — | the signed-in user's own records |
| `GET /api/uploads` | user | — | the signed-in user's own records |
| `POST /api/uploads` | user | upload (per user) | the signed-in user's own records |
| `POST /api/validate` | public | validate (per IP) | anyone |
| `POST /api/webhooks/razorpay` | raw | — | Razorpay (HMAC-SHA256 signature) |
| `POST /api/webhooks/shiprocket` | raw | — | Shiprocket (shared token) |
<!-- endpoints:end -->
