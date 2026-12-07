"""Source adapters and the stream engine against local fake APIs (no credentials, no network).

YouTube Data API, Twitch Helix, Google Drive and a direct feed are imitated on 127.0.0.1 with the
response shapes their documentation gives. Real-service behaviour still needs your own keys: see
docs/MULTI_PLATFORM.md.
"""
from __future__ import annotations

import http.server
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import unittest
import urllib.parse
from pathlib import Path

from clipper import adapters, env, streams
from clipper.adapters import base, direct, gdrive, library, twitch, youtube
from clipper.adapters.base import AdapterError, Ledger, NeedsCredentials

TMP = Path(tempfile.mkdtemp(prefix="adapters_test_"))
SECRET = "s3cr3t-token"


def make_video(path: Path, seconds: int = 30, audio: bool = True) -> Path:
    args = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc2=s=640x360:r=25:d={seconds}"]
    if audio:
        args += ["-f", "lavfi", "-i", f"sine=frequency=440:d={seconds}", "-c:a", "aac"]
    args += ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-shortest", str(path)]
    subprocess.run(args, check=True)
    return path


VIDEO = make_video(TMP / "v.mp4")
SILENT = make_video(TMP / "silent.mp4", 5, audio=False)


class S:
    calls: list = []
    fail: dict = {}          # path regex -> [status, ...] returned in order before succeeding
    served = 0


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _j(self, obj, code=200, headers=None):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _file(self, f: Path, head=False):
        size = f.stat().st_size
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        a, b = 0, size - 1
        if m:
            a = int(m.group(1) or 0)
            b = min(size - 1, int(m.group(2))) if m.group(2) else size - 1
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(b - a + 1)); self.end_headers()
        if head:
            return
        with open(f, "rb") as fh:
            fh.seek(a)
            data = fh.read(b - a + 1)
        try:
            self.wfile.write(data)
            S.served += len(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_HEAD(self):
        self.do_GET(head=True)

    def do_POST(self):
        self.do_GET(post=True)

    def do_GET(self, head=False, post=False):
        u = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        p = u.path
        S.calls.append((p, q, dict(self.headers)))
        for rx, codes in list(S.fail.items()):
            if re.search(rx, p) and codes:
                code = codes.pop(0)
                return self._j({"error": {"message": "injected"}}, code, {"Retry-After": "0"})
        # ---- YouTube Data API v3
        if p.startswith("/yt/"):
            if q.get("key") != "YTKEY":
                return self._j({"error": {"message": "API key not valid"}}, 400)
            if p == "/yt/channels":
                return self._j({"items": [{"id": "UCabc", "snippet": {"title": "Creator", "customUrl": "@creator"},
                                           "contentDetails": {"relatedPlaylists": {"uploads": "UUabc"}}}]})
            if p == "/yt/playlistItems":
                return self._j({"items": [{"contentDetails": {"videoId": v}} for v in ("vid1", "vid2", "live1")]})
            if p == "/yt/videos":
                mk = lambda i, live="none", dur="PT1H2M3S": {"id": i, "snippet": {"title": f"Video {i}", "publishedAt": "2026-12-01T10:00:00Z",
                                                                                 "liveBroadcastContent": live},
                                                             "contentDetails": {"duration": dur}, "statistics": {"viewCount": "1500", "likeCount": "40"}}
                return self._j({"items": [mk("vid1"), mk("vid2", dur="PT45S"), mk("live1", "live")]})
            if p == "/yt/commentThreads":
                c = lambda t, likes: {"snippet": {"topLevelComment": {"snippet": {"textOriginal": t, "likeCount": likes}}}}
                return self._j({"items": [c("3:41 had me crying", 25), c("the part at 1:02:10 lol", 4), c("no timestamp", 99)]})
        # ---- Twitch
        if p == "/oauth2/token" and post:
            return self._j({"access_token": "apptok", "expires_in": 3600, "token_type": "bearer"})
        if p.startswith("/helix/"):
            if self.headers.get("Client-Id") != "cid":
                return self._j({"message": "missing client id"}, 401)
            auth = self.headers.get("Authorization")
            if p == "/helix/clips/downloads":
                if auth != "Bearer usertok":
                    return self._j({"message": "user token required"}, 401)
                return self._j({"data": [{"clip_id": q["clip_id"], "landscape_download_url": f"http://127.0.0.1:{PORT}/media/clip.mp4",
                                          "portrait_download_url": None}]})
            if auth != "Bearer apptok":
                return self._j({"message": "bad token"}, 401)
            if p == "/helix/users":
                return self._j({"data": [{"id": "777", "login": q["login"], "display_name": "Gamer"}]})
            if p == "/helix/videos":
                return self._j({"data": [{"id": "v900", "title": "Big stream", "url": "https://www.twitch.tv/videos/v900",
                                          "published_at": "2026-12-01T00:00:00Z", "duration": "3h2m1s", "view_count": 9000}]})
            if p == "/helix/clips":
                if q.get("after") == "page2":
                    return self._j({"data": [{"id": "c3", "title": "third", "video_id": "", "vod_offset": None, "duration": 20.0,
                                              "view_count": 10, "created_at": "2026-12-01T03:00:00Z", "url": "u3"}], "pagination": {}})
                return self._j({"data": [
                    {"id": "c1", "title": "insane play", "video_id": "v900", "vod_offset": 600, "duration": 30.0, "view_count": 5000,
                     "created_at": "2026-12-01T01:00:00Z", "url": "u1"},
                    {"id": "c2", "title": "rage", "video_id": "v900", "vod_offset": 3000, "duration": 20.0, "view_count": 50,
                     "created_at": "2026-12-01T02:00:00Z", "url": "u2"}], "pagination": {"cursor": "page2"}})
        # ---- Google Drive v3
        if p.startswith("/drive/"):
            if self.headers.get("Authorization") != f"Bearer {SECRET}" and q.get("key") != "DRIVEKEY":
                return self._j({"error": {"message": "unauthorised"}}, 401)
            if p == "/drive/files":
                return self._j({"files": [{"id": "f1", "name": "vid1 raw.mp4", "mimeType": "video/mp4", "size": str(VIDEO.stat().st_size),
                                           "createdTime": "2026-12-02T00:00:00Z", "videoMediaMetadata": {"durationMillis": "30000"}}]})
            if p == "/drive/files/f1" and q.get("alt") == "media":
                return self._file(VIDEO, head)
            if p == "/drive/files/f1":
                return self._j({"id": "f1", "name": "vid1 raw.mp4", "mimeType": "video/mp4"})
        # ---- direct
        if p == "/feed.json":
            return self._j({"items": [{"url": f"http://127.0.0.1:{PORT}/media/v.mp4", "title": "Episode 1",
                                       "published_at": "2026-12-03T00:00:00Z"}]})
        if p == "/feed.xml":
            x = (f'<?xml version="1.0"?><rss><channel><item><title>Ep 2</title><pubDate>Tue, 01 Dec 2026 00:00:00 GMT</pubDate>'
                 f'<enclosure url="http://127.0.0.1:{PORT}/media/v.mp4" type="video/mp4"/></item>'
                 f'<item><title>Audio only</title><enclosure url="http://127.0.0.1:{PORT}/a.mp3"/></item></channel></rss>').encode()
            self.send_response(200); self.send_header("Content-Length", str(len(x))); self.end_headers(); self.wfile.write(x)
            return
        if p in ("/media/v.mp4", "/media/clip.mp4"):
            return self._file(VIDEO, head)
        if p == "/private/v.mp4":
            if self.headers.get("Authorization") != f"Bearer {SECRET}":
                self.send_response(401); self.end_headers(); return
            return self._file(VIDEO, head)
        if p == "/media/silent.mp4":
            return self._file(SILENT, head)
        if p == "/redir/v.mp4":  # a signed-download style redirect to another host
            if self.headers.get("Authorization") != f"Bearer {SECRET}":
                self.send_response(401); self.end_headers(); return
            self.send_response(302); self.send_header("Location", f"http://localhost:{PORT}/open/v.mp4")
            self.send_header("Content-Length", "0"); self.end_headers()
            return
        if p == "/open/v.mp4":
            return self._file(VIDEO, head)
        if p == "/drm.m3u8":
            x = b"#EXTM3U\n#EXT-X-KEY:METHOD=SAMPLE-AES,URI=\"skd://key\",KEYFORMAT=\"com.apple.streamingkeydelivery\"\n#EXTINF:4,\nseg.ts\n"
            self.send_response(200); self.send_header("Content-Length", str(len(x))); self.end_headers(); self.wfile.write(x)
            return
        self._j({"error": "no route " + p}, 404)


SRV = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
PORT = SRV.server_port
threading.Thread(target=SRV.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{PORT}"
youtube.API, gdrive.API = f"{B}/yt", f"{B}/drive"
twitch.HELIX, twitch.TOKEN_URL = f"{B}/helix", f"{B}/oauth2/token"

CAMP = {"id": "t", "approved_sources": {"youtube_handles": ["@creator"], "twitch_logins": ["gamer"],
                                        "drive_folders": ["FOLDER"], "direct_hosts": ["127.0.0.1"], "kick_channels": []}}


def setenv(**kv):
    for k in env.KNOWN:
        os.environ.pop(k, None)
    os.environ.update(kv)
    twitch._app.clear()


class Adapters(unittest.TestCase):
    def setUp(self):
        S.calls.clear(); S.fail.clear()
        setenv()

    def test_youtube_discovery_and_quota(self):
        with self.assertRaises(NeedsCredentials):
            youtube.discover(CAMP, {"channel": "@creator"})
        setenv(YOUTUBE_API_KEY="YTKEY")
        led = Ledger(TMP / "q.json", {"youtube": 100})
        items = youtube.discover(CAMP, {"channel": "@creator", "media": "campaign_library"}, led)
        self.assertEqual([i.item_id for i in items], ["vid1", "vid2"], "live broadcasts are skipped")
        self.assertEqual(items[0].duration, 3723); self.assertEqual(items[1].kind, "short")
        self.assertEqual(items[0].media_status, "needs_authorised_media")
        self.assertEqual(items[0].stats["viewCount"], 1500)
        self.assertEqual(led.used("youtube"), 3, "channels + playlistItems + videos = 3 units")
        self.assertNotIn("search", " ".join(c[0] for c in S.calls), "search.list (100 units) is never used")
        self.assertEqual(S.calls[0][1]["forHandle"], "@creator")
        hints = youtube.engagement_hints("vid1", led)
        self.assertEqual(sorted(h["t"] for h in hints), [221.0, 3730.0])
        with self.assertRaises(AdapterError):
            youtube.discover(CAMP, {"channel": "@someoneelse"}, led)

    def test_youtube_quota_budget_stops_calls(self):
        setenv(YOUTUBE_API_KEY="YTKEY")
        led = Ledger(None, {"youtube": 2})
        with self.assertRaises(AdapterError):
            youtube.discover(CAMP, {"channel": "@creator"}, led)

    def test_twitch_helix_discovery(self):
        with self.assertRaises(NeedsCredentials):
            twitch.discover(CAMP, {"channel": "gamer"})
        setenv(TWITCH_CLIENT_ID="cid", TWITCH_CLIENT_SECRET="sec")
        items = twitch.discover(CAMP, {"channel": "gamer", "media": "twitch_clips"})
        vods = [i for i in items if i.kind == "vod"]
        clips = [i for i in items if i.kind == "clip"]
        self.assertEqual(len(vods), 1); self.assertEqual(vods[0].duration, 10921)
        self.assertEqual(vods[0].media_status, "needs_authorised_media")
        self.assertEqual(sorted(h["t"] for h in vods[0].hints), [615.0, 3010.0], "clip offsets become moment hints")
        self.assertGreater(max(h["weight"] for h in vods[0].hints), min(h["weight"] for h in vods[0].hints))
        self.assertEqual(len(clips), 3, "clips are paginated")
        self.assertTrue(all(c.media_status == "needs_authorised_media" for c in clips), "no editor token: no clip files")
        tokens = [c for c in S.calls if c[0] == "/oauth2/token"]
        self.assertEqual(len(tokens), 1, "the app token is cached")
        med, why = adapters.resolve_media(CAMP, clips[0], [])
        self.assertIsNone(med); self.assertIn("TWITCH_USER_TOKEN", why)
        with self.assertRaises(AdapterError):
            twitch.discover(CAMP, {"channel": "notapproved"})

    def test_twitch_clip_download_with_editor_token(self):
        setenv(TWITCH_CLIENT_ID="cid", TWITCH_CLIENT_SECRET="sec", TWITCH_USER_TOKEN="usertok", TWITCH_EDITOR_ID="42")
        items = twitch.discover(CAMP, {"channel": "gamer", "media": "twitch_clips"})
        clip = next(i for i in items if i.kind == "clip")
        self.assertEqual(clip.media_status, "ready")
        med, _ = adapters.resolve_media(CAMP, clip, [])
        self.assertTrue(med.url.endswith("/media/clip.mp4"))
        call = next(c for c in S.calls if c[0] == "/helix/clips/downloads")
        self.assertEqual(call[1]["editor_id"], "42"); self.assertEqual(call[1]["broadcaster_id"], "777")

    def test_retries_on_429_and_stops_on_401(self):
        setenv(YOUTUBE_API_KEY="YTKEY")
        S.fail[r"/yt/channels"] = [429, 503]
        items = youtube.discover(CAMP, {"channel": "@creator"})
        self.assertEqual(len(items), 2)
        S.fail[r"/yt/channels"] = [401]
        n = len(S.calls)
        with self.assertRaises(AdapterError):
            youtube.discover(CAMP, {"channel": "@creator"})
        self.assertEqual(len(S.calls) - n, 1, "auth errors are not retried")

    def test_drive_folder_token_never_in_url(self):
        with self.assertRaises(NeedsCredentials):
            gdrive.discover(CAMP, {"folder_id": "FOLDER"})
        setenv(GOOGLE_DRIVE_TOKEN=SECRET)
        items = gdrive.discover(CAMP, {"folder_id": "FOLDER"})
        self.assertEqual(items[0].duration, 30.0); self.assertEqual(items[0].media_status, "ready")
        med, _ = adapters.resolve_media(CAMP, items[0], [])
        self.assertNotIn(SECRET, med.url); self.assertEqual(med.headers["Authorization"], f"Bearer {SECRET}")
        self.assertNotIn(SECRET, json.dumps(med.public()))
        with self.assertRaises(AdapterError):
            gdrive.discover(CAMP, {"folder_id": "OTHER"})
        setenv(GOOGLE_DRIVE_API_KEY="DRIVEKEY")
        self.assertIn("key=DRIVEKEY", gdrive.media(items[0]).url)
        self.assertNotIn("DRIVEKEY", base.scrub(gdrive.media(items[0]).url))

    def test_direct_feeds_and_host_approval(self):
        a = direct.discover(CAMP, {"feed": f"{B}/feed.json"})
        b = direct.discover(CAMP, {"feed": f"{B}/feed.xml"})
        self.assertEqual([i.title for i in a], ["Episode 1"])
        self.assertEqual([i.title for i in b], ["Ep 2"], "non-video enclosures are ignored")
        with self.assertRaises(AdapterError):
            direct.discover(CAMP, {"urls": ["https://evil.example.net/x.mp4"]})

    def test_library_matches_discovered_videos(self):
        lib = TMP / "lib"
        lib.mkdir(exist_ok=True)
        shutil.copy(VIDEO, lib / "vid1 - creator stream.mp4")
        (TMP / "m.json").write_text(json.dumps({"items": [{"path": str(VIDEO), "title": "VOD", "twitch_video_id": "v900"}]}))
        items = library.discover(CAMP, {"path": str(lib)}) + library.discover(CAMP, {"manifest": str(TMP / "m.json")})
        setenv(YOUTUBE_API_KEY="YTKEY")
        yt = youtube.discover(CAMP, {"channel": "@creator"})
        med, why = adapters.resolve_media(CAMP, yt[0], items)
        self.assertEqual(med.kind, "file"); self.assertIn("vid1", med.url); self.assertIn("authorised copy", med.evidence)
        med2, why2 = adapters.resolve_media(CAMP, yt[1], items)
        self.assertIsNone(med2); self.assertIn("vid2", why2)
        setenv(TWITCH_CLIENT_ID="cid", TWITCH_CLIENT_SECRET="sec")
        vod = next(i for i in twitch.discover(CAMP, {"channel": "gamer"}) if i.kind == "vod")
        self.assertEqual(adapters.resolve_media(CAMP, vod, items)[0].url, str(VIDEO))

    def test_env_file_must_be_private(self):
        f = TMP / "envfile"
        f.write_text("YOUTUBE_API_KEY=fromfile\n")
        os.chmod(f, 0o644)
        with self.assertRaises(env.InsecureEnvFile):
            env.load(f)
        os.chmod(f, 0o600)
        setenv()
        self.assertEqual(env.load(f), ["YOUTUBE_API_KEY"])
        self.assertEqual(env.get("YOUTUBE_API_KEY"), "fromfile")
        os.environ["YOUTUBE_API_KEY"] = "exported"
        env.load(f)
        self.assertEqual(env.get("YOUTUBE_API_KEY"), "exported", "an exported variable wins")
        self.assertNotIn("exported", json.dumps(env.describe()))


class StreamEngine(unittest.TestCase):
    cfg = {"stream": {"chunk_seconds": 10, "retries": 2}, "download": {"max_height": 1080}}

    def test_chunked_analysis_and_sections_through_auth_proxy(self):
        tmp = TMP / "run1"
        r = streams.StreamRemote(f"{B}/private/v.mp4", self.cfg, tmp, headers={"Authorization": f"Bearer {SECRET}"},
                                 title="t", item_id="x")
        self.assertNotIn(SECRET, r.src, "ffmpeg is given a localhost URL, never the token")
        info = r.probe()
        self.assertAlmostEqual(info["duration"], 30, delta=0.5)
        r.permission_check()
        a = r.fetch_audio()
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(a)],
                                 capture_output=True, text=True).stdout)
        self.assertAlmostEqual(d, 30, delta=1.0)
        self.assertEqual(list(tmp.glob("chunk_*")), [], "chunks are deleted after joining")
        sec = r.fetch_section(10, 15, "s1")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(sec)],
                                 capture_output=True, text=True).stdout)
        self.assertAlmostEqual(d, 5, delta=0.5)
        r.close()
        streams.cleanup(tmp)
        self.assertFalse(tmp.exists())

    def _ranges(self, path):
        return [c[2].get("Range") for c in S.calls if c[0] == path]

    def test_file_crosses_the_network_once(self):
        S.calls.clear(); S.served = 0
        tmp = TMP / "run_once"
        r = streams.StreamRemote(f"{B}/private/v.mp4", self.cfg, tmp, headers={"Authorization": f"Bearer {SECRET}"})
        r.probe(); r.fetch_audio()
        self.assertTrue(r.local_copy)
        after_analysis = S.served
        r.fetch_section(10, 15, "a"); r.fetch_section(20, 26, "b")
        size = VIDEO.stat().st_size
        self.assertEqual(S.served, after_analysis, "sections come from the temporary copy, not the network")
        self.assertLessEqual(S.served, size + 65536)
        self.assertEqual(r.network_bytes, S.served)
        rngs = self._ranges("/private/v.mp4")
        self.assertTrue(rngs and all(re.fullmatch(r"bytes=\d+-\d+", x or "") for x in rngs),
                        f"every request to the host is a bounded range: {rngs}")
        r.close()
        self.assertFalse((tmp / ".source_cache").exists(), "the temporary copy is deleted on close")
        streams.cleanup(tmp)

    def test_without_local_copy_reads_are_bounded_windows(self):
        S.calls.clear(); S.served = 0
        cfg = {**self.cfg, "stream": {**self.cfg["stream"], "cache_max_gb": 0}}
        r = streams.StreamRemote(f"{B}/media/v.mp4", cfg, TMP / "run_nocache")
        r.probe()
        sec = r.fetch_section(10, 15, "s")
        self.assertFalse(r.local_copy)
        self.assertGreater(sec.stat().st_size, 0)
        for x in self._ranges("/media/v.mp4"):
            a, b = map(int, re.fullmatch(r"bytes=(\d+)-(\d+)", x).groups())
            self.assertLessEqual(b - a + 1, streams.WINDOW_MAX_NOCACHE)
        r.close(); streams.cleanup(TMP / "run_nocache")

    def test_redirect_to_another_host_drops_the_token(self):
        S.calls.clear()
        r = streams.StreamRemote(f"{B}/redir/v.mp4", self.cfg, TMP / "run_redir", headers={"Authorization": f"Bearer {SECRET}"})
        info = r.probe()
        self.assertAlmostEqual(info["duration"], 30, delta=0.5)
        opened = [c for c in S.calls if c[0] == "/open/v.mp4"]
        self.assertTrue(opened)
        self.assertFalse(any("Authorization" in c[2] for c in opened), "credentials stay with the original host")
        r.close(); streams.cleanup(TMP / "run_redir")

    def test_wrong_or_missing_token_is_refused_not_bypassed(self):
        r = streams.StreamRemote(f"{B}/private/v.mp4", self.cfg, TMP / "run2", headers={"Authorization": "Bearer wrong"})
        with self.assertRaises(Exception) as e:
            r.probe()
        self.assertIn("Nothing was bypassed", str(e.exception))
        self.assertNotIn("wrong", str(e.exception))
        r.close()

    def test_drm_and_audioless_media_are_skipped(self):
        r = streams.StreamRemote(f"{B}/drm.m3u8", self.cfg, TMP / "run3")
        with self.assertRaises(Exception) as e:
            r.probe()
        self.assertIn("DRM", str(e.exception))
        r2 = streams.StreamRemote(f"{B}/media/silent.mp4", self.cfg, TMP / "run4")
        r2.probe()
        with self.assertRaises(Exception) as e:
            r2.permission_check()
        self.assertIn("no audio", str(e.exception))

    def test_headers_pass_once_through_env(self):
        os.environ["CLIPPER_MEDIA_HEADERS"] = json.dumps({"Authorization": "Bearer x"})
        self.assertEqual(streams.headers_from_env(), {"Authorization": "Bearer x"})
        self.assertNotIn("CLIPPER_MEDIA_HEADERS", os.environ)


if __name__ == "__main__":
    unittest.main()
