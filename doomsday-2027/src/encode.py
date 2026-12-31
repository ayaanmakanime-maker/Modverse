"""Two-pass master encode of a finished picture.   python src/encode.py renders/final.mkv renders/final_h264.mp4 [Mbps]   (H.264 High, yuv420p, Rec.709, 60 fps); deliver.py then only adds sound"""
import subprocess, sys, os
def main(src, out, mbps=20.4):
    i = ["-f", "concat", "-safe", "0", "-i", src + "/list.txt"] if os.path.isdir(src) else ["-i", src]   # a finished film, or its folder of chunks (<film>.parts)
    c = ["-vf", "format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-preset", "medium", "-b:v", f"{mbps}M", "-maxrate", f"{mbps * 1.7:.1f}M", "-bufsize", f"{mbps * 2:.1f}M", "-g", "60", "-bf", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-passlogfile", out + ".log"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *i, *c, "-pass", "1", "-an", "-f", "null", "-"], check=True); subprocess.run(["ffmpeg", "-v", "error", "-y", *i, *c, "-pass", "2", "-an", "-movflags", "+faststart", out], check=True)
    for e in ("-0.log", "-0.log.mbtree"): os.path.exists(out + ".log" + e) and os.remove(out + ".log" + e)
    print(out, round(os.path.getsize(out) / 1e6, 1), "MB")
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], *[float(q) for q in sys.argv[3:]])
