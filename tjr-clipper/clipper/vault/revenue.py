"""Earnings: estimates kept apart from money actually confirmed or received.

Estimate per published post = min(max_payout, views / 1000 * rate), counted only once the post
passes the minimum-view bar, using the terms read from the campaign page on the last check (never
hard-coded). It is an upper bound: the campaign pays on *eligible* views (qualifying countries,
approved clip), which only Content Rewards knows. Confirmed amounts are what you enter from
Content Rewards; payments are what actually arrived.
"""
from __future__ import annotations


def summary(db, cfg: dict) -> dict:
    terms = (db.get("campaign") or {}).get("terms") or {}
    rate, min_views, cap = terms.get("rate_per_1k_usd"), terms.get("min_views"), terms.get("max_payout_usd")
    v = cfg.get("vault") or {}
    inr = v.get("inr_per_usd")
    fee_pct = v.get("payout_fee_pct")
    posts = db.q("""SELECT p.id, p.platform, p.url, c.headline, s.state AS sub_state, s.confirmed_usd, s.eligible_views,
                    (SELECT views FROM metrics m WHERE m.post_id=p.id ORDER BY m.taken_at DESC LIMIT 1) AS views
                    FROM posts p JOIN clips c ON c.id=p.clip_id LEFT JOIN submissions s ON s.post_id=p.id
                    WHERE p.state='published'""")
    est_total = 0.0
    rows = []
    for p in posts:
        views = p.get("eligible_views") if p.get("eligible_views") is not None else p.get("views")
        est = None
        if rate and views is not None and p.get("sub_state") in ("submitted", "approved"):
            est = 0.0 if (min_views and views < min_views) else views / 1000 * rate
            if cap:
                est = min(est, cap)
            est_total += est
        rows.append({**p, "estimate_usd": None if est is None else round(est, 2)})
    subs = {r["state"]: r["n"] for r in db.q("SELECT state, COUNT(*) n FROM submissions GROUP BY state")}
    confirmed = (db.one("SELECT SUM(confirmed_usd) t FROM submissions") or {}).get("t") or 0.0
    paid = db.one("SELECT SUM(amount_usd) a, SUM(fees_usd) f FROM payments") or {}
    fees_est = est_total * fee_pct / 100 if fee_pct is not None else None
    return {
        "terms": {"rate_per_1k_usd": rate, "min_views": min_views, "max_payout_usd": cap,
                  "source": "campaign page, last check", "checked": (db.get("campaign") or {}).get("checked")},
        "submissions": {"total": sum(subs.values()), **subs},
        "estimated_gross_usd": round(est_total, 2),
        "estimated_fees_usd": None if fees_est is None else round(fees_est, 2),
        "estimated_net_usd": None if fees_est is None else round(est_total - fees_est, 2),
        "confirmed_usd": round(confirmed, 2),
        "received_usd": round(paid.get("a") or 0.0, 2), "received_fees_usd": round(paid.get("f") or 0.0, 2),
        "inr_per_usd": inr, "inr_rate_note": v.get("inr_rate_note"),
        "posts": rows,
        "note": "Estimates assume every view is eligible; the campaign pays only eligible views after approval.",
    }
