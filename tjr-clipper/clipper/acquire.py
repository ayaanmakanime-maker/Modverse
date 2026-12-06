"""Audio-first acquisition from a URL with yt-dlp + FFmpeg.

1. probe     - read metadata only; check the account is an authorized TJR source and that the
               platform serves it publicly (no DRM, not private/members-only, not live right now).
2. audio     - fetch the smallest stream that carries the audio (audio-only where the platform
               offers it, otherwise its lowest-resolution variant) for transcription + selection.
3. sections  - fetch only the chosen moments at full quality (<=1080p) with yt-dlp section
               downloads, then align each section to the reference audio by cross-correlation,
               so cuts land on the exact words whatever keyframe/fragment the platform snapped to.
   Short videos, or platforms without section support, fall back to one full download.

Everything lands in a temporary folder that is deleted once the exports are verified.
Nothing here bypasses DRM, logins, bot checks or other access controls: if a platform says
no, the run stops and says so.
"""
from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np

from .sources import SourceError
from .util import log, run

BLOCKED_AVAILABILITY = {"private", "premium_only", "subscriber_only", "needs_auth"}


def _ydl_opts(cfg: dict, tmp: Path, **extra) -> dict:
    opts = {
        "quiet": True, "no_warnings": True, "noplaylist": True, "noprogress": True,
        "allow_unplayable_formats": False,  # never touch DRM-protected formats
        "paths": {"home": str(tmp), "temp": str(tmp)},
        "retries": 5, "fragment_retries": 10,
    }
    runtimes = {rt: {} for rt in ("deno", "node", "bun") if shutil.which(rt)}
    if runtimes:
        opts["js_runtimes"] = runtimes
    browser = cfg["download"].get("cookies_from_browser")
    if browser:
        opts["cookiesfrombrowser"] = (browser,)
    opts.update(extra)
    return opts


def _first_line(e: Exception) -> str:
    return str(e).splitlines()[0][:240]


