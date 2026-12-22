"""Mux, burn subtitles, pull the thumbnail and scene stills, write the storyboard, and verify everything with ffprobe.

Input: renders/final/crime_silent.mp4, the 1080x1920 24 fps silent render (npm run final),
and audio.mp3, which is only ever read: its stream is copied into the master, never re-encoded there.

Output (deliverables/):
  CRIME_OriginalAudio_Master.mkv  video stream + the original MP3 stream, both stream-copied
  CRIME_Final.mp4                 video stream copied (or re-fitted under 95 MB), audio AAC 320 kb/s from the original MP3
  CRIME_Subtitled.mp4             the same with the narration burned in (libass, Bangers)
  CRIME_Preview.mp4               540x960 preview, scaled down from the final render
  CRIME_Thumbnail.png             a full-resolution frame of the film
  CRIME_Storyboard.md             39 scenes: time, words, what is on screen, a still from the final render
  CRIME_Subtitles.srt             the narration, phrase by phrase (scripts/subtitles.py)
  probe.json                     ffprobe of every video deliverable plus the audio checks
"""
import hashlib, json, pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "deliverables"
SILENT = ROOT / "renders/final/crime_silent.mp4"
AUDIO = ROOT / "audio.mp3"
THUMB_T = float(sys.argv[1]) if len(sys.argv) > 1 else 69.45  # S31: "what to do with my body", every print style behind him
TUNE = ["-tune", "animation"]  # best SSIM of none, film and animation on four hard excerpts at this bitrate
MAX_MB = 95  # every committed file stays under GitHub's 100 MB limit
CFG = json.load(open(ROOT / "config/film.json"))
DUR = CFG["scenes"][-1]["end"]


def run(*a):
    subprocess.run(a, check=True, cwd=ROOT)


def out(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True, cwd=ROOT).stdout


