"""ClipFarm x Gurudev (Art of Living): podcast clips from the three provided episodes.

    python -m clipper.gurudev render [ids]        # clips in campaigns/gurudev/clips.json
    python -m clipper.gurudev check FILE --platform instagram|youtube|x --host mayimbialik

Each clip is one complete idea (clean start, clean end), framed 9:16 with The Cut's renderer (close
shots follow the face, wide shots frame both people), his own words as subtitles, and a calm CC0
piano track kept low under his voice. The brief requires Gurudev on screen for at least half of
every clip; `gurudev_share` measures that on the rendered frames.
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
CAMPAIGN = ROOT / "campaigns" / "gurudev_artofliving.json"
CLIP_DIR = ROOT / "campaigns" / "gurudev"
PLATFORMS = ("instagram", "youtube", "x")
HOSTS = {"mayim": "#mayimbialik", "dave": "#daveasprey", "gervais": "#michaelgervais"}
FPS = {"mayim": "24000/1001", "dave": "30000/1001", "gervais": "24000/1001"}
# The brief rejects health claims ("this fixes anxiety", "this heals you") and ad-like wording.
CLAIMS = re.compile(r"\b(cures?|cured|heals?|healed|fix(es)?\s+(your\s+)?(anxiety|depression|stress)|treat(s|ment)?|"
                    r"guarantee\w*|miracle|buy now|sign up|link in bio|discount)\b", re.I)


def campaign() -> dict:
    return json.loads(CAMPAIGN.read_text())


def build_caption(line: str, platform: str, host: str, camp: dict | None = None) -> str:
    cap = (camp or campaign())["caption"]
    tag = cap["credit_by_platform"][platform]
    tags = " ".join(cap["required_hashtags"] + [HOSTS[host]])
    return "\n\n".join([line.strip().replace("{tag}", tag), cap["required_text"], tags])


def check_caption(text: str, platform: str, host: str, camp: dict | None = None) -> list[str]:
    cap = (camp or campaign())["caption"]
    errs, low = [], text.lower()
    names = cap["names_by_platform"][platform]
    if not any(n.lower() in low for n in names):
        errs.append(f"must say his name ({' / '.join(names)}) on {platform}")
    tag = cap["credit_by_platform"][platform]
    if not re.search(rf"{re.escape(tag)}(?![A-Za-z0-9_.])", text, re.I):
        errs.append(f"missing {tag}")
    for t in cap["required_hashtags"] + [HOSTS[host]]:
        if not re.search(rf"{re.escape(t.lower())}(?![a-z0-9_])", low):
            errs.append(f"missing {t}")
    others = [h for k, h in HOSTS.items() if k != host]
    for h in others:
        if h in low:
            errs.append(f"uses {h}, which belongs to another episode")
    if cap["required_text"] not in text:
        errs.append(f"missing the exact line: {cap['required_text']}")
    if CLAIMS.search(text):
        errs.append(f"health claim or ad wording ('{CLAIMS.search(text).group(0)}'): the brief rejects these")
    if re.search(r"https?://|www\.", low):
        errs.append("contains a link")
    return errs


def classify_shot(frame) -> str:
    """'guest' (Gurudev close-up: his white robe fills the lower middle of the frame), 'host'
    (close-up of a host: the hosts wear dark clothes in all three episodes) or 'wide' (both people
    in the shot). Checked on the episodes' contact sheets."""
    import cv2
    h, w = frame.shape[:2]
    hsv = cv2.cvtColor(frame[int(h * 0.6):, int(w * 0.3):int(w * 0.7)], cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 2] > 170) & (hsv[..., 1] < 50)).mean()
    dark = (hsv[..., 2] < 80).mean()
    if white > 0.4:
        return "guest"
    if dark > 0.5 and white < 0.05:
        return "host"
    return "wide"


def gurudev_share(source: Path, segments: list, step: float = 0.5) -> dict:
    """How much of the clip shows Gurudev, from the source shots inside the segments: his
    close-ups plus the wide two-shots (he is in those too). The brief asks for at least 50%."""
    import cv2
    cap = cv2.VideoCapture(str(source))
    counts = {"guest": 0, "host": 0, "wide": 0}
    for s, e in segments:
        t = s
        while t < e:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, f = cap.read()
            if ok:
                counts[classify_shot(f)] += 1
            t += step
    cap.release()
    tot = max(1, sum(counts.values()))
    return {"visible": round((counts["guest"] + counts["wide"]) / tot, 3),
            "close_up": round(counts["guest"] / tot, 3), "host_close_up": round(counts["host"] / tot, 3)}


