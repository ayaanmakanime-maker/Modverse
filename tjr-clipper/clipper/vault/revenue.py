"""Earnings: estimates kept apart from money actually confirmed or received.

Estimate per published post = min(max_payout, views / 1000 * rate), counted only once the post
passes the minimum-view bar and only for submitted or approved entries (never rejected ones). The
terms are the ones read from the campaign's rules page on the last check, else its campaign file
(never hard-coded). It is an upper bound: campaigns pay on *eligible* views (qualifying countries,
approved clip), which only Content Rewards knows. Confirmed amounts are what you enter from
Content Rewards; payments are what actually arrived. No number here is invented: with no
analytics yet, views and estimates stay empty.
"""
from __future__ import annotations

from .. import campaigns as campaigns_mod


def _terms(db, cid: str) -> tuple[dict, str]:
    snap = (db.get("campaign" if cid == "tjr" else f"campaign:{cid}") or {}).get("terms") or {}
    try:
        file_terms = campaigns_mod.get(cid).get("payout") or {}
    except campaigns_mod.CampaignError:
        file_terms = {}
    out = {k: snap.get(k) if snap.get(k) is not None else file_terms.get(k)
           for k in ("rate_per_1k_usd", "min_views", "max_payout_usd", "min_payout_usd")}
    src = "campaign page, last check" if any(snap.get(k) is not None for k in out) else "campaign file"
    return out, src


def estimate(terms: dict, views: int | None) -> float | None:
    rate = terms.get("rate_per_1k_usd")
    if rate is None or views is None:
        return None
    if terms.get("min_views") and views < terms["min_views"]:
        return 0.0
    est = views / 1000 * rate
    if terms.get("max_payout_usd"):
        est = min(est, terms["max_payout_usd"])
    return est


def summary(db, cfg: dict) -> dict:
    v = cfg.get("vault") or {}
    inr = v.get("inr_per_usd")
    fee_pct = v.get("payout_fee_pct")
    posts = db.q("""SELECT p.id, p.platform, p.url, p.account_key, c.headline, COALESCE(c.campaign_id,'tjr') campaign_id,
                    s.state AS sub_state, s.confirmed_usd, s.eligible_views,
                    (SELECT views FROM metrics m WHERE m.post_id=p.id ORDER BY m.taken_at DESC LIMIT 1) AS views
                    FROM posts p JOIN clips c ON c.id=p.clip_id LEFT JOIN submissions s ON s.post_id=p.id
                    WHERE p.state='published'""")
    terms_cache: dict[str, tuple] = {}
    by: dict[str, dict] = {}
    est_total = 0.0
    rows = []
    for p in posts:
        cid = p["campaign_id"]
        if cid not in terms_cache:
            terms_cache[cid] = _terms(db, cid)
        terms = terms_cache[cid][0]
        views = p.get("eligible_views") if p.get("eligible_views") is not None else p.get("views")
        est = estimate(terms, views) if p.get("sub_state") in ("submitted", "approved") else None
        if est is not None:
            est_total += est
        b = by.setdefault(cid, {"posts": 0, "views": 0, "views_known": 0, "estimated_usd": 0.0, "confirmed_usd": 0.0,
                                "submissions": {}})
        b["posts"] += 1
        if views is not None:
            b["views"] += views
            b["views_known"] += 1
        b["estimated_usd"] += est or 0.0
        b["confirmed_usd"] += p.get("confirmed_usd") or 0.0
        rows.append({**p, "estimate_usd": None if est is None else round(est, 2),
                     "min_views": terms.get("min_views"),
                     "min_views_progress": (round(min(1.0, views / terms["min_views"]), 3)
                                            if views is not None and terms.get("min_views") else None)})
    for r in db.q("""SELECT COALESCE(c.campaign_id,'tjr') cid, s.state, COUNT(*) n FROM submissions s
                     JOIN posts p ON p.id=s.post_id JOIN clips c ON c.id=p.clip_id GROUP BY 1, 2"""):
        by.setdefault(r["cid"], {"posts": 0, "views": 0, "views_known": 0, "estimated_usd": 0.0, "confirmed_usd": 0.0,
                                 "submissions": {}})["submissions"][r["state"]] = r["n"]
    for cid, b in by.items():
        terms, src = terms_cache.get(cid) or _terms(db, cid)
        try:
            camp = campaigns_mod.get(cid)
        except campaigns_mod.CampaignError:
            camp = {}
        bud = camp.get("budget") or {}
        b.update(estimated_usd=round(b["estimated_usd"], 2), confirmed_usd=round(b["confirmed_usd"], 2),
                 views=b["views"] if b["views_known"] else None, terms=terms, terms_source=src,
                 name=camp.get("name") or cid,
                 min_payout={"min_payout_usd": terms.get("min_payout_usd"),
                             "progress_estimated": (round(min(1.0, b["estimated_usd"] / terms["min_payout_usd"]), 3)
                                                    if terms.get("min_payout_usd") else None),
                             "progress_confirmed": (round(min(1.0, b["confirmed_usd"] / terms["min_payout_usd"]), 3)
                                                    if terms.get("min_payout_usd") else None)},
                 budget={"total_usd": bud.get("total_usd"), "remaining_usd": bud.get("remaining_usd"),
                         "as_of": bud.get("as_of")})
    tjr_terms, tjr_src = terms_cache.get("tjr") or _terms(db, "tjr")
    subs = {r["state"]: r["n"] for r in db.q("SELECT state, COUNT(*) n FROM submissions GROUP BY state")}
    confirmed = (db.one("SELECT SUM(confirmed_usd) t FROM submissions") or {}).get("t") or 0.0
    paid = db.one("SELECT SUM(amount_usd) a, SUM(fees_usd) f FROM payments") or {}
    fees_est = est_total * fee_pct / 100 if fee_pct is not None else None
    return {
        "terms": {"rate_per_1k_usd": tjr_terms.get("rate_per_1k_usd"), "min_views": tjr_terms.get("min_views"),
                  "max_payout_usd": tjr_terms.get("max_payout_usd"), "source": tjr_src,
                  "checked": (db.get("campaign") or {}).get("checked")},
        "submissions": {"total": sum(subs.values()), **subs},
        "estimated_gross_usd": round(est_total, 2),
        "estimated_fees_usd": None if fees_est is None else round(fees_est, 2),
        "estimated_net_usd": None if fees_est is None else round(est_total - fees_est, 2),
        "confirmed_usd": round(confirmed, 2),
        "received_usd": round(paid.get("a") or 0.0, 2), "received_fees_usd": round(paid.get("f") or 0.0, 2),
        "inr_per_usd": inr, "inr_rate_note": v.get("inr_rate_note"),
        "posts": rows,
        "by_campaign": by,
        "note": "Estimates assume every view is eligible; campaigns pay only eligible views after approval. "
                "Rejected submissions count as zero.",
    }
