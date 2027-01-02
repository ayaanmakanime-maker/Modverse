"""Checks a finished film of V2 from the file itself and writes the results to v2/docs: container, pictures, loudness and captions (qc.py), flashes (flash.py), jumps (glitch.py), the distance between voice and picture (drift), and sheets with two pictures per second to look at.
usage: .venv-nx/bin/python v2/scripts/review2.py <film.mp4> [folder for the sheets]      speech in the mix: see README (hear.py)"""
import sys, os, subprocess, json, re, shutil, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.dirname(H); R = os.path.dirname(V2); film = os.path.abspath(sys.argv[1]); name = os.path.splitext(os.path.basename(film))[0]; out = sys.argv[2] if len(sys.argv) > 2 else None; PY = sys.executable
def drift():
    """every line of the narration is searched in the sound of the film: how far is it from its place?"""
    SR = 16000; rd = lambda p: np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-af", "highpass=f=300,lowpass=f=3800", "-f", "f32le", "-"]), np.float32); a, b = rd(film), rd(V2 + "/exports/NEXUS_NARRATION_V2.wav"); T = json.load(open(H + "/timing.json"))["lines"]; o = {}
    for l in T:
        s, e = l["t0"], l["t1"]; m = int(.25 * SR); i, j = int(s * SR), int(e * SR); x = b[i:j]; y = a[max(i - m, 0):j + m]; n = len(x) + len(y); f = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)[:len(y) - len(x) + 1]; o[l["id"]] = round((int(f.argmax()) - (i - max(i - m, 0))) / SR * 1000, 1)
    return o
if __name__ == "__main__":
    os.makedirs(V2 + "/docs", exist_ok=True); run = lambda *a: subprocess.Popen([PY, *a], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    q = run(R + "/scripts/qc.py", film, V2 + "/exports/NEXUS_CAPTIONS_V2.srt", "--seconds", "150", "175"); f = run(R + "/scripts/flash.py", film); g = run(H + "/glitch.py", film, "24", *([out + "/glitch.jpg"] if out else []))
    if out: os.makedirs(out, exist_ok=True); s = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", film, "-vf", "fps=2,scale=270:480,drawtext=text='%{pts\\:hms}':x=6:y=h-24:fontsize=18:fontcolor=lime:box=1:boxcolor=black@.5,tile=9x2", "-q:v", "3", out + "/sheet_%02d.jpg"])
    d = drift(); print("voice against its place, in ms:", "largest", max(abs(v) for v in d.values()), "first line", list(d.values())[0], "last line", list(d.values())[-1]); print(q.communicate()[0]); print(f.communicate()[0]); t = g.communicate()[0]; print(t)
    if out: s.wait()
    for a in ("qc", "flash"):
        p = f"{R}/docs/{a}_{name}.json"
        if os.path.exists(p): shutil.move(p, f"{V2}/docs/{a}_{name}.json")
    json.dump(d, open(f"{V2}/docs/drift_{name}.json", "w"), indent=0); open(f"{V2}/docs/glitch_{name}.txt", "w").write(t)
