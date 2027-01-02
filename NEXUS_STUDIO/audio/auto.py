"""Score and sound effects for any episode: original music that follows the energy of the spoken lines, effects that follow the cues of the pictures.
usage (EPISODE and TIMING set): auto.py <folder for the stems>     run with .venv-nx; then mix.py with STEMS and NARRATION set
energy per line: 0 silence, 1 calm, 2 moving, 3 fast (default: from the pace of the line; "hush": true means silence)"""
from bus import *; import soundfile as sf
os.environ.setdefault("CHAPTERS", "episode"); import episode as EPI; S_ = EPI.EP; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); L_ = {l["id"]: l for l in S_["lines"]}; TL = T_["lines"]
DR, BA, HA, ME, FX, AM = (Bus() for _ in range(6)); mu = S_.get("music", {}); BPM = float(mu.get("bpm", 92)); beat = 60 / BPM; bar = 4 * beat; root = mu.get("root", "D"); up = NOTE[root] - NOTE["D"]; h = lambda n: H(n) * 2 ** (up / 12)
CH = [("D2", ("D3", "F3", "A3")), ("Bb1", ("D3", "F3", "Bb3")), ("F2", ("C3", "F3", "A3")), ("C2", ("C3", "E3", "G3"))]; MOT = ("D4", "F4", "A4", "G4")
def energy(t):
    l = next((x for x in TL if t < x["t1"] + .15), TL[-1]); q = L_[l["id"]]; return 0 if q.get("hush") else int(q.get("energy", dict(fast=3, normal=2, slow=1)[q.get("pace", "normal")]))
try: H("Bb1")
except Exception: CH[1] = ("A#1", ("D3", "F3", "A#3"))
n = int(END / bar) + 1
for i in range(n):
    t = i * bar; e = energy(t + .2 * bar); r, c = CH[(i // 2) % 4]
    if t > END - .6: break
    if e == 0: continue
    if i % 2 == 0 or energy(t - .5) == 0: HA.add(pad([h(x) for x in c], bar * 2.05, 260, 900 + 500 * e, .5, .5, .9), t, .16 + .03 * e, hall=.35)
    BA.add(sub(h(r), bar * .9, .8) if e == 1 else sub(h(r), beat * .8, .7), t, .22, 0)
    if e >= 2: [BA.add(bass(h(r), beat * .42, .6, 900 + 300 * e, 220), t + k * beat / 2, .13 + .03 * (k % 4 == 0)) for k in range(8)]; [DR.add(kick(1), t + k * beat, .34) for k in ((0, 2) if e == 2 else (0, 1, 2, 3))]; [DR.add(hat(1, .05), t + (k + .5) * beat, .07, p=.25) for k in range(4)]
    if e == 3: [DR.add(clap(1), t + k * beat, .15, hall=.12) for k in (1, 3)]; [DR.add(hat(1, .03), t + k * beat / 4, .035, p=.3 * (-1) ** k) for k in range(16)]
    if e == 1: [DR.add(tick(1, k % 2 == 1, 1), t + k * beat, .07, p=.1 * (-1) ** k, hall=.2) for k in range(4)]                     # the clock of NEXUS
ch = None
for l in TL:
    c = l["chapter"]
    if c != ch:
        t = max(l["t0"] - .28, 0); [ME.add(piano(h(x), 2.6, .6), t + .1 + i * beat / 2, .20, hall=.4) for i, x in enumerate(MOT)]
        if ch is not None: FX.add(riser(1.2, 110, 2.0), t - 1.2, .16); FX.add(boom(1.8, 40), t, .34, hall=.2)
        ch = c
ME.add(piano(h("D3"), 4, .6), max(TL[-1]["t1"] + .15, 0), .24, hall=.5); FX.add(boom(2.0, 36), max(TL[-1]["t1"] + .15, 0), .30, hall=.25); AM.add(fade(tonebed(55, END, .25), .6, 1.2), 0, .10)
for t, k, v in EPI.cues():
    i = int(t * 10)
    if k == "cut" and v: FX.add(whoosh(.42, p=(-.6, .6) if i % 2 else (.6, -.6)), t - .23, .17 * v, hall=.12)
    elif k == "hit": FX.add(thud(1, 58), t, .42 * v, hall=.12); FX.add(ping(1180, .9, 1), t, .06, hall=.3)
    elif k == "count": [FX.add(blip(880 + 60 * j, .035, 1), t + .85 * (j / 14) ** 1.1, .08, p=.25 * (-1) ** j, room=.25) for j in range(14)]
    elif k == "ping": FX.add(ping(1320, 1.0, 1), t, .13 * v, hall=.35)
    elif k == "rise": FX.add(whoosh(.5, 180, 2600, .8), t - .1, .15 * v, hall=.1); FX.add(thud(1, 90), t + .38, .16 * v)
    elif k == "typing": [FX.add(ui(1, (j * 5) % 4), t + j * .083 + .02 * ((j * 7) % 3), .09, p=.15 * (-1) ** j, room=.2) for j in range(int(v / .083))]
    elif k == "line": FX.add(ping(620, 1.2, 1), t, .09, hall=.3); FX.add(scribble(.55, 1), t, .06, p=.1)
    elif k == "cloth": FX.add(cloth(.32, 1), t, .09 * v)
    elif k == "step": FX.add(step(1, i % 2), t, .30 * v, p=.12 * (-1) ** i, hall=.3)
N_ = int(END * SR)
for k, b, a in (("drums", DR, (.5, .5)), ("bass", BA, (0, .2)), ("harmony", HA, (1, .6)), ("melody", ME, (1, .6)), ("fx", FX, (1, 1)), ("amb", AM, (1, 1))): y = b.out(*a)[PAD:PAD + N_]; m = np.abs(y).max(); sf.write(f"{OUT}/{k}.wav", y * min(1, .95 / max(m, 1e-9)), SR, subtype="FLOAT"); print(k, "peak", round(float(m), 2), flush=True)
