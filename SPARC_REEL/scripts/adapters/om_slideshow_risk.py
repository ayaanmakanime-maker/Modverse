"""Adapter: score the shot plan with OpenMontage's slideshow-risk scorer (lib/slideshow_risk.py).

Run with OpenMontage's own python:  repositories/OpenMontage/.venv/bin/python scripts/adapters/om_slideshow_risk.py
The scorer reads the plan's metadata (scene types, shot sizes, movement, intent), not the rendered pixels.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "repositories/OpenMontage"))
from lib.slideshow_risk import score_slideshow_risk  # noqa: E402

shots = json.loads((ROOT / "storyboard/shot_plan.json").read_text())
res = score_slideshow_risk(shots, renderer_family="cinematic-3d", render_runtime="remotion")
(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports/slideshow_risk.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
