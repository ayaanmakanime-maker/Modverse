"""Casting and acting with VoxCPM2 (Apache 2.0). Every speaker is invented from a written description: no recording of any real person is used.
usage: act.py cast <worker> <workers> [who,who] [takes]     invented speakers reading a character piece    -> audio/cast/<who>_<n>.wav
       act.py act  <worker> <workers> [cue,cue] [takes]     the lines, in the chosen speaker's voice, each with its own mood -> audio/takes/<cue>_<n>.wav"""
import sys, os, json, time, warnings, logging
warnings.filterwarnings("ignore"); logging.disable(logging.WARNING); os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["TQDM_DISABLE"] = "1"
import torch, soundfile as sf, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); D = json.load(open(f"{ROOT}/data/voices.json"))
mode, W, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); only = sys.argv[4].split(",") if len(sys.argv) > 4 and sys.argv[4] != "all" else None; TAKES = int(sys.argv[5]) if len(sys.argv) > 5 else 6
torch.set_num_threads(max(1, 4 // N))
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device="cpu", local_files_only=True); sr = m.tts_model.sample_rate
print("ready", sr, next(m.tts_model.parameters()).dtype, flush=True)
jobs = []
if mode in ("cast", "both"): jobs += [(w, k, f"{ROOT}/audio/cast/{w}_{k}.wav", c["voice"], c["piece"], None) for k in range(TAKES if mode == "cast" else 7) for w, c in D["cast"].items() if (mode == "cast" and (not only or w in only)) or (mode == "both" and w == "bhau" and k > 3)]
if mode in ("act", "both"): jobs += [(q, k, f"{ROOT}/audio/takes/{q}_{k}.wav", c["mood"][k % len(c["mood"])], c["say"][(k // len(c["mood"])) % len(c["say"])], f"{ROOT}/audio/cast/{D['cast'][c['who']]['chosen']}.wav") for k in range(TAKES) for q, c in D["lines"].items() if (not only or q in only) and D["cast"][c["who"]]["chosen"]]
for i, (w, k, p, how, text, ref) in enumerate(jobs):
    if i % N != W or os.path.exists(p): continue
    torch.manual_seed(1000 * k + sum(map(ord, w))); np.random.seed(k); t = time.time()
    x = m.generate(text=f"({how}){text}", reference_wav_path=ref, cfg_value=[2.0, 2.6, 1.7][k % 3], inference_timesteps=12, max_len=200, retry_badcase_max_times=1)
    x = np.asarray(x, "float32").reshape(-1); sf.write(p, x / max(1, np.abs(x).max() / 0.95), sr); json.dump({"how": how, "text": text, "ref": ref and os.path.basename(ref), "seed": 1000 * k + sum(map(ord, w))}, open(p[:-4] + ".json", "w"), ensure_ascii=False)
    print(w, k, f"{len(x)/sr:.2f}s in {time.time()-t:.0f}s", flush=True)
