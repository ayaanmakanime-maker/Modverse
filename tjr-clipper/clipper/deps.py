"""Dependency check: FFmpeg (+ffprobe) and yt-dlp. Missing ones are installed only after you say yes."""
from __future__ import annotations

import importlib.util
import platform
import shutil
import subprocess
import sys


def _ask(q: str) -> bool:
    if not sys.stdin.isatty():
        return False
    try:
        return input(f"{q} [y/N] ").strip().lower() in ("y", "yes")
    except EOFError:
        return False


def _install_ffmpeg() -> bool:
    if shutil.which("brew"):
        return subprocess.call(["brew", "install", "ffmpeg"]) == 0
    if platform.system() == "Linux" and shutil.which("apt-get"):
        return subprocess.call(["sudo", "apt-get", "install", "-y", "ffmpeg"]) == 0
    print("Install FFmpeg from https://ffmpeg.org/download.html (or Homebrew: brew install ffmpeg).")
    return False


def ensure(need_youtube_js: bool = False) -> None:
    ff = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
    yd = importlib.util.find_spec("yt_dlp") is not None
    if ff and yd:
        if need_youtube_js and not any(shutil.which(r) for r in ("deno", "node", "bun")):
            print("Note: no JavaScript runtime (deno/node) found; YouTube downloads may fail. "
                  "macOS: brew install deno")
        return
    print("Missing: " + ", ".join(n for n, ok in (("FFmpeg", ff), ("yt-dlp", yd)) if not ok))
    if not ff:
        if not (_ask("Install FFmpeg now?") and _install_ffmpeg()):
            sys.exit("FFmpeg is required. Nothing was installed.")
    if not yd:
        if _ask(f"Install yt-dlp into this tool's Python environment ({sys.prefix})?"):
            if subprocess.call([sys.executable, "-m", "pip", "install", "-q", "yt-dlp"]) != 0:
                sys.exit("yt-dlp install failed.")
        else:
            sys.exit("yt-dlp is required for URL downloads. Nothing was installed. "
                     "(You can still use --source-file with a video you saved yourself.)")