def probe(p):
    return json.loads(out("ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(p)))


def md5_stream(p, sel):
    """md5 of a stream's packets."""
    return out("ffmpeg", "-v", "error", "-i", str(p), "-map", sel, "-c", "copy", "-f", "md5", "-").strip()


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    src_sha = sha256(AUDIO)
    assert src_sha == (ROOT / "analysis/audio.sha256").read_text().split()[0], "audio.mp3 has changed"
    kbps = int((MAX_MB - 4) * 8000 / DUR)
    fits = SILENT.stat().st_size / 1e6 <= MAX_MB - 3
    # subtitles: ASS rendered by libass with the Bangers TTF
    subprocess.run([sys.executable, str(ROOT / "scripts/subtitles.py")], check=True)
    shutil.copy(ROOT / "renders/CRIME_Subtitles.srt", OUT / "CRIME_Subtitles.srt")
    ass = (ROOT / "renders/crime_subs.ass").relative_to(ROOT)
    burn = f"ass={ass}:fontsdir=assets/fonts/ttf"

    def fit(name, vf):
        """One encode from the full-quality render at a bitrate that stays under MAX_MB, two-pass."""
        dst, log = ROOT / f"renders/final/{name}.mp4", str(ROOT / f"renders/final/{name}_x264")
        common = ["-vf", vf, "-c:v", "libx264", "-preset", "slow", *TUNE, "-b:v", f"{kbps}k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-passlogfile", log, "-an"]
        run("ffmpeg", "-v", "error", "-y", "-i", str(SILENT), *common, "-pass", "1", "-f", "mp4", "/dev/null")
        run("ffmpeg", "-v", "error", "-y", "-i", str(SILENT), *common, "-pass", "2", "-movflags", "+faststart", str(dst))
        return dst

    def small():
        dst = ROOT / "renders/final/preview.mp4"
        run("ffmpeg", "-v", "error", "-y", "-i", str(SILENT), "-vf", "scale=540:960:flags=area", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-maxrate", "2400k", "-bufsize", "4800k", "-pix_fmt", "yuv420p", "-an", str(dst))
        return dst

    # three independent encodes, all from the same silent render
    with ThreadPoolExecutor(3) as ex:
        a, b, c = (ex.submit(lambda: SILENT) if fits else ex.submit(fit, "crime_silent_fit", "null")), ex.submit(fit, "crime_subbed", burn), ex.submit(small)
        video, sub_v, prev_v = a.result(), b.result(), c.result()
    master, final, subbed = OUT / "CRIME_OriginalAudio_Master.mkv", OUT / "CRIME_Final.mp4", OUT / "CRIME_Subtitled.mp4"
    run("ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(AUDIO), "-map", "0:v", "-map", "1:a", "-c", "copy", str(master))
    run("ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(AUDIO), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", str(final))
    for v, dst, br in ((sub_v, subbed, "320k"), (prev_v, OUT / "CRIME_Preview.mp4", "192k")):
        run("ffmpeg", "-v", "error", "-y", "-i", str(v), "-i", str(AUDIO), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", br, "-ar", "48000", "-movflags", "+faststart", str(dst))
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{THUMB_T}", "-i", str(SILENT), "-frames:v", "1", str(OUT / "CRIME_Thumbnail.png"))

    # storyboard with a still per scene, taken from the final render at each scene's middle
    notes = json.load(open(ROOT / "scripts/storyboard_notes.json"))
    thumbs = ROOT / "storyboard/scene_thumbnails"
    thumbs.mkdir(parents=True, exist_ok=True)
    for f in thumbs.glob("*.png"):
        f.unlink()
    NAMES = {k: v[0] for k, v in notes.items()}
    lines = ["# The Worst Crime in All of Mankind: storyboard", "",
             f"39 scenes, cut to the untouched audio ({DUR:.3f} s of picture over 89.771 s of audio). Times are seconds from the start of the audio; the words are what is spoken over each scene.",
             "Each still is a frame of the final render at the middle of its scene (`storyboard/scene_thumbnails/`).", ""]
    still = lambda s: run("ffmpeg", "-v", "error", "-y", "-ss", f"{(s['start'] + s['end']) / 2:.3f}", "-i", str(final), "-frames:v", "1", "-vf", "scale=270:480", str(thumbs / f"{s['id']}.png"))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(still, CFG["scenes"]))
    for s in CFG["scenes"]:
        name = f"{s['id']}.png"
        spoken = (s.get("line") or "(music only)")
        lines += [f"## {s['id']} · {NAMES[s['id']]}  ({s['start']:.2f}–{s['end']:.2f} s)", "",
                  f"<img src=\"../storyboard/scene_thumbnails/{name}\" width=\"180\" align=\"right\">", "",
                  f"**Words:** {spoken}", "", notes[s["id"]][1], "", "<br clear=\"right\">", ""]
    (OUT / "CRIME_Storyboard.md").write_text("\n".join(lines), encoding="utf-8")

    # checks
    rep = {"source_audio_sha256": src_sha}
    for p in (master, final, subbed, OUT / "CRIME_Preview.mp4"):
        pr = probe(p)
        v = next(x for x in pr["streams"] if x["codec_type"] == "video")
        a = next(x for x in pr["streams"] if x["codec_type"] == "audio")
        rep[p.name] = {"size_mb": round(p.stat().st_size / 1e6, 2), "container_duration": float(pr["format"]["duration"]),
                       "video": {k: v.get(k) for k in ("codec_name", "profile", "width", "height", "r_frame_rate", "pix_fmt", "duration", "nb_frames", "start_time")},
                       "audio": {k: a.get(k) for k in ("codec_name", "sample_rate", "channels", "bit_rate", "duration", "start_time")}}
    rep["master_audio_packets_identical_to_source"] = md5_stream(master, "0:a") == md5_stream(AUDIO, "0:a")
    # MP3 carries an encoder delay that Matroska cannot signal. ffmpeg keeps sync by starting the MKV's video at the delay,
    # so the first real audio sample and frame 0 coincide. Decoding the MKV's audio therefore yields the priming samples
    # followed by exactly the source's decoded audio: check both facts.
    src = probe(AUDIO)["streams"][0]
    ch, sr = int(src["channels"]), int(src["sample_rate"])
    bps = 2 * ch  # s16le bytes per sample frame
    pcm = lambda p: subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-map", "0:a", "-f", "s16le", "-"], check=True, capture_output=True, cwd=ROOT).stdout
    a_src, a_mkv = pcm(AUDIO), pcm(master)
    prime = (len(a_mkv) - len(a_src)) // bps
    mk = probe(master)
    v0 = float(next(x for x in mk["streams"] if x["codec_type"] == "video")["start_time"])
    a0 = float(next(x for x in mk["streams"] if x["codec_type"] == "audio")["start_time"])
    rep["master_audio_decoded_identical_after_encoder_delay"] = a_mkv[prime * bps:] == a_src
    rep["mp3_encoder_delay_samples"] = prime
    rep["master_video_offset_s"] = round(v0 - a0, 4)
    rep["master_sync_error_ms"] = round((v0 - a0 - prime / sr) * 1000, 2)
    rep["source_audio_unchanged_after_packaging"] = sha256(AUDIO) == src_sha
    rep["video_source"] = video.name
    (OUT / "probe.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
