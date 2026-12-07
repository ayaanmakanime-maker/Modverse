"""FFmpeg stream engine: process authorised footage straight from its URL, no manual downloads.

`StreamRemote` has the same interface as acquire.Remote (the Kick/YouTube downloader), so the rest
of the pipeline is unchanged:

  probe          ffprobe on the URL (retries); refuses DRM-protected streams (Widevine/FairPlay/
                 PlayReady/SAMPLE-AES): DRM is never bypassed.
  fetch_audio    the analysis copy, made in chunks (default 10 min) with per-chunk retries: mono
                 32 kb/s audio + a 256 px, 2 fps picture track for screen/scene checks.
  fetch_section  only the chosen moments, at full quality, by seeking (HTTP byte ranges).
  fetch_full     short sources (< 4 min) only.

FFmpeg reads every HTTP file through a 127.0.0.1 proxy on a random port and path (AuthProxy):
  - credentials (an API key in a URL, a Bearer header) are added there, so they never reach FFmpeg's
    command line, the logs or the reports;
  - the host is asked for bounded byte ranges, so a seek or an early stop wastes at most one window;
  - each byte fetched is kept in a sparse temporary copy, so the file crosses the network once: the
    analysis pass reads it, and the full-quality sections are then cut from the copy. The copy needs
    disk space equal to the file (skipped above stream.cache_max_gb, default 6, or when less than
    stream.cache_min_free_gb would stay free; the sections are then fetched again by range).
Temporary files live in the run's tmp folder, which the CLI deletes once exports are verified.
"""
from __future__ import annotations

import base64
import http.client
import http.server
import json
import os
import re
import secrets as pysecrets
import shutil
import socket
import ssl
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


# ------------------------------------------------------------------ localhost media proxy

UA = "TJRVault-clipper/2.0"
CRED_HEADERS = {"authorization", "cookie", "x-goog-api-key"}
WINDOW_MIN = 1 << 20          # first upstream range request of a connection: 1 MB
WINDOW_MAX = 16 << 20         # windows double up to this while FFmpeg keeps reading
WINDOW_MAX_NOCACHE = 4 << 20  # smaller when nothing is kept, so an abandoned read wastes little


class _Abort(Exception):
    pass


def _total(r) -> int | None:
    m = re.match(r"bytes\s+\d+-\d+/(\d+)", r.getheader("Content-Range") or "")
    return int(m.group(1)) if m else None


class _Upstream:
    """HTTP(S) connections to the media host for one FFmpeg request. Kept alive between range windows,
    through the system proxy when one is set (as urllib would), following redirects; credentials go
    only to the original host."""

    def __init__(self, url: str, headers: dict):
        self.url, self.headers = url, {"User-Agent": UA, **headers}
        self.origin = urllib.parse.urlsplit(url).netloc.lower()
        self.conns: dict = {}

    def _conn(self, u):
        key = (u.scheme, u.netloc)
        if key not in self.conns:
            https = u.scheme == "https"
            host, port = u.hostname, u.port or (443 if https else 80)
            proxy = urllib.request.getproxies().get(u.scheme)
            if proxy and urllib.request.proxy_bypass(host):
                proxy = None
            ctx = ssl.create_default_context() if https else None
            absolute, extra = False, {}
            if proxy:
                p = urllib.parse.urlsplit(proxy if "://" in proxy else "http://" + proxy)
                if p.username:
                    cred = f"{urllib.parse.unquote(p.username)}:{urllib.parse.unquote(p.password or '')}"
                    extra["Proxy-Authorization"] = "Basic " + base64.b64encode(cred.encode()).decode()
                if https:
                    c = http.client.HTTPSConnection(p.hostname, p.port or 80, timeout=60, context=ctx)
                    c.set_tunnel(host, port, headers=extra)
                    extra = {}
                else:
                    c = http.client.HTTPConnection(p.hostname, p.port or 80, timeout=60)
                    absolute = True
            else:
                c = (http.client.HTTPSConnection(host, port, timeout=60, context=ctx) if https
                     else http.client.HTTPConnection(host, port, timeout=60))
            self.conns[key] = (c, absolute, extra)
        return self.conns[key]

    def close(self) -> None:
        for c, _, _ in self.conns.values():
            c.close()
        self.conns.clear()

    def open(self, method: str, rng: str | None):
        url = self.url
        for _ in range(6):
            u = urllib.parse.urlsplit(url)
            same = u.netloc.lower() == self.origin
            h = {k: v for k, v in self.headers.items() if same or k.lower() not in CRED_HEADERS}
            if rng:
                h["Range"] = rng
            for attempt in (0, 1):
                c, absolute, extra = self._conn(u)
                try:
                    c.request(method, url if absolute else (u.path or "/") + (f"?{u.query}" if u.query else ""),
                              headers={**h, **extra})
                    r = c.getresponse()
                    break
                except (http.client.HTTPException, OSError):
                    c.close()
                    self.conns.pop((u.scheme, u.netloc), None)  # a kept-alive connection the host closed
                    if attempt:
                        raise
            loc = r.getheader("Location")
            if r.status in (301, 302, 303, 307, 308) and loc:
                r.read()
                url = urllib.parse.urljoin(url, loc)
                continue
            return r
        raise OSError("too many redirects")


