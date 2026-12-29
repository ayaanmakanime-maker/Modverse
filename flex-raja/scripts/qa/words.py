"""Two checks on the finished file. 1: the words on screen are the script's words. 2: mouths open when the voice is loud (from the cue sheet) and the sound in the file starts on the planned frame."""
import json, os, re, subprocess, sys, numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); C = json.load(open(f"{R}/data/ep01.cues.json"))["cues"]; C = [c for c in C if not c.get("effort")]; S = open(f"{R}/script/Flex_Raja.md").read(); n = lambda s: re.sub(r"[^\u0900-\u0963\u0966-\u097F]", "", s); i = S.index("अपनी मैयत में प्लस वन"); E = n(S[i:S.index("मेरे साथ है", i) + 400]); ok = True
for c in C:
    a, b = n(c["text"]), n("".join(k["text"] for k in c["captions"])); parts = [n(p) for p in re.split(r"[।!?]", c["text"]) if n(p)]; g = a == b and all(p in E for p in parts); ok &= g
    if not g: print("DIFFERENT", c["id"], a, b, [p for p in parts if p not in E])
print("captions and voices match the script:", ok)
x = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1], "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
import soundfile as sf, scipy.signal as ss
for c in C: # where does the dry line best fit in the file's sound?
    d, _ = sf.read(f"{R}/{c['wav']}"); h = 400; f = lambda y: np.diff(np.log1p(60 * np.sqrt(np.convolve(ss.sosfilt(ss.butter(2, [400, 3000], "bp", fs=48000, output="sos"), y) ** 2, np.ones(h) / h, "same")[::h] + 1e-12))); p = c["startFrame"] * 2000; w = 9600; e = f(x[max(p - w, 0):p + len(d) + w].astype(float)); k = f(d); r = ss.correlate(e - e.mean(), k - k.mean(), "valid"); lag = (int(np.argmax(r)) * h - min(p, w)) / 48
    loud = [q for q, v in enumerate(c["env"]) if v > 0.45]; V = c["visemes"]; at = lambda q: [v for t, v in V if t <= q][-1]; shut = [q for q in loud if at(q) == "X"]
    print(c["id"], f"offset {lag:+.0f} ms", f"loud frames {len(loud)}, mouth at rest in {len(shut)}")