class Remote:
    def __init__(self, url: str, cfg: dict, tmp: Path):
        import yt_dlp  # type: ignore
        self.yt_dlp = yt_dlp
        self.url, self.cfg, self.tmp = url, cfg, tmp
        tmp.mkdir(parents=True, exist_ok=True)
        self.info: dict = {}
        self.downloaded_bytes = 0

    # ---------------------------------------------------------------- probe
    def probe(self) -> dict:
        try:
            with self.yt_dlp.YoutubeDL(_ydl_opts(self.cfg, self.tmp)) as y:
                self.info = y.extract_info(self.url, download=False)
        except Exception as e:
            raise SourceError(
                f"The platform refused to serve this video ({_first_line(e)}).\n"
                "Nothing was bypassed. Run it from your own home connection, set download.cookies_from_browser "
                "in config.json (uses your own login), or save the file yourself and pass --source-file PATH."
            ) from e
        return self.info

    def permission_check(self) -> list[str]:
        """Platform-side checks. Returns evidence lines; raises SourceError when not permitted."""
        i = self.info
        ev = []
        avail = i.get("availability") or "unknown"
        if avail in BLOCKED_AVAILABILITY:
            raise SourceError(f"The platform marks this video '{avail}': not publicly downloadable. Skipped.")
        ev.append(f"platform availability: {avail}")
        if i.get("is_live") or i.get("live_status") in ("is_live", "is_upcoming"):
            raise SourceError("This is a live or upcoming stream. Run it again on the VOD after the stream ends.")
        if i.get("_has_drm") or any(f.get("has_drm") for f in i.get("formats") or []):
            raise SourceError("This video is DRM-protected. DRM is never bypassed. Skipped.")
        ev.append("no DRM on the served formats")
        if not i.get("formats") and not i.get("url"):
            raise SourceError("The platform offered no downloadable formats.")
        return ev

    def meta(self) -> dict:
        keys = ("id", "title", "channel", "channel_url", "uploader", "uploader_id", "duration", "upload_date",
                "webpage_url", "width", "height", "extractor_key", "availability")
        return {k: self.info.get(k) for k in keys}

    # ---------------------------------------------------------------- downloads
    def _download(self, outtmpl: str, fmt: str, **extra) -> Path:
        opts = _ydl_opts(self.cfg, self.tmp, format=fmt, outtmpl=outtmpl, **extra)
        before = {p for p in self.tmp.iterdir()}
        try:
            with self.yt_dlp.YoutubeDL(opts) as y:
                y.download([self.url])
        except Exception as e:
            raise SourceError(f"Download failed ({_first_line(e)}).") from e
        stem = outtmpl.split(".%(ext)s")[0]
        files = [p for p in self.tmp.glob(stem + ".*") if p.suffix not in (".part", ".ytdl") and p not in before]
        files = files or [p for p in self.tmp.glob(stem + ".*") if p.suffix not in (".part", ".ytdl")]
        if not files:
            raise SourceError("Download finished but no file was written.")
        f = max(files, key=lambda p: p.stat().st_size)
        self.downloaded_bytes += f.stat().st_size
        return f

    def fetch_audio(self) -> Path:
        log("Audio-first: fetching the smallest stream that carries the audio...")
        f = self._download("audio.%(ext)s", "bestaudio[vcodec=none]/worstaudio/worst[acodec!=none]/worst")
        log(f"  audio source {f.name}: {f.stat().st_size / 1e6:.0f} MB")
        return f

    def fetch_full(self) -> Path:
        h = self.cfg["download"]["max_height"]
        log(f"Fetching the full video (<= {h}p)...")
        f = self._download("full.%(ext)s", f"bv*[height<={h}]+ba/b[height<={h}]/b", merge_output_format="mp4")
        log(f"  {f.name}: {f.stat().st_size / 1e6:.0f} MB")
        return f

    def fetch_section(self, start: float, end: float, name: str) -> Path:
        h = self.cfg["download"]["max_height"]
        ranges = self.yt_dlp.utils.download_range_func(None, [(max(0.0, start), end)])
        return self._download(f"sec_{name}.%(ext)s", f"bv*[height<={h}]+ba/b[height<={h}]/b",
                              download_ranges=ranges, merge_output_format="mp4")


# -------------------------------------------------------------------- alignment

def _pcm16k(path: Path, out: Path, seconds: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000"]
    if seconds:
        cmd += ["-t", f"{seconds:.2f}"]
    run(cmd + ["-c:a", "pcm_s16le", "-f", "s16le", str(out)])
    x = np.fromfile(out, dtype=np.int16).astype(np.float32) / 32768.0
    out.unlink(missing_ok=True)
    return x


def align(section: Path, reference, expected_start: float, tmp: Path) -> tuple[float, float]:
    """Find where the section's t=0 sits in the source timeline.

    Returns (offset_seconds, confidence 0-1). `reference` is highlights.Audio of the full track.
    """
    sr = 16000
    probe = _pcm16k(section, tmp / "_align.raw", seconds=24.0)
    probe = probe[int(0.5 * sr):]  # skip any priming at the very start
    lo = max(0.0, expected_start - 20.0)
    hi = expected_start + 50.0
    ref = np.asarray(reference.x[int(lo * sr):int(hi * sr)], dtype=np.float32) / 32768.0
    if len(probe) < sr * 3 or len(ref) <= len(probe):
        return expected_start, 0.0
    n = 1 << int(np.ceil(np.log2(len(ref) + len(probe))))
    corr = np.fft.irfft(np.fft.rfft(ref, n) * np.conj(np.fft.rfft(probe, n)), n)[:len(ref) - len(probe) + 1]
    k = int(np.argmax(corr))
    seg = ref[k:k + len(probe)]
    denom = float(np.linalg.norm(seg) * np.linalg.norm(probe)) or 1.0
    conf = float(np.dot(seg, probe) / denom)
    offset = lo + k / sr - 0.5
    return offset, conf
