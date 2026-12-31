"""Lays sound under the finished picture.   python src/deliver.py PICTURE.mkv NAME sfx|beat|song [Mbps]    -> output/NAME.mp4   (H.264 High, yuv420p, Rec.709, 60 fps, AAC 48 kHz 320k, faststart)"""
import subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def main(pic, name, mode, mbps=19.0):
    out = f"{ROOT}/output/{name}.mp4"; same = pic.endswith(".mp4"); v = ["-c:v", "copy"] if same else ["-vf", "scale=in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-preset", "medium", "-tune", "grain", "-b:v", f"{mbps}M", "-maxrate", f"{mbps * 1.6:.1f}M", "-bufsize", f"{mbps * 2:.1f}M", "-g", "60", "-bf", "2"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pic, "-i", f"{ROOT}/renders/mix_{mode}.wav", "-map", "0:v:0", "-map", "1:a:0", *v, "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", out], check=True); print(out, round(os.path.getsize(out) / 1e6, 1), "MB")
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 19.0)