class _Cache:
    """Sparse temporary copy of the remote file for one run. A byte read once is served from disk on every
    later read: the analysis pass reads the file once, and the full-quality sections then need no network."""

    def __init__(self, path: Path, size: int):
        self.path, self.size = path, size
        self.fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_TRUNC, 0o600)
        os.ftruncate(self.fd, size)
        self.have: list[list[int]] = []  # sorted, merged [start, end) runs on disk
        self.lock = threading.Lock()

    def span(self, pos: int) -> tuple[int | None, int | None]:
        """(end of the cached run holding pos, None) or (None, start of the next cached run or None)."""
        with self.lock:
            for a, b in self.have:
                if a <= pos < b:
                    return b, None
                if a > pos:
                    return None, a
            return None, None

    def write(self, pos: int, data: bytes) -> None:
        os.pwrite(self.fd, data, pos)
        with self.lock:
            runs, merged = sorted(self.have + [[pos, pos + len(data)]]), []
            for a, b in runs:
                if merged and a <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], b)
                else:
                    merged.append([a, b])
            self.have = merged

    def read(self, pos: int, n: int) -> bytes:
        return os.pread(self.fd, n, pos)

    def close(self) -> None:
        try:
            os.close(self.fd)
        except OSError:
            pass
        self.path.unlink(missing_ok=True)


