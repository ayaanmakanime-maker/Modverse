"""Casting and acting with VoxCPM2 (Apache 2.0). NEXUS' voice is invented from a written description; no real person is recorded or copied.
usage: act.py cast <worker> <workers> [takes]              -> narration/auditions/<who>_<n>.wav
       act.py crowd 0 1                                   -> narration/crowd/<voice>.wav
       act.py act  <worker> <workers> [line,line] [takes]  -> narration/takes/<line>_<n>.wav   (other episodes: EPISODE=script file, VOICE=folder for the takes)
Run it with a Python that has the package voxcpm (see docs/SETUP.md). Model files come from Hugging Face: openbmb/VoxCPM2."""
import sys, os, json, time, warnings, logging
HERE = os.path.isdir(os.path.expanduser(os.environ.get("HF_HOME", "~/.cache/huggingface") + "/hub/models--openbmb--VoxCPM2/snapshots"))      # the first time the model (5 GB) is downloaded, afterwards nothing goes online
warnings.filterwarnings("ignore"); logging.disable(logging.WARNING); os.environ.setdefault("HF_HUB_OFFLINE", "1" if HERE else "0"); os.environ["TQDM_DISABLE"] = "1"
import torch, soundfile as sf, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); V = json.load(open(f"{ROOT}/narration/voice.json")); VO = os.environ.get("VOICE", f"{ROOT}/narration"); os.makedirs(VO + "/takes", exist_ok=True); mode, W, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
torch.set_num_threads(int(os.environ.get("THREADS", max(1, min(os.cpu_count() or 4, 8) // N))))
from voxcpm import VoxCPM
import voxcpm.model.voxcpm2 as M
CPU = open("/proc/cpuinfo").read() if os.path.exists("/proc/cpuinfo") else ""                        # not there on a Mac or on Windows
DEV = os.environ.get("NEXUS_VOICE_DEVICE", "cpu")                                                # cuda or mps: graphics card
if DEV == "cpu" and "amx_bf16" not in CPU and "avx512_bf16" not in CPU:   # 16-bit floats are emulated here: use 32-bit ones and a shorter memory
    M.pick_runtime_dtype = lambda d, c: "float32"; _i = M.VoxCPM2Model.__init__
    def init(self, config, *a, **k): config.max_length = 1500; _i(self, config, *a, **k)
    M.VoxCPM2Model.__init__ = init
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False, optimize=False, device=DEV, local_files_only=HERE); sr = m.tts_model.sample_rate
class Packed(torch.nn.Module):
    """the same linear layer, but its matrix is brought into MKL's fast layout once instead of on every call (about 3x faster on processors without bf16)"""
    def __init__(s, l): super().__init__(); s.weight, s.bias, s.p = l.weight, l.bias, {}
    def forward(s, x):
        r = x.numel() // x.shape[-1]
        if x.dtype != torch.float32 or r > 60: return torch.nn.functional.linear(x, s.weight, s.bias)
        if r not in s.p:
            if len(s.p) > 1: return torch.nn.functional.linear(x, s.weight, s.bias)
            s.p[r] = torch.ops.mkl._mkl_reorder_linear_weight(s.weight.data, r)
        return torch.ops.mkl._mkl_linear(x.contiguous(), s.p[r], s.weight, s.bias, r)
def pack(mod):
    for n, c in list(mod.named_children()):
        if isinstance(c, torch.nn.Linear): setattr(mod, n, Packed(c))
        else: pack(c)
if DEV == "cpu" and next(m.tts_model.feat_decoder.parameters()).dtype == torch.float32 and torch.backends.mkl.is_available():      # only Intel and AMD processors have this library
    with torch.inference_mode(): pack(m.tts_model.feat_decoder.estimator)
print("ready", sr, flush=True); jobs = []
if mode == "cast":
    T = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    for k in range(T):
        for w, how in V["cast"].items(): jobs.append((w, k, f"{ROOT}/narration/auditions/{w}_{k}.wav", how, V["piece"], None, [2.0, 2.5, 1.7][k % 3], 10))
elif mode == "crowd":                                                                         # many short shouts by invented voices, mixed into a street crowd
    for w, (how, text) in V["crowd"].items(): jobs.append((w, 0, f"{ROOT}/narration/crowd/{w}.wav", how, text, None, 2.5, 10))
else:
    S = json.load(open(os.environ.get("EPISODE", f"{ROOT}/scripts/nexus_2026.json"))); only = sys.argv[4].split(",") if len(sys.argv) > 4 and sys.argv[4] != "all" else None; T = int(sys.argv[5]) if len(sys.argv) > 5 else 4; K0 = int(os.environ.get("FIRST", 0))
    for k in range(K0, K0 + T):
        for l in S["lines"]:
            if (only and l["id"] not in only) or l["id"][0] != "N": continue
            say = l.get("say", l["text"].replace("*", "")); say = say if isinstance(say, list) else [say]; mood = l.get("mood", "calm, dry wit, a small smile"); mood = mood if isinstance(mood, list) else [mood]
            jobs.append((l["id"], k, f"{VO}/takes/{l['id']}_{k}.wav", mood[k % len(mood)], say[(k // len(mood)) % len(say)], f"{ROOT}/narration/auditions/{V['chosen']}.wav", [2.0, 2.5, 1.8][k % 3], 10))
for i, (w, k, p, how, text, ref, cfg, st) in enumerate(jobs):
    if i % N != W or os.path.exists(p): continue
    seed = 1000 * k + sum(map(ord, w)); torch.manual_seed(seed); np.random.seed(seed % 2**31); t = time.time()
    x = np.asarray(m.generate(text=f"({how}){text}", reference_wav_path=ref, cfg_value=cfg, inference_timesteps=st, max_len=int(len(text.split()) * 3.2 + 30), retry_badcase_max_times=1), "float32").reshape(-1)
    sf.write(p, x / max(1, np.abs(x).max() / 0.95), sr); json.dump(dict(how=how, text=text, ref=ref and os.path.basename(ref), seed=seed, cfg=cfg, steps=st), open(p[:-4] + ".json", "w"), ensure_ascii=False); print(w, k, f"{len(x)/sr:.2f}s in {time.time()-t:.0f}s", flush=True)
