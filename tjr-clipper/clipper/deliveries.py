"""Hand out the day's Reels one at a time (e.g. 7:25 PM, 11:25 PM, 2:25 AM IST).

    python -m clipper.deliveries next [--out DIR]   path + caption of the next Reel to send
    python -m clipper.deliveries mark REEL           record that REEL was sent to the user
    python -m clipper.deliveries status              what's waiting

The list lives in git (state/used.json: what was made; state/sent.json: what was handed out), so
it survives a fresh cloud container. The video files don't: if a Reel's file is gone, `next`
re-renders that exact moment (same stream, timestamps and headline) before handing it out.
Nothing here posts anything.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .util import TOOL_DIR, log, run

STATE = TOOL_DIR / "state"
STALE_DAYS = 2  # a Reel made more than this many days ago is skipped, not sent late


def _load(name: str, default):
    p = STATE / name
    return json.loads(p.read_text()) if p.exists() else default


def _save(name: str, data) -> None:
    (STATE / name).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def pending() -> list[dict]:
    sent = {s["reel"] for s in _load("sent.json", [])}
    today = date.today()
    out = []
    for u in _load("used.json", []):
        if not u.get("reel") or u["reel"] in sent:
            continue
        if (today - date.fromisoformat(u["delivered"])).days > STALE_DAYS:
            continue
        out.append(u)
    # oldest batch first, then reel 1, 2, 3
    return sorted(out, key=lambda u: (u["delivered"], u["reel"]))


def _rerender(u: dict, root: Path) -> None:
    """Rebuild a Reel whose file was lost with the container: same moment, same headline."""
    work = root / "work"
    work.mkdir(parents=True, exist_ok=True)
    plan = work / f"redeliver_{u['reel'].removesuffix('.mp4')}.json"
    row = {"start": u["start"], "end": u["end"], "plan_id": f"{u['vod_id']}@{u['start']}",
           "why": "re-render for delivery"}
    row.update({k: u[k] for k in ("headline", "mood", "category") if u.get(k)})
    row.update({k: u[k] for k in ("exact", "cold_open") if k in u})  # same cut, same opening
    plan.write_text(json.dumps([row]))
    url = u.get("url") or f"https://kick.com/tjr/videos/{u['vod_id']}"
    log(f"Re-rendering {u['reel']} (its file was not in this container)...")
    run([str(TOOL_DIR / ".venv/bin/python"), "-m", "clipper.cli", url, "--plan", str(plan), "--out", str(root)])
    vid = u["vod_id"][:30]
    rep = json.loads((root / "reports" / f"{vid}.json").read_text())
    clips = rep["clips"] if isinstance(rep, dict) else rep
    c = next(c for c in reversed(clips) if abs(float(c.get("source_start", -1)) - float(u["start"])) < 1.0)
    day_dir = root / "daily" / u["delivered"]
    day_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / "finished_clips" / c["filename"], day_dir / u["reel"])
    (day_dir / u["reel"].replace(".mp4", "_caption.txt")).write_text(c["caption"] + "\n")
    if c["qc"]["status"] != "READY FOR HUMAN REVIEW":
        log(f"QC on the re-render: {c['qc']['status']} {c['qc'].get('flags')}")


def next_reel(root: Path) -> dict | None:
    for u in pending():
        f = root / "daily" / u["delivered"] / u["reel"]
        if not f.exists():
            try:
                _rerender(u, root)
            except Exception as e:  # can't rebuild this one: skip to the next rather than send nothing
                log(f"Could not re-render {u['reel']}: {e}")
                continue
        cap = f.with_name(f.stem + "_caption.txt")
        left = len(pending()) - 1
        return {"reel": u["reel"], "file": str(f), "caption_file": str(cap),
                "caption": cap.read_text().strip() if cap.exists() else None,
                "made_on": u["delivered"], "headline": u.get("headline"), "left_after_this": left}
    return None


def mark(reel: str) -> None:
    sent = _load("sent.json", [])
    if reel not in {s["reel"] for s in sent}:
        sent.append({"reel": reel, "sent_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        cutoff = (date.today() - timedelta(days=30)).isoformat()
        _save("sent.json", [s for s in sent if s["sent_at"][:10] >= cutoff])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["next", "mark", "status"])
    ap.add_argument("reel", nargs="?")
    ap.add_argument("--out", default=str(TOOL_DIR / "TJR_Clips"))
    a = ap.parse_args(argv)
    root = Path(a.out).expanduser()
    if a.command == "next":
        r = next_reel(root)
        print(json.dumps(r or {"none": "no Reel waiting: today's batch is all sent (or none was made)"},
                         indent=1, ensure_ascii=False))
    elif a.command == "mark":
        if not a.reel:
            sys.exit("mark needs the Reel's file name")
        mark(Path(a.reel).name)
        print(f"marked sent: {Path(a.reel).name}")
    else:
        for u in pending():
            print(f"{u['delivered']}  {u['reel']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
