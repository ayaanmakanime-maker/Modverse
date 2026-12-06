"""Source validation (authorized TJR channels only) and footage acquisition.

Acquisition uses yt-dlp's normal public download path. It never bypasses DRM,
logins or other access controls: if a platform refuses (bot check, private
video, DRM), the run stops and asks you to supply the file yourself with
--source-file.
"""
from __future__ import annotations

import json
import shutil
import urllib.parse
import urllib.request
from pathlib import Path

from .util import log


class SourceError(Exception):
    pass


def _host(url: str) -> str:
    h = urllib.parse.urlparse(url).netloc.lower()
    return h[4:] if h.startswith("www.") else h.replace("m.", "", 1) if h.startswith("m.") else h


def _path_parts(url: str) -> list[str]:
    return [p for p in urllib.parse.urlparse(url).path.split("/") if p]


def platform_of(url: str) -> str:
    h = _host(url)
    if h in ("youtube.com", "youtu.be", "music.youtube.com") or h.endswith(".youtube.com"):
        return "youtube"
    if h.endswith("kick.com"):
        return "kick"
    if h.endswith("instagram.com"):
        return "instagram"
    if h.endswith("tiktok.com"):
        return "tiktok"
    return "unknown"


def _youtube_oembed(url: str) -> dict | None:
    q = urllib.parse.urlencode({"url": url, "format": "json"})
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/oembed?{q}", timeout=15) as r:
            return json.load(r)
    except Exception:
        return None


def validate(url: str, cfg: dict, info: dict | None = None) -> dict:
    """Return {'authorized': bool, 'platform', 'channel', 'evidence'}.

    `info` is yt-dlp metadata when available (checked again after download).
    """
    allowed = cfg["authorized_sources"]
    plat = platform_of(url)
    parts = [p.lower() for p in _path_parts(url)]
    result = {"authorized": False, "platform": plat, "channel": None, "evidence": []}

    if plat == "youtube":
        handles = {h.lower() for h in allowed["youtube_handles"]}
        if parts and parts[0] in handles:
            result.update(authorized=True, channel=parts[0])
            result["evidence"].append(f"URL path is channel {parts[0]}")
        o = _youtube_oembed(url)
        if o:
            author_url = (o.get("author_url") or "").lower()
            handle = author_url.rstrip("/").split("/")[-1]
            result["title"] = o.get("title")
            result["channel"] = handle
            if handle in handles:
                result["authorized"] = True
                result["evidence"].append(f"YouTube oEmbed author_url = {o.get('author_url')}")
            else:
                result["authorized"] = False
                result["evidence"].append(f"YouTube oEmbed author_url = {o.get('author_url')} (not authorized)")
        if info:
            uid = (info.get("uploader_id") or "").lower()
            curl = (info.get("channel_url") or info.get("uploader_url") or "").lower()
            result["evidence"].append(f"yt-dlp uploader_id={info.get('uploader_id')} channel={info.get('channel')}")
            if uid in handles or any(curl.rstrip("/").endswith(h) for h in handles):
                result.update(authorized=True, channel=uid or result["channel"])
            elif uid.startswith("@"):
                result["authorized"] = False  # metadata names a different channel
    elif plat in ("kick", "instagram", "tiktok"):
        key = {"kick": "kick_channels", "instagram": "instagram_users", "tiktok": "tiktok_users"}[plat]
        names = {n.lower().lstrip("@") for n in allowed[key]}
        raw = parts[0] if parts else ""
        first = raw.lstrip("@")
        names_account = (plat == "kick" and raw not in ("video", "clips")) or (plat == "tiktok" and raw.startswith("@")) \
            or (plat == "instagram" and raw not in ("reel", "reels", "p", "tv", "stories", ""))
        if first in names:
            result.update(authorized=True, channel=first)
            result["evidence"].append(f"URL path names account '{first}'")
        elif names_account and first:
            result["other_account"] = True
            result["evidence"].append(f"URL names account '{first}', which is not an authorized TJR account")
        if info:
            uploader = (info.get("uploader_id") or info.get("uploader") or info.get("channel") or "").lower().lstrip("@")
            result["evidence"].append(f"yt-dlp uploader={uploader}")
            if uploader in names:
                result.update(authorized=True, channel=uploader)
            elif uploader:
                result["authorized"] = False
    if not result["evidence"]:
        result["evidence"].append("Could not identify the posting account")
    return result


def acquire(url: str, root: Path, cfg: dict, source_file: str | None = None, verify=None) -> tuple[Path, dict]:
    """Download (or register) the source video. Returns (path, metadata)."""
    src_dir = root / "source"
    if source_file:
        p = Path(source_file).expanduser().resolve()
        if not p.exists():
            raise SourceError(f"--source-file not found: {p}")
        dest = src_dir / p.name
        if not dest.exists():
            log(f"Copying local source into {dest}")
            shutil.copy2(p, dest)
        meta = {"id": p.stem, "title": p.stem, "webpage_url": url, "local_file": True}
        return dest, meta

    try:
        import yt_dlp  # type: ignore
    except ImportError as e:
        raise SourceError("yt-dlp is not installed. Run ./setup_mac.sh") from e

    runtimes = {}
    for rt in ("deno", "node", "bun"):
        if shutil.which(rt):
            runtimes[rt] = {}
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "format": f"bv*[height<={cfg['download']['max_height']}][ext=mp4]+ba[ext=m4a]/"
                  f"bv*[height<={cfg['download']['max_height']}]+ba/b[height<={cfg['download']['max_height']}]/b",
        "merge_output_format": "mp4",
        "outtmpl": str(src_dir / "%(extractor_key)s_%(id)s.%(ext)s"),
        "writeinfojson": True,
        "allow_unplayable_formats": False,
    }
    if runtimes:
        opts["js_runtimes"] = runtimes
    browser = cfg["download"].get("cookies_from_browser")
    if browser:
        opts["cookiesfrombrowser"] = (browser,)

    with yt_dlp.YoutubeDL(opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
        except Exception as e:
            raise SourceError(
                "The platform refused the download (" + str(e).splitlines()[0][:200] + ").\n"
                "Nothing was bypassed. Options: run this on your own home connection, set "
                "download.cookies_from_browser in config.json to your browser (uses your own login), "
                "or download the video yourself and pass --source-file PATH."
            ) from e
        if verify is not None:
            verify(info)  # raises SourceError before anything is downloaded
        expected = Path(ydl.prepare_filename(info)).with_suffix(".mp4")
        if expected.exists():
            log(f"Reusing downloaded source {expected.name}")
        else:
            log(f"Downloading '{info.get('title')}' ({int(info.get('duration') or 0)//60} min)...")
            ydl.process_info(info)
    path = expected if expected.exists() else next(src_dir.glob(f"*_{info['id']}.*"))
    keep = {k: info.get(k) for k in ("id", "title", "channel", "channel_url", "uploader", "uploader_id",
                                      "duration", "upload_date", "webpage_url", "width", "height", "extractor_key")}
    return path, keep
