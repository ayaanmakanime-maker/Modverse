"""Join the silent picture and the mix, then check the file.   package.py [picture.mp4] [out.mp4]
   --sound   keep the picture already in the finished file and only replace its sound"""
import json, os, re, subprocess, sys, fractions
SOUND = "--sound" in sys.argv; sys.argv = [q for q in sys.argv if q != "--sound"]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); pic = sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/renders/Flex01_picture.mp4"; out = sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/output/FLEX_RAJA_Ep01_1080x1920_24fps.mp4"
os.makedirs(os.path.dirname(out), exist_ok=True)
NF = json.load(open(f"{ROOT}/data/ep01.shots.json"))["frames"]; SEC = NF / 24; vid = ["-c:v", "copy"]; final = out; RATE = int(min(12500, 90e6 * 8 / SEC / 1000 - 330)) # kbit/s that keeps the file near 90 MB
if SOUND: pic, out = out, out[:-4] + ".new.mp4"
elif os.path.getsize(pic) > 85e6: # the painted texture makes a huge near-lossless picture: two passes for delivery
    log = os.path.join(os.path.dirname(pic), "x264pass"); vid = ["-c:v", "libx264", "-preset", "slow", "-b:v", f"{RATE}k", "-maxrate", f"{RATE * 2}k", "-bufsize", f"{RATE * 3}k", "-pix_fmt", "yuv420p", "-profile:v", "high", "-g", "48", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-passlogfile", log]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pic, *vid, "-pass", "1", "-an", "-f", "null", "-"], check=True); vid += ["-pass", "2"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pic, "-i", f"{ROOT}/audio/mix/ep01_mix.wav", "-map", "0:v", "-map", "1:a", *vid, "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-t", f"{SEC:.6f}", "-metadata", "title=FLEX RAJA 01 - अपनी मैयत में प्लस वन", "-metadata:s:a:0", "language=hin", "-movflags", "+faststart", out], check=True)
if SOUND: os.replace(out, final); out = final
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", out], capture_output=True, text=True, check=True).stdout)
v = next(s for s in p["streams"] if s["codec_type"] == "video"); a = next(s for s in p["streams"] if s["codec_type"] == "audio"); size = os.path.getsize(out); head = open(out, "rb").read(200000)
peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) # the encoder can overshoot the mix
R = {"file": os.path.relpath(out, ROOT), "video codec": v["codec_name"], "pixel format": v["pix_fmt"], "size": f"{v['width']}x{v['height']}", "fps": str(fractions.Fraction(v["r_frame_rate"])), "frames": int(v["nb_read_frames"]), "video seconds": float(v["duration"]), "audio codec": a["codec_name"], "audio": f"{a['sample_rate']} Hz, {a['channels']} channels", "audio seconds": float(a["duration"]), "true peak dBFS": peak, "megabytes": round(size / 1e6, 1), "faststart": 0 <= head.find(b"moov") < (head.find(b"mdat") if head.find(b"mdat") >= 0 else 1 << 40)}
full = v["width"] == 1080; ok = {"codec": v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and a["codec_name"] == "aac", "size": full and v["height"] == 1920, "fps": R["fps"] == "24", f"{NF} frames": R["frames"] == NF, f"{SEC:g} s": abs(R["video seconds"] - SEC) < 0.001 and abs(R["audio seconds"] - SEC) < 0.05, "peak under -0.9 dBFS": peak < -0.9, "under 95 MB": size < 95e6, "faststart": R["faststart"]}
print(json.dumps(R, ensure_ascii=False, indent=1)); print("CHECKS", ok); json.dump({"probe": R, "checks": ok}, open(f"{ROOT}/data/ep01.probe.json", "w"), ensure_ascii=False, indent=1)
if full and not all(ok.values()): sys.exit("a check failed")
