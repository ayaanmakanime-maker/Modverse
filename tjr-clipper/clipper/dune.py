"""Dune: Awakening (Blood and Ice) captions: built and checked against the campaign brief.

    python -m clipper.dune caption --platform instagram --hook "Your first sandworm never gets less scary."
    python -m clipper.dune check FILE --platform youtube
    python -m clipper.dune render --set wave2           # clips in campaigns/dune_awakening/wave2/clips.json
    python -m clipper.dune check FILE --platform instagram --campaign campaigns/dune_awakening_wave2.json
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CAMPAIGN = ROOT / "campaigns" / "dune_awakening.json"
CLIP_DIR = ROOT / "campaigns" / "dune_awakening"
PLATFORMS = ("instagram", "tiktok", "youtube")
MOVIE_WORDS = re.compile(r"\b(movie|film|villeneuve|chalamet|zendaya|legendary pictures|dune: part)", re.I)


def campaign(path: str | Path | None = None) -> dict:
    """Wave 1 by default; pass campaigns/dune_awakening_wave2.json (or --campaign) for Wave 2."""
    return json.loads(Path(path or CAMPAIGN).read_text())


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


# ------------------------------------------------------------------ stream clip render
# 1080x1920. Default ("game"): the whole game screen, uncropped and full width, centred, with the
# stream's own webcam box left where the streamer put it (one face cam, nothing blurred); the label,
# a one-line "what's at stake" chip and the hook above; subtitles below. Optional ("cam_panel": true):
# the game higher up and a second, larger face panel underneath.
OW, OH = 1080, 1920
GAME_H = OW * 9 // 16                     # 607 -> 608 after rounding to even
GAME_H += GAME_H % 2
LAYOUTS = {
    "game": {"label_y": 300, "chip_y": 354, "hook_y": 478, "game_top": 600, "cap_y": 600 + GAME_H + 84},
    "cam_panel": {"label_y": 196, "chip_y": 250, "hook_y": 372, "game_top": 470, "cap_y": 470 + GAME_H + 58,
                  "cam_top": 470 + GAME_H + 116},
}
GAME_TOP, CAP_Y, CAM_TOP = (LAYOUTS["cam_panel"][k] for k in ("game_top", "cap_y", "cam_top"))


def _bg(frame: np.ndarray) -> np.ndarray:
    import cv2
    small = cv2.resize(frame, (OW // 16, OH // 16), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.5), (OW, OH), interpolation=cv2.INTER_LINEAR)
    dark = np.array([0x16, 0x14, 0x12], dtype=np.float32)
    return (bg.astype(np.float32) * 0.32 + dark * 0.68).astype(np.uint8)


def stream_frame(frame: np.ndarray, cam_box=None, cam_h: int = 0, soften: list[int] | None = None,
                 layout: str = "cam_panel") -> np.ndarray:
    import cv2
    L = LAYOUTS[layout]
    gt = L["game_top"]
    out = _bg(frame)
    game = frame
    if soften:
        x, y, w, h = soften
        game = frame.copy()
        roi = game[y:y + h, x:x + w]
        # frosted panel: only the average colours survive, nothing of the person is readable
        k = cv2.resize(cv2.resize(roi, (3, 3), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_LINEAR)
        k = cv2.GaussianBlur(k, (0, 0), 25).astype(np.float32) * 0.55
        game[y:y + h, x:x + w] = k.astype(np.uint8)
    out[gt:gt + GAME_H] = cv2.resize(game, (OW, GAME_H), interpolation=cv2.INTER_AREA)
    out[gt - 3:gt] = out[gt + GAME_H:gt + GAME_H + 3] = 10   # thin dark rules frame the picture
    if layout != "cam_panel" or cam_box is None:
        return out
    ct = L["cam_top"]
    x, y, w, h = (int(round(v)) for v in cam_box)
    pw = min(OW, int(round(cam_h * w / h / 2)) * 2)  # whole webcam box: keep its shape, centred
    x0 = (OW - pw) // 2
    out[ct:ct + cam_h, x0:x0 + pw] = cv2.resize(frame[y:y + h, x:x + w], (pw, cam_h),
                                                interpolation=cv2.INTER_CUBIC)
    out[ct - 3:ct, x0:x0 + pw] = out[ct + cam_h:ct + cam_h + 3, x0:x0 + pw] = 10
    return out


def track_cam(inter: Path, area: list[int], size: tuple[int, int], n: int, every: int = 6) -> np.ndarray:
    """Per-frame webcam crop boxes (x, y) that keep the streamer's face centred as they lean,
    inside the webcam `area` only. Smoothed so the crop glides instead of twitching."""
    import cv2
    from .reframe import FaceDetector
    ax, ay, aw, ah = area
    w, h = size
    det, cap = FaceDetector(), cv2.VideoCapture(str(inter))
    ts, cx, cy, i = [], [], [], 0
    while i < n:
        ok, frame = cap.read()
        if not ok:
            break
        if i % every == 0:
            roi = frame[ay:ay + ah, ax:ax + aw]
            faces = [f for f in det.detect(cv2.resize(roi, (aw * 2, ah * 2))) if f[4] >= 0.6]
            if faces:
                x, y, fw, fh, _ = max(faces, key=lambda f: f[2] * f[3])
                ts.append(i)
                cx.append(ax + (x + fw / 2) / 2)
                cy.append(ay + (y + fh / 2) / 2)
        i += 1
    cap.release()
    frames = np.arange(n)
    if not ts:
        return np.tile([ax + (aw - w) / 2, ay + (ah - h) / 2], (n, 1))
    px = np.interp(frames, ts, cx) - w / 2
    py = np.interp(frames, ts, cy) - h * 0.55  # face a little below centre: headroom for hair
    k = 21  # ~0.7 s smoothing at 30 fps
    ker = np.ones(k) / k
    px = np.convolve(np.pad(px, k // 2, mode="edge"), ker, "valid")
    py = np.convolve(np.pad(py, k // 2, mode="edge"), ker, "valid")
    px = np.clip(px, ax, ax + aw - w)
    py = np.clip(py, ay, ay + ah - h)
    return np.stack([px, py], axis=1)


def _clean(w: str) -> str:
    return re.sub(r"(?i)\bshit", lambda m: m.group(0)[:2] + "*t", w)


def render_stream(clip: dict, out_mp4: Path, cover: Path, work: Path) -> dict:
    """Render one clip spec (see campaigns/dune_awakening/clips.json). Segments and word times are in
    VOD seconds; `offset` is the VOD time where the local source file starts."""
    import cv2
    from . import thecut
    from .render import _esc, _loudnorm_filter
    work.mkdir(parents=True, exist_ok=True)
    src, off = Path(clip["source"]), float(clip["offset"])
    segs = clip["segments"]
    inter = work / (out_mp4.stem + "_cut.mkv")
    thecut.cut_segments(src, [[s - off, e - off] for s, e in segs], inter, "30")
    words = json.loads(Path(clip["words"]).read_text())["words"]
    words = [{**w, "w": _clean(w["w"])} for w in words]
    cw = thecut.clip_words(words, segs, keep=clip.get("keep", []))  # keep: recogniser words just under the bar, read in context
    dur = sum(e - s for s, e in segs)
    n = int(round(dur * 30))
    cards = []
    for c in clip.get("cards", []):
        at = thecut.out_time(segs, c["at"])
        if at is not None:
            cards.append((at, c.get("for", 2.4), c["text"]))
    layout = "cam_panel" if clip.get("cam_panel") else "game"
    L = LAYOUTS[layout]
    ass = work / (out_mp4.stem + ".ass")
    shown = thecut.write_ass(cw, ass, dur, clip["hook"], lambda t: L["cap_y"], set(clip.get("emphasis", [])),
                             context=clip.get("context", ""), cards=cards,
                             hook_seconds=clip.get("hook_seconds", 3.2), label="DUNE: AWAKENING",
                             label_y=L["label_y"], chip_y=L["chip_y"], hook_y=L["hook_y"], cap_size=62, max_words=3, max_chars=18)
    fonts = ROOT / "assets"
    vgraph = f"[0:v]ass='{_esc(ass)}':fontsdir='{_esc(fonts)}',format=yuv420p[v]"
    extra, agraph, music = [], f"[1:a]{_loudnorm_filter(inter, -14)},aresample=48000[a]", None
    if clip.get("music"):  # CC0 track under the voices, ducked while anyone speaks (see assets/music/)
        from . import audio
        m = clip["music"]
        acfg = {"audio": {"music_enabled": True, "music_folder": "assets/music", "music_track": m["track"],
                          "music_level_lufs": m.get("level_lufs", -25), "music_duck": True, "sfx_enabled": False}}
        extra, agraph, info = audio.mix_graph(acfg, _loudnorm_filter(inter, -14), dur, [], 0, first_input=2)
        music = info["music"]
        if not music:
            raise RuntimeError(f"music track missing: {m['track']} (run assets/music/fetch_music.py)")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", "30",
           "-i", "-", "-i", str(inter), *extra, "-filter_complex", f"{vgraph};{agraph}", "-map", "[v]", "-map", "[a]",
           "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
           "-level", "4.1", "-r", "30", "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "-map_metadata", "-1", str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    cap = cv2.VideoCapture(str(inter))
    cw_, ch_ = clip["cam_box"][2:] if layout == "cam_panel" else (0, 0)
    if layout != "cam_panel" or clip.get("cam_whole"):  # fixed box (or no face panel at all)
        track = np.tile(clip["cam_box"][:2] if layout == "cam_panel" else [0, 0], (n, 1)).astype(float)
    else:
        track = track_cam(inter, clip.get("cam_area", clip["cam_box"]), (cw_, ch_), n)
    cover_at = thecut.out_time(segs, clip.get("cover_at", segs[0][0] + 1)) or 1.0
    i = 0
    try:
        while i < n:
            ok, frame = cap.read()
            if not ok:
                break
            tx, ty = track[min(i, len(track) - 1)]
            out = stream_frame(frame, (tx, ty, cw_, ch_), clip.get("cam_h", 0), clip.get("soften"), layout)
            if i == int(cover_at * 30):
                cv2.imwrite(str(cover), out, [cv2.IMWRITE_JPEG_QUALITY, 92])
            proc.stdin.write(out.tobytes())
            i += 1
    finally:
        cap.release()
        proc.stdin.close()
        err = proc.stderr.read().decode(errors="ignore")
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("encode failed: " + err[-800:])
    return {"frames": i, "duration_s": round(dur, 2), "subtitle_phrases": shown, "layout": layout, "music": music}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("caption")
    b.add_argument("--hook", required=True)
    b.add_argument("--platform", choices=PLATFORMS, required=True)
    b.add_argument("--campaign", help="campaign JSON (default: Wave 1)")
    c = sub.add_parser("check")
    c.add_argument("file")
    c.add_argument("--platform", choices=PLATFORMS, required=True)
    c.add_argument("--campaign", help="campaign JSON (default: Wave 1)")
    r = sub.add_parser("render", help="render clips from campaigns/dune_awakening/[SET/]clips.json")
    r.add_argument("ids", nargs="*")
    r.add_argument("--set", default="", help="clip set subfolder, e.g. wave2")
    a = ap.parse_args(argv)
    if a.cmd == "render":
        base = CLIP_DIR / a.set if a.set else CLIP_DIR
        out = base / "output"
        out.mkdir(parents=True, exist_ok=True)
        for clip in json.loads((base / "clips.json").read_text())["clips"]:
            if a.ids and clip["id"] not in a.ids:
                continue
            info = render_stream(clip, out / f"{clip['id']}.mp4", out / f"{clip['id']}_cover.jpg", base / "work")
            print(clip["id"], info["duration_s"], "s |", " / ".join(info["subtitle_phrases"]))
        return 0
    if a.cmd == "caption":
        camp = campaign(a.campaign)
        text = build_caption(a.hook, a.platform, camp)
        print(text)
        errs = check_caption(text, a.platform, camp)
    else:
        errs = check_caption(Path(a.file).read_text(), a.platform, campaign(a.campaign))
    for e in errs:
        print("FAIL:", e, file=sys.stderr)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
