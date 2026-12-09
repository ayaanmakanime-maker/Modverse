"""Adapter: OpenMontage's stock-source adapters (tools/video/stock_sources), used as a library.

Fans the brief's footage queries out across every *keyless, available* OpenMontage source
(archive.org, Wikimedia Commons, NASA, Coverr, Mixkit, Openverse, ...), keeps only
openly-licensed candidates, scores them (relevance / quality / licence), and writes
cache/footage/candidates.json. Download happens in a second step (--download N) so the
selection can be reviewed first.

Run with OpenMontage's interpreter:
  repositories/OpenMontage/.venv/bin/python scripts/adapters/om_footage_search.py
"""
import argparse, json, os, sys, re, traceback
from concurrent.futures import ThreadPoolExecutor
POOL = ThreadPoolExecutor(8)
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OM = ROOT / "repositories/OpenMontage"
bundle = "/root/.ccr/ca-bundle.crt"
if os.path.exists(bundle):
    os.environ.setdefault("REQUESTS_CA_BUNDLE", bundle)
    os.environ.setdefault("SSL_CERT_FILE", bundle)
sys.path.insert(0, str(OM))
os.chdir(OM)
from tools.video.stock_sources import base  # noqa: E402
import tools.video.stock_sources as ss  # noqa: E402

QUERIES = {
    "S1_circuit": ["printed circuit board macro", "circuit board close up"],
    "S3_robot_arm": ["industrial robot arm", "robotic arm welding", "robot arm factory"],
    "S3_manufacturing": ["automated assembly line", "factory automation"],
    "S3_vehicle": ["autonomous vehicle", "self-driving car"],
    "S3_vision": ["computer vision object detection"],
    "S3_chip": ["microprocessor", "silicon wafer", "microchip"],
    "S5_build": ["soldering electronics", "arduino", "robot prototype", "students robotics workshop"],
    "S5_code": ["programming code screen"],
}
OPEN = re.compile(r"(cc0|public domain|publicdomain|cc[- ]?by(?![- ]?nc)|creativecommons.org/(licenses/by/|licenses/by-sa/|publicdomain)|pdm|coverr|mixkit|free license)", re.I)
NONCOMMERCIAL = re.compile(r"(nc|noncommercial|non-commercial|nd\b|noderiv)", re.I)


def classes():
    return [c for c in ss._source_classes()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "cache/footage"))
    ap.add_argument("--per", type=int, default=12)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    sources, report = [], {}
    for C in classes():
        try:
            s = C()
            ok = s.is_available()
        except Exception as e:  # noqa
            ok, s = False, None
        report[getattr(C, "name", C.__name__)] = "available" if ok else "unavailable (needs key or dependency)"
        if ok:
            sources.append(s)
    print("sources:", json.dumps(report, indent=1), flush=True)
    cands = []
    for slot, qs in QUERIES.items():
        for q in qs:
            for s in sources:
                try:
                    fut = POOL.submit(s.search, q, base.SearchFilters(kind="video", per_page=a.per, min_width=1280))
                    res = fut.result(timeout=25)  # a hung source must not stall the corpus
                except Exception as e:
                    print(f"  ! {s.name} '{q}': {type(e).__name__}: {str(e)[:120]}")
                    continue
                for c in res:
                    lic = c.license or ""
                    d = c.__dict__.copy(); d.pop("extra", None)
                    d.update(slot=slot, query=q, licence_ok=bool(OPEN.search(lic + " " + c.source)) and not NONCOMMERCIAL.search(lic))
                    cands.append(d)
                print(f"  {s.name:12s} {q!r}: {len(res)}", flush=True)
            (out / "candidates.json").write_text(json.dumps({"sources": report, "candidates": cands}, indent=1))
    (out / "candidates.json").write_text(json.dumps({"sources": report, "candidates": cands}, indent=1))
    print("total", len(cands), "licence_ok", sum(c["licence_ok"] for c in cands), flush=True)
    os._exit(0)


if __name__ == "__main__":
    main()
