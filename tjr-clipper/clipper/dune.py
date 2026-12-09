"""Dune: Awakening (Blood and Ice) captions: built and checked against the campaign brief.

    python -m clipper.dune caption --platform instagram --hook "Your first sandworm never gets less scary."
    python -m clipper.dune check FILE --platform youtube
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


def campaign() -> dict:
    return json.loads(CAMPAIGN.read_text())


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
# 1080x1920: the whole game screen, uncropped, full width; the streamer's face from their webcam
# below it; captions in the band between the two (never over a face or the game); hook, label and
# a one-line "what's at stake" chip above. The stream's own small webcam box inside the game is
# softened, because the face is already shown large below.
OW, OH = 1080, 1920
LABEL_Y, CHIP_Y, HOOK_Y = 196, 250, 372
GAME_TOP = 470
GAME_H = OW * 9 // 16                     # 607 -> 608 after rounding to even
GAME_H += GAME_H % 2
CAP_Y = GAME_TOP + GAME_H + 58             # caption band between the game and the face
CAM_TOP = GAME_TOP + GAME_H + 116


def _bg(frame: np.ndarray) -> np.ndarray:
    import cv2
    small = cv2.resize(frame, (OW // 16, OH // 16), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.5), (OW, OH), interpolation=cv2.INTER_LINEAR)
    dark = np.array([0x16, 0x14, 0x12], dtype=np.float32)
    return (bg.astype(np.float32) * 0.32 + dark * 0.68).astype(np.uint8)


def stream_frame(frame: np.ndarray, cam_box, cam_h: int, soften: list[int] | None) -> np.ndarray:
    import cv2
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
    out[GAME_TOP:GAME_TOP + GAME_H] = cv2.resize(game, (OW, GAME_H), interpolation=cv2.INTER_AREA)
    x, y, w, h = (int(round(v)) for v in cam_box)
    pw = min(OW, int(round(cam_h * w / h / 2)) * 2)  # whole webcam box: keep its shape, centred
    x0 = (OW - pw) // 2
    out[CAM_TOP:CAM_TOP + cam_h, x0:x0 + pw] = cv2.resize(frame[y:y + h, x:x + w], (pw, cam_h),
                                                          interpolation=cv2.INTER_CUBIC)
    # thin dark rules so the two panels read as separate pictures
    out[GAME_TOP - 3:GAME_TOP] = out[GAME_TOP + GAME_H:GAME_TOP + GAME_H + 3] = 10
    out[CAM_TOP - 3:CAM_TOP, x0:x0 + pw] = out[CAM_TOP + cam_h:CAM_TOP + cam_h + 3, x0:x0 + pw] = 10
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
    ass = work / (out_mp4.stem + ".ass")
    shown = thecut.write_ass(cw, ass, dur, clip["hook"], lambda t: CAP_Y, set(clip.get("emphasis", [])),
                             context=clip.get("context", ""), cards=cards,
                             hook_seconds=clip.get("hook_seconds", 3.2), label="DUNE: AWAKENING",
                             label_y=LABEL_Y, chip_y=CHIP_Y, hook_y=HOOK_Y, cap_size=62, max_words=3, max_chars=18)
    fonts = ROOT / "assets"
    vgraph = f"[0:v]ass='{_esc(ass)}':fontsdir='{_esc(fonts)}',format=yuv420p[v]"
    agraph = f"[1:a]{_loudnorm_filter(inter, -14)},aresample=48000[a]"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", "30",
           "-i", "-", "-i", str(inter), "-filter_complex", f"{vgraph};{agraph}", "-map", "[v]", "-map", "[a]",
           "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
           "-level", "4.1", "-r", "30", "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "-map_metadata", "-1", str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    cap = cv2.VideoCapture(str(inter))
    cw_, ch_ = clip["cam_box"][2:]
    if clip.get("cam_whole"):  # show the streamer's entire webcam box, uncropped
        track = np.tile(clip["cam_box"][:2], (n, 1)).astype(float)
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
            out = stream_frame(frame, (tx, ty, cw_, ch_), clip["cam_h"], clip.get("soften"))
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
    return {"frames": i, "duration_s": round(dur, 2), "subtitle_phrases": shown}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("caption")
    b.add_argument("--hook", required=True)
    b.add_argument("--platform", choices=PLATFORMS, required=True)
    c = sub.add_parser("check")
    c.add_argument("file")
    c.add_argument("--platform", choices=PLATFORMS, required=True)
    r = sub.add_parser("render", help="render clips from campaigns/dune_awakening/clips.json")
    r.add_argument("ids", nargs="*")
    a = ap.parse_args(argv)
    if a.cmd == "render":
        out = CLIP_DIR / "output"
        out.mkdir(parents=True, exist_ok=True)
        for clip in json.loads((CLIP_DIR / "clips.json").read_text())["clips"]:
            if a.ids and clip["id"] not in a.ids:
                continue
            info = render_stream(clip, out / f"{clip['id']}.mp4", out / f"{clip['id']}_cover.jpg", CLIP_DIR / "work")
            print(clip["id"], info["duration_s"], "s |", " / ".join(info["subtitle_phrases"]))
        return 0
    if a.cmd == "caption":
        text = build_caption(a.hook, a.platform)
        print(text)
        errs = check_caption(text, a.platform)
    else:
        errs = check_caption(Path(a.file).read_text(), a.platform)
    for e in errs:
        print("FAIL:", e, file=sys.stderr)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
