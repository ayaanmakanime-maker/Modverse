"""Dune: Awakening (Blood and Ice) captions: built and checked against the campaign brief.

    python -m clipper.dune caption --platform instagram --hook "Your first sandworm never gets less scary."
    python -m clipper.dune check FILE --platform youtube
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAMPAIGN = ROOT / "campaigns" / "dune_awakening.json"
PLATFORMS = ("instagram", "tiktok", "youtube")
MOVIE_WORDS = re.compile(r"\b(movie|film|villeneuve|chalamet|zendaya|legendary pictures|dune: part)", re.I)


def campaign() -> dict:
    return json.loads(CAMPAIGN.read_text())


def build_caption(hook: str, platform: str, camp: dict | None = None) -> str:
    cap = (camp or campaign())["caption"]
    tag = cap["credit_by_platform"][platform]
    return "\n\n".join([hook.strip(), cap["required_text"], f"Play Dune: Awakening {tag}",
                        " ".join(cap["required_hashtags"])])


def check_caption(text: str, platform: str, camp: dict | None = None) -> list[str]:
    cap = (camp or campaign())["caption"]
    errs = []
    if cap["required_text"] not in text:
        errs.append(f"missing the exact line: {cap['required_text']}")
    low = text.lower()
    for t in cap["required_hashtags"]:
        if not re.search(rf"{re.escape(t.lower())}(?![a-z0-9_])", low):
            errs.append(f"missing {t}")
    want = cap["credit_by_platform"][platform]
    if not re.search(rf"{re.escape(want.lower())}(?![a-z0-9_.])", low):
        errs.append(f"missing {want} (required on {platform})")
    wrong = {v for p, v in cap["credit_by_platform"].items() if v.lower() != want.lower()}
    for w in wrong:
        if re.search(rf"{re.escape(w.lower())}(?![a-z0-9_.])", low):
            errs.append(f"tags {w}, which is for another platform")
    for b in cap.get("banned", []):
        if b.lower() in low:
            errs.append(f"contains '{b}' (not allowed by the brief)")
    if re.search(r"\b(bug|glitch)", low):
        errs.append("mentions bugs/glitches (the brief bans bug or glitch jokes)")
    if MOVIE_WORDS.search(text):
        errs.append(f"mentions the films ('{MOVIE_WORDS.search(text).group(0)}'): game footage only")
    if re.search(r"guarantee|will go viral|100% approved", text, re.I):
        errs.append("makes a guarantee")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("caption")
    b.add_argument("--hook", required=True)
    b.add_argument("--platform", choices=PLATFORMS, required=True)
    c = sub.add_parser("check")
    c.add_argument("file")
    c.add_argument("--platform", choices=PLATFORMS, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "caption":
        text = build_caption(a.hook, a.platform)
        print(text)
        errs = check_caption(text, a.platform)
    else:
        errs = check_caption(Path(a.file).read_text(), a.platform)
    for e in errs:
        print("FAIL:", e, file=sys.stderr)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