class AuthProxy:
    """What FFmpeg reads from: a 127.0.0.1 server under an unguessable path that forwards to one media URL.

    - adds the credentials (header or URL key), so they never reach FFmpeg's command line or logs;
    - asks the host for bounded byte ranges (1 MB, doubling to 16 MB) over a kept-alive connection, so a
      seek or an early stop wastes at most one window instead of whatever the TCP buffers held;
    - keeps every byte it fetches in a sparse temporary copy (when the file is at most cache_max_bytes and
      the disk has room), so nothing is downloaded twice;
    - counts what came over the network for the report."""

    def __init__(self, upstream: str, headers: dict | None = None, cache_dir: Path | None = None,
                 cache_max_bytes: int = 0, min_free_bytes: int = 2 * 10**9):
        self.upstream, self.headers = upstream, dict(headers or {})
        self.path = "/" + pysecrets.token_urlsafe(18)
        self.bytes = 0            # served to FFmpeg
        self.network_bytes = 0    # fetched from the media host
        self.cache_bytes = 0      # served from the temporary copy
        self.total: int | None = None
        self.ctype = "application/octet-stream"
        self.cache: _Cache | None = None
        self._cache_dir, self._cache_max, self._min_free = cache_dir, cache_max_bytes, min_free_bytes
        self._lock = threading.Lock()
        proxy = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def setup(self):
                super().setup()
                try:  # don't let the proxy run megabytes ahead of what FFmpeg has actually read
                    self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 1 << 18)
                except OSError:
                    pass

            def do_HEAD(self):
                if self.path != proxy.path:
                    self.send_error(404)
                    return
                up = _Upstream(proxy.upstream, proxy.headers)
                try:
                    r = up.open("HEAD", self.headers.get("Range"))
                    self._head_from(r)
                    self.end_headers()
                except (http.client.HTTPException, OSError):
                    self.send_error(502)
                finally:
                    up.close()

            def _head_from(self, r, length: int | None = None):
                self.send_response(r.status)
                for k in ("Content-Type", "Content-Range", "Accept-Ranges", "Last-Modified", "ETag"):
                    if r.getheader(k):
                        self.send_header(k, r.getheader(k))
                cl = length if length is not None else r.getheader("Content-Length")
                if cl is not None:
                    self.send_header("Content-Length", str(cl))

            def _relay(self, r):
                """The host answered without a byte range (no range support, or an error): pass it through."""
                body_len = r.getheader("Content-Length")
                self._head_from(r)
                if body_len is None:
                    self.send_header("Connection", "close")
                    self.close_connection = True
                self.end_headers()
                while True:
                    b = r.read(1 << 16)
                    if not b:
                        break
                    proxy.network_bytes += len(b)
                    self.wfile.write(b)
                    proxy.bytes += len(b)

            def _window(self, up, pos, stop):
                last: Exception | None = None
                for attempt in range(3):
                    try:
                        r = up.open("GET", f"bytes={pos}-{stop}")
                        if r.status == 206 or attempt == 2 or r.status < 500:
                            return r
                        r.read()
                    except (http.client.HTTPException, OSError) as e:
                        last = e
                        up.close()
                    time.sleep(1 + attempt)
                raise _Abort(str(last))

            def _start(self, pos, end, ranged):
                self.send_response(206 if ranged else 200)
                self.send_header("Content-Type", proxy.ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(end - pos + 1))
                if ranged:
                    self.send_header("Content-Range", f"bytes {pos}-{end}/{proxy.total}")
                self.end_headers()

            def do_GET(self):
                if self.path != proxy.path:
                    self.send_error(404)
                    return
                rng = (self.headers.get("Range") or "").strip()
                m = re.fullmatch(r"bytes=(\d+)-(\d*)", rng)
                up = _Upstream(proxy.upstream, proxy.headers)
                started = False
                try:
                    if rng and not m:  # suffix or multi-range: not used by FFmpeg, pass through
                        self._relay(up.open("GET", rng))
                        return
                    pos = int(m.group(1)) if m else 0
                    want = int(m.group(2)) if m and m.group(2) else None
                    win = WINDOW_MIN
                    while True:
                        end = None
                        if proxy.total is not None:
                            end = proxy.total - 1 if want is None else min(want, proxy.total - 1)
                            if not started:
                                if pos > end:
                                    self.send_response(416)
                                    self.send_header("Content-Range", f"bytes */{proxy.total}")
                                    self.send_header("Content-Length", "0")
                                    self.end_headers()
                                    return
                                self._start(pos, end, bool(m))
                                started = True
                            if pos > end:
                                return
                        cache = proxy.cache
                        until, nxt = cache.span(pos) if cache else (None, None)
                        if until is not None:  # already fetched once: serve it from the temporary copy
                            n = min(until, end + 1) - pos
                            while n > 0:
                                b = cache.read(pos, min(1 << 16, n))
                                self.wfile.write(b)
                                proxy.bytes += len(b)
                                proxy.cache_bytes += len(b)
                                pos += len(b)
                                n -= len(b)
                            continue
                        stop = pos + win - 1
                        if end is not None:
                            stop = min(stop, end)
                        if nxt is not None:
                            stop = min(stop, nxt - 1)
                        r = self._window(up, pos, stop)
                        t = _total(r)
                        got = re.match(r"bytes\s+(\d+)-", r.getheader("Content-Range") or "")
                        if r.status != 206 or t is None or not got or int(got.group(1)) != pos:
                            if started:
                                raise _Abort(f"host answered {r.status} mid-stream")
                            self._relay(r)
                            return
                        if proxy.total is None:
                            with proxy._lock:
                                if proxy.total is None:
                                    proxy.total = t
                                    proxy.ctype = r.getheader("Content-Type") or proxy.ctype
                                    if (proxy._cache_dir is not None and t <= proxy._cache_max
                                            and shutil.disk_usage(proxy._cache_dir).free - t > proxy._min_free):
                                        proxy.cache = _Cache(proxy._cache_dir / ".source_cache", t)
                            cache = proxy.cache
                            end = proxy.total - 1 if want is None else min(want, proxy.total - 1)
                        if not started:
                            self._start(pos, end, bool(m))
                            started = True
                        gone = False
                        while True:
                            b = r.read(1 << 16)
                            if not b:
                                break
                            proxy.network_bytes += len(b)
                            if cache:
                                cache.write(pos, b)
                            if not gone:
                                try:
                                    self.wfile.write(b)
                                    proxy.bytes += len(b)
                                except (BrokenPipeError, ConnectionResetError):
                                    if not cache:
                                        raise
                                    gone = True  # FFmpeg moved on: finish this window into the copy, then stop
                            pos += len(b)
                        if gone:
                            return
                        win = min(win * 2, WINDOW_MAX if cache else WINDOW_MAX_NOCACHE)
                except (BrokenPipeError, ConnectionResetError):
                    pass  # FFmpeg stopped reading (seek or done): normal
                except (_Abort, http.client.HTTPException, OSError):
                    if not started:
                        try:
                            self.send_error(502)
                        except OSError:
                            pass
                    self.close_connection = True  # FFmpeg reconnects (-reconnect) and resumes at its offset
                finally:
                    up.close()

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.srv.server_address[1]}{self.path}"
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()

    def close(self) -> None:
        self.srv.shutdown()
        self.srv.server_close()
        if self.cache:
            self.cache.close()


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
        s = cfg.get("stream") or {}
        http_file = bool(re.match(r"https?://", url, re.I)) and not re.search(r"\.m3u8(\?|$)", self.public_url, re.I)
        # Every HTTP file goes through the local proxy: bounded range reads, one temporary copy, byte counts.
        # HLS playlists only when they need credentials (their segments are small, bounded reads already).
        self.proxy = (AuthProxy(url, headers, cache_dir=self.tmp,
                                cache_max_bytes=int(float(s.get("cache_max_gb", 6)) * 1e9),
                                min_free_bytes=int(float(s.get("cache_min_free_gb", 2)) * 1e9))
                      if (headers or SECRETISH.search(url) or http_file) else None)
        self.src = self.proxy.url if self.proxy else url
        self.info: dict = {}
        self.downloaded_bytes = 0  # temporary files written
        self.chunk = float(s.get("chunk_seconds", 600))
        self.retries = int(s.get("retries", 3))

    @property
    def network_bytes(self) -> int | None:
        """Bytes actually fetched from the media host (None when FFmpeg read it directly)."""
        return self.proxy.network_bytes if self.proxy else None

    @property
    def local_copy(self) -> bool:
        return bool(self.proxy and self.proxy.cache)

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
        log(f"Streaming analysis copy in {n} chunk(s) of {self.chunk / 60:.0f} min...")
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
            + (f" ({self.proxy.network_bytes / 1e6:.0f} MB fetched from the host"
               + (", kept in a temporary copy for the full-quality sections" if self.proxy.cache else "") + ")"
               if self.proxy else ""))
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
