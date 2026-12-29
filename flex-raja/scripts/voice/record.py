"""Record dry Hindi takes with Chatterbox multilingual (MIT licence), acting from the synthetic references in audio/refs.
usage: record.py <worker index> <workers> [cue,cue...] [takes]     -> audio/takes/<cue>_<n>.wav + .json"""
import sys, os, json, time, warnings, logging
warnings.filterwarnings("ignore"); logging.disable(logging.WARNING)
os.environ["HF_HUB_OFFLINE"] = "1"
import torch, soundfile as sf, numpy as np
W, N = int(sys.argv[1]), int(sys.argv[2])
only = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] != "all" else None
TAKES = int(sys.argv[4]) if len(sys.argv) > 4 else 8
torch.set_num_threads(max(1, 4 // N) if N < 3 else 1)
ROOT = os.path.join(os.path.dirname(__file__), "../..")
# cue: (reference, text as spoken, base exaggeration)
CUES = {
 "R01": ("raghu_nose", "अबे, अगरबत्ती हटा बे! मेरी नाक में घुस रही है!", 0.8),
 "R02": ("raghu", "आई! मैं ज़िंदा हूँ!", 0.9),
 "A01": ("aai", "पता है, हरामखोर। तेरी लाश पे टैटू ग़लत था।", 0.45),
 "R03": ("raghu", "कल रात शादी शूट कर रहा था। किसी भोसड़ीवाले ने पीछे से बजा दी!", 0.7),
 "R04": ("raghu_low", "रॉड से। माँ भी देख रही है।", 0.4),
 "B01": ("bhau", "हर परिवार को, पाँच लाख, दिए जा चुके हैं!", 0.95),
 "R05": ("raghu_low", "पैसे आए?", 0.5),
 "R5B": ("raghu_low", "पाँच लाख... आए?", 0.6),
 "R5C": ("raghu", "अच्छा? आए?", 0.6),
 "A02": ("aai", "तेरे मरने पे, सिर्फ़ तेरा क्रेडिट कार्ड वाला आया।", 0.45),
 "R06": ("raghu_high", "मादरचोद! प्रिंट चाहिए!", 1.1),
 "R07": ("raghu", "मेरे पाँच लाख किसने खाए?", 0.85),
 "P01": ("raghu", "मैंने। और तेरी आई मेरे साथ है।", 0.4),
}
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
m = ChatterboxMultilingualTTS.from_pretrained("cpu")
jobs = [(c, k) for k in range(TAKES) for c in CUES if not only or c in only]
out = os.path.join(ROOT, "audio/takes")
for i, (c, k) in enumerate(jobs):
    if i % N != W: continue
    p = f"{out}/{c}_{k}.wav"
    if os.path.exists(p): continue
    ref, text, ex = CUES[c]
    e = round(ex * (0.75 + 0.25 * (k % 3)), 2); cfg = [0.5, 0.35][(k // 3) % 2]; T = [0.75, 0.85][k % 2]
    torch.manual_seed(100 * k + sum(map(ord, c))); t = time.time()
    w = m.generate(text, "hi", audio_prompt_path=f"{ROOT}/audio/refs/{ref}.wav", exaggeration=e, cfg_weight=cfg, temperature=T)[0].numpy()
    sf.write(p, w, m.sr); json.dump({"cue": c, "ref": ref, "exaggeration": e, "cfg": cfg, "temperature": T}, open(p[:-4] + ".json", "w"))
    print(c, k, f"{len(w)/m.sr:.2f}s in {time.time()-t:.0f}s", flush=True)
