"""Background music bed and sound effects.

Music: a licensed track you put in assets/music/ is level-matched, faded in and out,
and ducked automatically whenever TJR speaks, so his voice always stays on top.
SFX: a soft whoosh on punch-in jump cuts only, kept quiet and spaced out.
The whoosh is synthesized from filtered noise by FFmpeg (no samples, no AI, no license
needed); put your own whoosh*.wav files in assets/sfx/ to use them instead.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from .util import TOOL_DIR, run

AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}


def _folder(cfg: dict, key: str) -> Path:
    p = Path(cfg["audio"][key]).expanduser()
    return p if p.is_absolute() else TOOL_DIR / p


def ensure_sfx(cfg: dict) -> list[Path]:
    folder = _folder(cfg, "sfx_folder")
    folder.mkdir(parents=True, exist_ok=True)
    files = sorted(f for f in folder.iterdir() if f.suffix.lower() in AUDIO_EXT and f.stem.lower().startswith("whoosh"))
    if files:
        return files
    out = folder / "whoosh_soft.wav"
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anoisesrc=d=0.65:c=pink:a=0.6:seed=7",
         "-af", "highpass=f=350,lowpass=f=4500,afade=t=in:st=0:d=0.42:curve=exp,afade=t=out:st=0.42:d=0.23,"
                "aecho=0.6:0.4:40:0.25",
         "-ar", "48000", "-ac", "2", str(out)])
    return [out]


MOODS = ("chill", "hype", "tense", "inspiring")


def _tracks(folder: Path) -> list[Path]:
    return sorted(f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in AUDIO_EXT) if folder.is_dir() else []


def track_info(path: Path) -> dict:
    """Per-track notes from assets/music/tracks.json (licence, credit, where the music starts)."""
    manifest = path.parent / "tracks.json"
    if not manifest.exists():  # assets/music/<mood>/track.m4a, incl. campaign-only folders such as dune/
        manifest = path.parent.parent / "tracks.json"
    if manifest.exists():
        for t in json.loads(manifest.read_text()).get("tracks", []):
            if t.get("file") == path.name:
                return t
    return {}


def pick_music(cfg: dict, index: int, mood: str | None = None) -> Path | None:
    """Theme-matched track: assets/music/<mood>/ when the clip has a mood, else any track."""
    a = cfg["audio"]
    if not a.get("music_enabled"):
        return None
    folder = _folder(cfg, "music_folder")
    folder.mkdir(parents=True, exist_ok=True)
    if a.get("music_track"):
        p = Path(a["music_track"]).expanduser()
        p = p if p.is_absolute() else folder / p
        return p if p.exists() else None
    tracks = _tracks(folder / mood) if mood else []
    if not tracks:
        tracks = _tracks(folder) or [t for m in MOODS for t in _tracks(folder / m)]
    if not tracks:
        return None
    return tracks[index % len(tracks)] if (a.get("music_rotate") or mood) else tracks[0]


MOOD_RULES = {
    "tense": [r"\bliquidat", r"\bstop(ped)? out\b", r"\blos(e|t|ing)\b", r"\bdown \$?\d", r"\bno way\b",
              r"\bscared\b", r"\bfat finger", r"\bhorrible\b", r"\brisk", r"\bpray", r"\bdump"],
    "hype": [r"\blet'?s go\b", r"\bup \$?\d", r"\bprofit", r"\bprint", r"\bracks\b", r"\bwin(ning|ner)?\b",
             r"\bpaid\b", r"\bsend it\b", r"\bbanger\b", r"!"],
    "inspiring": [r"\bdisciplin", r"\bconsisten", r"\bdream", r"\bwork (hard|ethic)\b", r"\bgrind",
                  r"\bpatien", r"\bmindset\b", r"\bnever give up\b", r"\bgoals?\b", r"\bbelieve\b"],
}


def mood_of(text: str, topic: str = "") -> str:
    """Music mood for a clip from TJR's words: tense (losses, risk), hype (wins), inspiring
    (discipline/mindset) or chill (stories, lifestyle, everything else)."""
    t = text.lower()
    scores = {m: sum(len(re.findall(p, t)) for p in pats) for m, pats in MOOD_RULES.items()}
    if topic in ("discipline and motivation", "trading psychology"):
        scores["inspiring"] += 2
    if topic in ("lifestyle", "personal story"):
        return "chill" if scores["tense"] < 3 else "tense"
    best = max(scores, key=scores.get)
    return best if scores[best] >= 2 else "chill"


def _loudness(path: Path) -> float | None:
    cache = path.parent / ".levels.json"
    data = json.loads(cache.read_text()) if cache.exists() else {}
    key = f"{path.name}:{int(path.stat().st_mtime)}"
    if key in data:
        return data[key]
    res = subprocess.run(["ffmpeg", "-hide_banner", "-t", "120", "-i", str(path), "-vn",
                          "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.S)
    if not m:
        return None
    val = json.loads(m.group(0))["input_i"]
    lufs = None if val in ("-inf", "inf") else float(val)
    data[key] = lufs
    cache.write_text(json.dumps(data, indent=1))
    return lufs


def _rms_db(path: Path) -> float:
    cache = path.parent / ".levels.json"
    data = json.loads(cache.read_text()) if cache.exists() else {}
    key = f"rms:{path.name}:{int(path.stat().st_mtime)}"
    if key not in data:
        res = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "astats=metadata=0", "-f", "null", "-"],
                             capture_output=True, text=True)
        vals = re.findall(r"RMS level dB: (-?[\d.]+|-inf)", res.stderr)
        data[key] = float(vals[-1]) if vals and vals[-1] != "-inf" else -30.0
        cache.write_text(json.dumps(data, indent=1))
    return data[key]


def mix_graph(cfg: dict, voice_filter: str, duration: float, punch_times: list[float],
              clip_index: int, first_input: int, mood: str | None = None, music_start: float = 0.0,
              transitions: list[float] | None = None) -> tuple[list[str], str, dict]:
    """Return (extra ffmpeg input args, filter_complex audio part ending in [a], info)."""
    a = cfg["audio"]
    inputs: list[str] = []
    parts = [f"[1:a]{voice_filter},aresample=48000,aformat=channel_layouts=stereo"]
    mix = ["[voice]"]
    info = {"music": None, "sfx": []}
    nxt = first_input

    music = pick_music(cfg, clip_index, mood)
    if music:
        lufs = _loudness(music)
        gain = (a["music_level_lufs"] - lufs) if lufs is not None else -18.0
        offset = float(track_info(music).get("start", 0.0))
        inputs += ["-stream_loop", "-1", "-ss", f"{offset:.2f}", "-i", str(music)]
        # Music enters when the story starts (after a cold-open teaser), fades out at the end.
        mlen = max(0.5, duration - music_start)
        fade_out = max(0.0, mlen - 1.2)
        parts[0] += ",asplit=2[voice][key]" if a.get("music_duck", True) else "[voice]"
        parts.append(f"[{nxt}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{mlen:.3f},"
                     f"asetpts=PTS-STARTPTS,volume={gain:.1f}dB,afade=t=in:d={0.4 if music_start else 0.8},"
                     f"afade=t=out:st={fade_out:.3f}:d=1.2,adelay={int(music_start * 1000)}:all=1[mus0]")
        if a.get("music_duck", True):
            parts.append("[mus0][key]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=600[mus]")
        else:
            parts.append("[mus0]anull[mus]")
        mix.append("[mus]")
        ti = track_info(music)
        info["music"] = {"file": music.name, "gain_db": round(gain, 1), "ducked": a.get("music_duck", True),
                         "mood": mood, "starts_at": round(music_start, 2), "license": ti.get("license"),
                         "title": ti.get("title"), "author": ti.get("author"), "source": ti.get("source"),
                         "credit": ti.get("credit")}
        nxt += 1
    else:
        parts[0] += "[voice]"
        if a.get("music_enabled"):
            info["music_note"] = f"no track in {a['music_folder']}/ - add a licensed track to get background music"

    if a.get("sfx_enabled") and (punch_times or transitions):
        whooshes = ensure_sfx(cfg)
        chosen: list[float] = [t for t in (transitions or []) if 0.5 < t < duration - 1.0]
        for t in punch_times:
            if len(chosen) >= a["sfx_max_per_clip"]:
                break
            if t > 1.0 and t < duration - 1.0 and all(abs(t - c) >= a["sfx_min_gap"] for c in chosen):
                chosen.append(t)
        for k, t in enumerate(chosen):
            sfx = whooshes[k % len(whooshes)]
            start_ms = max(0, int((t - 0.42) * 1000))  # whoosh peaks on the cut
            inputs += ["-i", str(sfx)]
            gain = a["sfx_level_db"] - _rms_db(sfx)  # level-match any whoosh file to the target
            parts.append(f"[{nxt}:a]aresample=48000,aformat=channel_layouts=stereo,"
                         f"volume={gain:.1f}dB,adelay={start_ms}:all=1[sfx{k}]")
            mix.append(f"[sfx{k}]")
            info["sfx"].append({"file": sfx.name, "at": round(t, 2)})
            nxt += 1

    if len(mix) == 1:
        parts.append("[voice]alimiter=limit=0.89:level=false[a]")
    else:
        parts.append(f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,"
                     f"alimiter=limit=0.89:level=false[a]")
    return inputs, ";".join(parts), info