def _mix_music(video: Path, track: Path, out: Path, level_lufs: float = -27.0) -> dict:
    """Lay a calm CC0 track under the voice, ducked whenever he speaks; video is copied untouched."""
    from .audio import _loudness, track_info
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(video)], capture_output=True, text=True, check=True).stdout)
    lufs = _loudness(track)
    gain = (level_lufs - lufs) if lufs is not None else -20.0
    fade = max(0.0, dur - 1.5)
    graph = (f"[0:a]asplit=2[v][k];[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur:.3f},"
             f"asetpts=PTS-STARTPTS,volume={gain:.1f}dB,afade=t=in:d=1.0,afade=t=out:st={fade:.3f}:d=1.5[m0];"
             f"[m0][k]sidechaincompress=threshold=0.04:ratio=4:attack=40:release=700[m];"
             f"[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(track), "-filter_complex", graph,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-map_metadata", "-1", str(out)], check=True)
    ti = track_info(track)
    return {"file": track.name, "title": ti.get("title"), "author": ti.get("author"), "license": ti.get("license"),
            "source": ti.get("source"), "gain_db": round(gain, 1), "level_lufs": level_lufs, "ducked": True}


def render_clip(clip: dict, out_dir: Path, work: Path) -> dict:
    from . import thecut
    ep = clip["episode"]
    words = json.loads(Path(clip["words"]).read_text())["words"]
    drop = {round(t, 2) for t in clip.get("drop", [])}  # words the cross-check could not confirm: left out
    words = [w for w in words if round(w["s"], 2) not in drop]
    cw = thecut.clip_words(words, clip["segments"], keep=clip.get("keep", []))
    # Gurudev sits high in every shot: text never goes on his face (hook under the beard, or a title band);
    # wide two-shots show as a fitted panel (a centred 9:16 crop there showed only legs)
    cand = {"layout": "auto", "hook_y": 1250, "caption_y": 1430, **clip, "label": "GURUDEV SRI SRI RAVI SHANKAR"}
    if clip.get("title"):  # you asked (2026-12-15): a title on top for the whole clip, never over his face.
        # A charcoal band holds the title, his name and the podcast; the picture sits under it.
        cand.update({"title_band": 560, "title_y": 305, "title_size": 80, "label_y": 462, "chip_y": 516, "caption_y": 1480,
                     "hook": ""})
    silent = work / f"{clip['id']}_voice.mp4"
    info = thecut.render(Path(clip["source"]), cand, cw, silent, out_dir / f"{clip['id']}_cover.jpg", work,
                         fps=FPS[ep])
    out = out_dir / f"{clip['id']}.mp4"
    info["music"] = _mix_music(silent, ROOT / "assets" / "music" / clip["music"], out, clip.get("music_lufs", -27.0))
    silent.unlink(missing_ok=True)
    info["gurudev_on_screen"] = gurudev_share(Path(clip["source"]), clip["segments"])
    return info


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render")
    r.add_argument("ids", nargs="*")
    c = sub.add_parser("check")
    c.add_argument("file")
    c.add_argument("--platform", choices=PLATFORMS, required=True)
    c.add_argument("--host", choices=sorted(HOSTS), required=True)
    a = ap.parse_args(argv)
    if a.cmd == "check":
        errs = check_caption(Path(a.file).read_text(), a.platform, a.host)
        for e in errs:
            print("FAIL:", e, file=sys.stderr)
        return 1 if errs else 0
    out = CLIP_DIR / "output"
    out.mkdir(parents=True, exist_ok=True)
    for clip in json.loads((CLIP_DIR / "clips.json").read_text())["clips"]:
        if a.ids and clip["id"] not in a.ids:
            continue
        info = render_clip(clip, out, CLIP_DIR / "work")
        print(clip["id"], info["duration_s"], "s | Gurudev on screen", info["gurudev_on_screen"],
              "|", info["layouts"], "|", " / ".join(info["subtitle_phrases"]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
