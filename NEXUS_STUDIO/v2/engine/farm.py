"""Puts finished shots together as soon as their rooms and the pictures of NEXUS are there, in the order of the film. Several copies may run at the same time; stopped work goes on where it was.
usage: farm.py [once|wait] [scale=1.0]      once: what is ready now; wait: until the whole film is done.   run with .venv-nx"""
import sys, os, time, subprocess, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); R = os.path.abspath(H + "/../.."); D = R + "/v2/renders"
from shots2 import SHOT
from film2 import count, OUT
import functools, numpy as np
NEED = {"S18": "nexus/batter/done"}                                                             # other rendered things a shot waits for
@functools.lru_cache(200)
def pictures(a, when): return len(np.load(f"{D}/perf/{a}.npz")["root"])
def ready(S):
    """are all plates and all pictures of his body there, newer than their orders?"""
    if S["set"]:
        j = f"{D}/sets/{S['name']}/job.json"
        if not os.path.exists(j) or not all(os.path.exists(f"{D}/sets/{S['name']}/{f:05d}.exr") for f in json.load(open(j))["frames"]): return False
    if S["name"] in NEED and not os.path.exists(f"{D}/{NEED[S['name']]}"): return False
    for a in S["acts"]:
        if not os.path.exists(f"{D}/perf/{a}.npz"): return False
        n = pictures(a, os.path.getmtime(f"{D}/perf/{a}.npz")); d = f"{D}/nexus/{a}"
        if not all(os.path.exists(f"{d}/{i:05d}.exr") for i in range(n)): return False
    return True
def done(S): return all(os.path.exists(f"{OUT}/{S['name']}/{k:05d}.mkv") for k in range(0, count(S), 30))
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "once"; q = sys.argv[2] if len(sys.argv) > 2 else "1.0"; order = sorted(SHOT.values(), key=lambda s: s["a"]); bad = {}
    while True:
        left = [S for S in order if not done(S)]; some = False
        for S in left:
            lock = f"{OUT}/{S['name']}.lock"; os.makedirs(OUT, exist_ok=True)
            if bad.get(S["name"], 0) >= 2 or not ready(S): continue
            try: os.mkdir(lock)
            except FileExistsError: continue
            try: subprocess.run([sys.executable, H + "/shots2.py", "shots", S["name"], q])
            finally: os.rmdir(lock)
            if not done(S): bad[S["name"]] = bad.get(S["name"], 0) + 1; print("FAILED", S["name"], flush=True)
            some = True; break
        if not left or (mode == "once" and not some): break
        if not some: time.sleep(8)
    print("nothing left" if not left else "not ready: " + " ".join(S["name"] for S in left), flush=True)
