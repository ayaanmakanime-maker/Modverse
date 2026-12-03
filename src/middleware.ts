import { NextResponse, type NextRequest } from "next/server";
import { gateMode, gateRedirect } from "@/lib/auth/gate";

/**
 * CSRF defence for the JSON API: every state-changing request must come from
 * this origin (Origin/Referer check) in addition to SameSite=Lax session
 * cookies. Payment-provider webhooks are exempt and verified by signature.
 */
const SAFE = new Set(["GET", "HEAD", "OPTIONS"]);

export function middleware(req: NextRequest) {
  const { pathname, search } = req.nextUrl;
  if (!pathname.startsWith("/api/")) {
    // sign in first: pages are for signed-in customers and guests
    const to = gateRedirect(pathname, search, !!req.cookies.get("mv_session")?.value, gateMode(process.env.MODVERSE_LOGIN_GATE), req.headers.get("x-mv-gate") === "on");
    return to ? NextResponse.redirect(new URL(to, req.url)) : NextResponse.next();
  }
  if (SAFE.has(req.method) || req.nextUrl.pathname.startsWith("/api/webhooks/")) return NextResponse.next();
  // X-Forwarded-Host is believed only behind a configured proxy (as for the client IP, src/lib/security/request.ts)
  const behindProxy = Number(process.env.TRUSTED_PROXY_HOPS ?? 0) >= 1 || process.env.TRUST_PROXY === "true" || !!process.env.TRUSTED_CLIENT_IP_HEADER;
  const host = (behindProxy && req.headers.get("x-forwarded-host")) || req.headers.get("host");
  const origin = req.headers.get("origin") ?? req.headers.get("referer");
  const allowed = (process.env.MODVERSE_ALLOWED_ORIGINS ?? "").split(",").map((s) => s.trim()).filter(Boolean);
  let ok = false;
  if (origin && host) {
    try {
      const u = new URL(origin);
      ok = u.host === host || allowed.includes(u.origin);
    } catch {
      ok = false;
    }
  }
  if (!ok) return NextResponse.json({ error: { code: "csrf_blocked", message: "Cross-site request blocked" } }, { status: 403 });
  return NextResponse.next();
}

export const config = { matcher: ["/api/:path*", "/((?!_next/|.*\\..*).*)"] };
