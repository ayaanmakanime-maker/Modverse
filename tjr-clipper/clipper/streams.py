"""FFmpeg stream engine: process authorised footage straight from its URL, no manual downloads.

`StreamRemote` has the same interface as acquire.Remote (the Kick/YouTube downloader), so the rest
of the pipeline is unchanged:

  probe          ffprobe on the URL (retries); refuses DRM-protected streams (Widevine/FairPlay/
                 PlayReady/SAMPLE-AES): DRM is never bypassed.
  fetch_audio    the analysis copy, made in chunks (default 10 min) with per-chunk retries: mono
                 32 kb/s audio + a 256 px, 2 fps picture track for screen/scene checks. A 77-minute
                 stream becomes ~25 MB on disk; the full-quality stream is never stored.
  fetch_section  only the chosen moments, at full quality, by seeking (HTTP byte ranges).
  fetch_full     short sources (< 4 min) only.

Credentials (an API key in a URL, a Bearer header) never reach FFmpeg's command line, the logs or
the reports: FFmpeg reads from a 127.0.0.1 proxy on a random port and path that adds them.
Temporary files live in the run's tmp folder, which the CLI deletes once exports are verified.
"""
from __future__ import annotations

import http.server
import json
import re
import secrets as pysecrets
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .sources import SourceError
from .util import log

DRM_MARKERS = re.compile(r"METHOD=SAMPLE-AES|KEYFORMAT=\"?(com\.apple\.streamingkeydelivery|urn:uuid:edef8ba9|"
                         r"com\.widevine|com\.microsoft\.playready)", re.I)
SECRETISH = re.compile(r"[?&](key|access_token|token|sig|signature|X-Amz-Signature)=", re.I)
NET_OPTS = ["-reconnect", "1", "-reconnect_streamed", "1", "-reconnect_on_network_error", "1",
            "-reconnect_delay_max", "10", "-rw_timeout", "30000000"]


# ------------------------------------------------------------------ localhost auth proxy

class AuthProxy:
    """Forwards GET/HEAD (with Range) to one upstream URL, adding its headers. Bound to 127.0.0.1
    under an unguessable path; counts bytes so the report shows what was actually fetched."""

    def __init__(self, upstream: str, headers: dict | None = None):
        self.upstream, self.headers = upstream, dict(headers or {})
        self.path = "/" + pysecrets.token_urlsafe(18)
        self.bytes = 0
        proxy = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def _forward(self, head: bool):
                if self.path != proxy.path:
                    self.send_error(404)
                    return
                h = {"User-Agent": "TJRVault-clipper/2.0", **proxy.headers}
                if self.headers.get("Range"):
                    h["Range"] = self.headers["Range"]
                req = urllib.request.Request(proxy.upstream, headers=h, method="HEAD" if head else "GET")
                try:
                    r = urllib.request.urlopen(req, timeout=60)
                except urllib.error.HTTPError as e:
                    r = e
                except Exception:
                    self.send_error(502)
                    return
                self.send_response(r.status if hasattr(r, "status") else r.code)
                for k in ("Content-Type", "Content-Length", "Content-Range", "Accept-Ranges", "Last-Modified", "ETag"):
                    if r.headers.get(k):
                        self.send_header(k, r.headers[k])
                self.end_headers()
                if head:
                    return
                try:
                    while True:
                        b = r.read(1 << 16)
                        if not b:
                            break
                        self.wfile.write(b)
                        proxy.bytes += len(b)
                except (BrokenPipeError, ConnectionResetError):
                    pass  # ffmpeg stopped reading (seek or done): normal

            def do_GET(self):
                self._forward(False)

            def do_HEAD(self):
                self._forward(True)

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}{self.path}"
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()

    def close(self) -> None:
        self.srv.shutdown()
        self.srv.server_close()


