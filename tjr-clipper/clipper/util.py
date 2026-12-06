"""Shared helpers: config, paths, logging, ffmpeg/ffprobe wrappers."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent.parent
ASSETS = TOOL_DIR / "assets"
SUBDIRS = ["source", "transcripts", "finished_clips", "thumbnails", "captions", "reports", "work"]


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def load_config(path: str | None = None) -> dict:
    p = Path(path) if path else TOOL_DIR / "config.json"
    with open(p) as f:
        return json.load(f)


def output_root(cfg: dict, override: str | None = None) -> Path:
    root = Path(os.path.expanduser(override or cfg["output_dir"])).resolve()
    for d in SUBDIRS:
        (root / d).mkdir(parents=True, exist_ok=True)
    return root


def require_binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        sys.exit(f"Missing required program: {name}. Run ./setup_mac.sh first.")
    return path


def run(cmd: list[str], quiet: bool = True) -> subprocess.CompletedProcess:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        tail = "\n".join(res.stderr.strip().splitlines()[-15:])
        raise RuntimeError(f"Command failed: {' '.join(cmd[:6])} ...\n{tail}")
    return res


def ffprobe(path: str | Path) -> dict:
    res = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    return json.loads(res.stdout)


def media_duration(path: str | Path) -> float:
    return float(ffprobe(path)["format"]["duration"])


def slugify(text: str, maxlen: int = 40) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:maxlen].rstrip("-") or "clip"


def ts(seconds: float) -> str:
    """Seconds -> H:MM:SS.s for reports."""
    seconds = max(0.0, seconds)
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h}:{m:02d}:{s:04.1f}" if h else f"{m}:{s:04.1f}"


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    tmp.replace(path)


def read_json(path: Path):
    with open(path) as f:
        return json.load(f)


def hex_to_ass(color: str, alpha: str = "00") -> str:
    c = color.lstrip("#")
    r, g, b = c[0:2], c[2:4], c[4:6]
    return f"&H{alpha}{b}{g}{r}".upper()


JAPANESE_RE = re.compile(r"[぀-ヿㇰ-ㇿｦ-ﾟ]")
