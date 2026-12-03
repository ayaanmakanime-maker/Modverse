# Threat model

A working model of what ModVerse protects, from whom, and where the controls sit. Reviewed with each security
milestone (`docs/SECURITY_AUDIT.md` lists findings and tests). It is not a substitute for an independent assessment.

## Assets

| Asset | Why it matters |
|---|---|
| Customer accounts and sessions | Account takeover exposes orders, addresses, body data |
| Body measurements, fittings, camera-derived estimates | Personal data; camera frames never leave the browser, estimates are stored only with consent |
| Addresses and phone numbers | Personal data shared with logistics partners on a need-to-know basis |
| Orders, prices, payments | Money; order state must follow verified payment events only |
| Customer designs and uploads | Customers' intellectual property; visible to manufacturers only for assigned jobs |
| Integration credentials (payment, courier, AI) | Encrypted at rest (AES-256-GCM); misuse costs money or leaks data |
| Admin and staff roles | Full control of catalogue, pricing, orders, partners and integrations |
| Audit log | Evidence; IPs stored only as salted hashes |

## Actors

* **Anonymous visitor** — browses, signs up, signs in; may automate requests.
* **Customer** (incl. guest accounts) — owns their records only.
* **Partner member** (manufacturer / logistics) — sees only jobs or shipments assigned to their approved organisation.
* **Staff** — operations (orders, production, shipments, reviews); no configuration, users, money settings.
* **Admin** — configuration, integrations, pricing, discounts, users, settlements.
* **External services** — Razorpay, Shiprocket, AI providers: talk to ModVerse through signed webhooks or server-side calls.
* **Attacker** — any of the above acting maliciously, or someone with a stolen cookie or credential.

## Trust boundaries and controls

| Boundary | Threats | Controls |
|---|---|---|
| Browser → reverse proxy → app | Spoofed client IP, TLS stripping | TLS at the proxy; client IP only via `TRUSTED_PROXY_HOPS`/`TRUSTED_CLIENT_IP_HEADER`; Secure cookies; production refuses insecure cookies |
| Browser → API (state-changing) | CSRF, brute force, credential stuffing, oversized bodies | Origin/Referer check + SameSite=Lax; Argon2id; per-IP and per-e-mail limits in Redis shared by all instances; streaming body limits |
| Session layer | Fixation, theft, stale privilege | 256-bit random tokens, stored as SHA-256; rotation on every sign-in; revoke on password change, role change, disable; HttpOnly cookie |
| Customer ↔ customer | Horizontal access (IDOR) | Every query filtered by the caller's id in the services; HTTP tests for each record type |
| Customer → staff/admin | Vertical escalation, mass assignment | Role checked per request from the database; endpoint policy test; profile schema has no role field (tested) |
| Partner org ↔ partner org | Cross-tenant access | Queries scoped to the caller's approved organisation; logistics never see designs or prices (service tests) |
| Uploads | Malicious files, stored XSS via SVG, decompression bombs | Magic-byte type detection, SVG sanitiser, size limits enforced while streaming; served with `nosniff` and a restrictive CSP for library SVGs. No malware scanning yet |
| Webhooks | Forged payment or tracking events, replay | HMAC-SHA256 (Razorpay) / shared token (Shiprocket); size limits. Event-id idempotency and amount checks: payments phase |
| App → database | Injection, data loss | Drizzle parameterised queries; reversible migrations; managed PostgreSQL with backups in production |
| App → integrations | Key leakage, unexpected cost | Keys encrypted at rest, never sent to the browser; providers inactive until an admin tests and enables them; live payments need explicit approval |
| Configuration | Unsafe defaults in production | Start-up validation in strict modes (`src/lib/config/env.ts`) |

## Out of scope / accepted for now

* Denial of service beyond rate limits (needs an edge service such as a CDN/WAF).
* Compromise of the hosting account or the database provider.
* Client-side malware on the customer's device.
* Nonce-based CSP, upload malware scanning, an independent penetration test — tracked in `docs/SECURITY_AUDIT.md`.