def _ffmpeg(args: list[str], what: str, retries: int = 3, timeout: float | None = None) -> None:
    """Run ffmpeg with retries and backoff. Error text is cut and scrubbed of URLs."""
    last = ""
    for attempt in range(retries):
        p = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-y", "-v", "error", *args],
                           capture_output=True, text=True, timeout=timeout)
        if p.returncode == 0:
            return
        last = re.sub(r"https?://\S+", "<url>", p.stderr.strip())[-300:]
        if attempt + 1 < retries:
            time.sleep(2 * (attempt + 1))
    raise SourceError(f"{what} failed after {retries} tries: {last}")


class StreamRemote:
    """acquire.Remote for an authorised media URL read by FFmpeg."""

    def __init__(self, url: str, cfg: dict, tmp: Path, headers: dict | None = None, title: str | None = None,
                 item_id: str | None = None, evidence: str = ""):
        self.cfg, self.tmp = cfg, Path(tmp)
        self.tmp.mkdir(parents=True, exist_ok=True)
        self.title, self.item_id, self.evidence = title, item_id, evidence
        self.public_url = re.sub(r"([?&](key|access_token|token|sig|signature)=)[^&]+", r"\1***", url)
        self.proxy = AuthProxy(url, headers) if (headers or SECRETISH.search(url)) else None
        self.src = self.proxy.url if self.proxy else url
        self.info: dict = {}
        self.downloaded_bytes = 0
        s = cfg.get("stream") or {}
        self.chunk = float(s.get("chunk_seconds", 600))
        self.retries = int(s.get("retries", 3))

    def _in(self) -> list[str]:
        local = not re.match(r"https?://", self.src)
        return [] if local else NET_OPTS

    # ---------------------------------------------------------------- probe
    def probe(self) -> dict:
        if re.search(r"\.m3u8(\?|$)", self.public_url, re.I) or self.public_url.endswith("m3u8"):
            self._check_hls()
        last = ""
        for attempt in range(self.retries):
            p = subprocess.run(["ffprobe", "-v", "error", *self._in(), "-show_format", "-show_streams", "-of", "json",
                                self.src], capture_output=True, text=True, timeout=120)
            if p.returncode == 0:
                j = json.loads(p.stdout or "{}")
                fmt = j.get("format") or {}
                streams = j.get("streams") or []
                v = next((s for s in streams if s.get("codec_type") == "video"), {})
                self.info = {"id": self.item_id, "title": self.title or (fmt.get("tags") or {}).get("title"),
                             "duration": float(fmt.get("duration") or 0) or None, "width": v.get("width"),
                             "height": v.get("height"), "webpage_url": self.public_url, "streams": streams,
                             "format_name": fmt.get("format_name"), "size": int(fmt.get("size") or 0) or None,
                             "extractor_key": "ffmpeg-stream", "formats": []}
                return self.info
            last = re.sub(r"https?://\S+", "<url>", p.stderr.strip())[-240:]
            time.sleep(2 * (attempt + 1))
        raise SourceError(f"Could not open the media ({last}). Nothing was bypassed; check the link is still "
                          "valid and shared with your account.")

    def _check_hls(self) -> None:
        req = urllib.request.Request(self.src, headers={"User-Agent": "TJRVault-clipper/2.0"})
        try:
            text = urllib.request.urlopen(req, timeout=30).read(200_000).decode("utf-8", "ignore")
        except Exception:
            return  # ffprobe will report the real problem
        if DRM_MARKERS.search(text):
            raise SourceError("This stream is DRM-protected. DRM is never bypassed. Skipped.")

    def permission_check(self) -> list[str]:
        ev = []
        for s in self.info.get("streams") or []:
            tags = json.dumps(s).lower()
            if any(k in tags for k in ("encv", "enca", "\"encryption\"", "cenc", "widevine", "playready")):
                raise SourceError("This file is DRM-encrypted. DRM is never bypassed. Skipped.")
        if not any(s.get("codec_type") == "audio" for s in self.info.get("streams") or []):
            raise SourceError("The media has no audio track to work from.")
        ev.append("no DRM/encryption on the media streams")
        if self.evidence:
            ev.append(f"authorised by: {self.evidence}")
        return ev

    def meta(self) -> dict:
        return {k: self.info.get(k) for k in ("id", "title", "duration", "webpage_url", "width", "height",
                                               "extractor_key")}

    # ---------------------------------------------------------------- fetches
    def fetch_audio(self) -> Path:
        """Chunked analysis copy: low-res picture + mono audio, ~0.3 MB per minute."""
        dur = float(self.info.get("duration") or 0)
        if not dur:
            raise SourceError("Unknown duration: can't plan chunks")
        has_video = any(s.get("codec_type") == "video" for s in self.info.get("streams") or [])
        n = max(1, int((dur + self.chunk - 1) // self.chunk))
        log(f"Streaming analysis copy in {n} chunk(s) of {self.chunk / 60:.0f} min (full-quality video is not stored)...")
        parts = []
        for k in range(n):
            a = k * self.chunk
            out = self.tmp / f"chunk_{k:03d}.mkv"
            vid = (["-map", "0:v:0", "-vf", "fps=2,scale=256:-2", "-c:v", "libx264", "-preset", "ultrafast",
                    "-crf", "36", "-g", "20"] if has_video else ["-vn"])
            _ffmpeg([*self._in(), "-ss", f"{a:.3f}", "-t", f"{min(self.chunk, dur - a):.3f}", "-i", self.src,
                     *vid, "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-c:a", "libopus", "-b:a", "32k",
                     str(out)], f"chunk {k + 1}/{n}", self.retries)
            parts.append(out)
            self.downloaded_bytes += out.stat().st_size
        lst = self.tmp / "chunks.txt"
        lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
        full = self.tmp / "analysis.mkv"
        _ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(full)], "joining chunks", 1)
        for p in parts:
            p.unlink(missing_ok=True)
        lst.unlink(missing_ok=True)
        log(f"  analysis copy: {full.stat().st_size / 1e6:.1f} MB"
            + (f" ({self.proxy.bytes / 1e6:.0f} MB read through the auth proxy)" if self.proxy else ""))
        return full

    def fetch_section(self, start: float, end: float, name: str) -> Path:
        h = self.cfg["download"]["max_height"]
        out = self.tmp / f"sec_{name}.mp4"
        _ffmpeg([*self._in(), "-ss", f"{max(0.0, start):.3f}", "-t", f"{end - start:.3f}", "-i", self.src,
                 "-map", "0:v:0", "-map", "0:a:0", "-vf", f"scale=-2:'min({h},ih)'", "-c:v", "libx264",
                 "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(out)],
                f"fetching {start:.0f}-{end:.0f}s", self.retries)
        self.downloaded_bytes += out.stat().st_size
        return out

    def fetch_full(self) -> Path:
        out = self.tmp / "full.mp4"
        h = self.cfg["download"]["max_height"]
        _ffmpeg([*self._in(), "-i", self.src, "-map", "0:v:0", "-map", "0:a:0", "-vf", f"scale=-2:'min({h},ih)'",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(out)],
                "fetching the short source", self.retries)
        self.downloaded_bytes += out.stat().st_size
        return out

    def close(self) -> None:
        if self.proxy:
            self.proxy.close()


def headers_from_env(var: str = "CLIPPER_MEDIA_HEADERS") -> dict:
    """The hub hands credentials to the CLI through this variable (never argv); removed once read."""
    import os
    raw = os.environ.pop(var, None)
    if not raw:
        return {}
    try:
        h = json.loads(raw)
        return {str(k): str(v) for k, v in h.items()} if isinstance(h, dict) else {}
    except ValueError:
        return {}


def cleanup(tmp: Path) -> None:
    shutil.rmtree(tmp, ignore_errors=True)
