"""Stage 14 - final assembly.

Primary path (OpenFilm): writes project_files/openfilm/film.html, a 1080x1920 OpenFilm timeline:
    track 1 (top)  : watermark.png, the whole film (0 -> end), never faded
    track 2        : the rendered picture (cache/render/SPARC_picture.mp4)
    track 3        : the mastered mix (output/SPARC_AUDIO_MASTER.wav)
and renders it with `npx -y openfilm@latest film render` to a ProRes 4444 .mov, so the one delivery encode
starts from a near-lossless composite. From it: output/SPARC_NO_SUBTITLES.mp4 (H.264 High / yuv420p / BT.709),
and with the styled ASS subtitles burned in, output/SPARC_PURPLE_FINAL.mp4. OpenFilm passes the master WAV
through unchanged, so the delivery muxes that same WAV as AAC 320k / 48 kHz. The watermark sits in the top
band and the subtitles in the lower band, so they never overlap.

Fallback path (--ffmpeg, or automatically when OpenFilm fails): the same watermark composited with ffmpeg overlay.
Writes reports/assembly.json (which path produced the deliverables, commands, timings).
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configuration/sparc.yaml").read_text())
V = CFG["video"]
OF = ROOT / "project_files/openfilm"
PIC = ROOT / "cache/render/SPARC_picture.mp4"
MASTER = ROOT / "output/SPARC_AUDIO_MASTER.wav"
ASS = ROOT / "subtitles/SPARC_SUBTITLES.ass"
OUT = ROOT / "output"
WMJ = json.loads((ROOT / "reports/watermark.json").read_text())
FONTS = ROOT / "assets/fonts/static"


def probe_dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).decode())


def write_film(dur):
    (OF / "assets").mkdir(parents=True, exist_ok=True)
    for src, name in ((PIC, "picture.mp4"), (MASTER, "mix.wav")):
        dst = OF / "assets" / name
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime or dst.stat().st_size != src.stat().st_size:
            shutil.copy2(src, dst)
    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width={V['width']}, height={V['height']}">
<title>SPARC — Engineer the Future</title>
<style>
  .full {{ left: 0px; top: 0px; width: {V['width']}px; height: {V['height']}px; object-fit: cover; }}
</style>
</head>
<body>
<section>
  <img id="watermark" src="assets/watermark.png#t=0,{dur:.3f}" style="left: {WMJ['left']}px; top: {WMJ['top']}px; width: {WMJ['width']}px; height: {WMJ['height']}px">
</section>
<section>
  <video id="picture" src="assets/picture.mp4#t=0,{dur:.3f}" class="full"></video>
</section>
<section>
  <audio id="mix" src="assets/mix.wav#t=0,{dur:.3f}" volume="1"></audio>
</section>
</body>
</html>
"""
    (OF / "film.html").write_text(html)


def run(cmd, **kw):
    print("$", " ".join(map(str, cmd)), flush=True)
    return subprocess.run(cmd, **kw)


def deliver_no_subs(src, dst):
    """Normalise the container/codec to the delivery spec without touching the mix level."""
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-i", str(MASTER),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high",
         "-pix_fmt", "yuv420p", "-r", str(V["fps"]), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-shortest", str(dst)], check=True)


def ffmpeg_fallback(dst, dur):
    wm = OF / "assets/watermark.png"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(PIC), "-loop", "1", "-i", str(wm), "-i", str(MASTER),
         "-filter_complex", f"[1:v]scale={WMJ['width']}:{WMJ['height']}:flags=lanczos[w];[0:v][w]overlay={WMJ['left']}:{WMJ['top']}:shortest=1:format=auto,format=yuv420p[v]",
         "-map", "[v]", "-map", "2:a", "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(dst)], check=True)


def burn_subs(src, dst):
    vf = f"subtitles=filename='{ASS}':fontsdir='{FONTS}',format=yuv420p"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-vf", vf, "-map", "0:v", "-map", "0:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-c:a", "copy", "-movflags", "+faststart", str(dst)], check=True)


def compare_audio(src):
    """How far OpenFilm's rendered sound is from the master it was given (to justify muxing the master)."""
    import numpy as np
    import soundfile as sf
    tmp = ROOT / "cache/render/of_audio.wav"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-map", "0:a:0", "-c:a", "pcm_f32le", "-ar", "48000", str(tmp)], check=True)
    a, _ = sf.read(tmp, always_2d=True)
    m, _ = sf.read(MASTER, always_2d=True)
    n = min(len(a), len(m))
    d = a[:n] - m[:n]
    rms = lambda x: float(np.sqrt((x ** 2).mean()) + 1e-12)
    return {"samples_compared": n, "difference_db_below_master": round(20 * np.log10(rms(m[:n]) / rms(d)), 1),
            "length_delta_ms": round((len(a) - len(m)) / 48, 1)}


def main():
    OUT.mkdir(exist_ok=True)
    dur = probe_dur(PIC)
    rep = {"picture": str(PIC.relative_to(ROOT)), "picture_duration_s": dur, "path": None, "openfilm": {}}
    write_film(dur)
    no_subs = OUT / "SPARC_NO_SUBTITLES.mp4"
    use_ffmpeg = "--ffmpeg" in sys.argv
    if not use_ffmpeg:
        t0 = time.time()
        of_out = ROOT / "cache/render/SPARC_openfilm.mov"  # ProRes 4444 intermediate: keeps OpenFilm's composite lossless-ish before the one delivery encode
        cmd = ["npx", "-y", "openfilm@latest", "film", "render", "--out", str(of_out), "--fps", str(V["fps"])]
        p = run(cmd, cwd=OF, capture_output=True, text=True, timeout=7200)
        rep["openfilm"] = {"command": " ".join(cmd), "cwd": str(OF.relative_to(ROOT)), "returncode": p.returncode,
                           "seconds": round(time.time() - t0, 1), "stdout_tail": p.stdout[-1500:], "stderr_tail": p.stderr[-1500:]}
        print(p.stdout[-1500:], p.stderr[-1500:])
        if p.returncode == 0 and of_out.exists():
            rep["openfilm"]["output_duration_s"] = probe_dur(of_out)
            rep["openfilm"]["audio_vs_master"] = compare_audio(of_out)
            deliver_no_subs(of_out, no_subs)
            rep["path"] = "openfilm"
        else:
            use_ffmpeg = True
    if use_ffmpeg:
        ffmpeg_fallback(no_subs, dur)
        rep["path"] = "ffmpeg-overlay"
    burn_subs(no_subs, OUT / "SPARC_PURPLE_FINAL.mp4")
    (ROOT / "reports/assembly.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items() if k != "openfilm"}, indent=1))


if __name__ == "__main__":
    main()
