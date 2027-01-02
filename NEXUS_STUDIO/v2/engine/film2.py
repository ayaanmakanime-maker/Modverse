"""The shots of version 2: registry, plate orders and rendering.
    @shot2("S02", a, b, set="clockhall", mv=fn(times)->{part:(n,4,4)}, plates=3)  def _(s, t): draws into the Room s and returns it (or a finished picture)
usage: shots2.py list | order <names|all> | look <names> [scale] [pictures per shot] | at <t1,t2,..> [scale] | shots <names|all> [scale] [worker workers] | patch <name> <from> <to>"""
import sys, os, json, math, time, subprocess; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import actlib2 as L2
from actlib2 import V2, ROOT, CAMS, nfr
import setview as SV
from setview import Room, order, setshot
from film import *
import look
cv2.setNumThreads(1); SHOT = {}; F_ = lambda t: round(t * FPS) / FPS; OUT = os.environ.get("SHOTS", V2 + "/renders/shots"); P1 = ROOT
def shot2(name, a, b, set=None, mv=None, plates=3, scale=.62, spp=12, args=None, geo=None, cam=None, room=None, acts=(), over=.04, n=None):
    """plates: number of camera places (spread over the shot) or a list of shares 0..1; acts: [(name of the act, start of the act in film seconds)]"""
    def go(f): SHOT[name] = dict(name=name, a=F_(a), b=F_(b), set=set, mv=mv, plates=plates, scale=scale, spp=spp, args=args or {}, geo=geo, cam=cam or name, room=room or {}, acts=acts, f=f, over=over); return f
    return go
def count(S): return int(round((S["b"] - S["a"]) * FPS))
def place_order(S):
    if not S["set"]: return None
    n = count(S) + 1; c = L2.cams(S["cam"], n, S["a"]); u = np.linspace(0, 1, S["plates"]) if isinstance(S["plates"], int) else np.array(S["plates"]); fr = sorted({int(round(x * (n - 1))) for x in u}) if len(u) > 1 else [n // 2]; t = S["a"] + np.arange(n) / FPS; sc, sp_ = (float(x) for x in os.environ["PLQ"].split(",")) if "PLQ" in os.environ else (min(S["scale"], .54) if len(fr) >= 5 else S["scale"], S["spp"]); return order(S["name"], S["set"], c, fr, S["mv"](t) if S["mv"] else None, S["args"], sc, int(sp_), S["geo"], S["over"])
def room(S, t, q=1.0, **k):
    """the filmed set at film time t with the actors of this shot"""
    i = int(round((t - S["a"]) * FPS)); A = [(a, int(round((t - L2.ACTS[a]["a"]) * FPS))) for a in S["acts"] if L2.ACTS[a]["a"] - .02 <= t <= L2.ACTS[a]["b"] + .02 and os.path.exists(f"{SV.BT.R}/renders/perf/{a}.json")]; o = dict(S["room"]); o.update(k); return Room(S["name"], i, t=t, q=q, actors=A, **o)
_PP = {}
def propat(act, name, t):
    """where a thing in his hand is at the film time t (from the exported performance)"""
    if act not in _PP: d = np.load(f"{V2}/renders/perf/{act}.npz"); _PP[act] = {k: d[k] for k in d.files if k.startswith("prop|")}
    L = _PP[act][f"prop|{name}|loc"]; x = float(np.clip((t - L2.ACTS[act]["a"]) * FPS, 0, len(L) - 1)); i = int(x); j = min(i + 1, len(L) - 1); return L[i] * (1 - x + i) + L[j] * (x - i)
def stage2(S, t, q=1.0, **k):
    """a free stage with the camera of the shot (no set)"""
    c = CAMS[S["cam"]](t); return Stage(c[0], c[1], c[2], c[3] if len(c) > 3 else 0, int(round(1080 * q)), int(round(1920 * q)), t, **k)
def picture(S, t, q=1.0):
    t = min(max(t, S["a"]), S["b"]); r = S["f"](S, t, q); return r.render() if isinstance(r, Stage) else r
def final(S, t, q=1.0): return finish(picture(S, t, q), int(round(t * FPS)))
def writer(p, q): W_, H_ = int(round(1080 * q)) // 2 * 2, int(round(1920 * q)) // 2 * 2; return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", os.environ.get("CRF", "8"), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", p], stdin=subprocess.PIPE), W_, H_
def sheet(ims, cols, out): ims = ims + [ims[0] * 0] * (-len(ims) % cols); cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)])[..., ::-1], [1, 88])
def main(v):
    m = v[1]; N = lambda x: list(SHOT) if x == "all" else x.split(",")
    if m == "list":
        for S in sorted(SHOT.values(), key=lambda s: s["a"]): print(f"{S['name']:6} {S['a']:7.2f} {S['b']:7.2f} {S['b'] - S['a']:5.2f} s  {S['set'] or '-'}  plates {S['plates']} acts {','.join(S['acts'])}")
    elif m == "order":
        for x in N(v[2]): j = place_order(SHOT[x]); print(x, j and (j["set"], j["frames"]))
    elif m in ("look", "at"):
        q = float(v[3]) if len(v) > 3 else .3; ims = []
        if m == "look": k = int(v[4]) if len(v) > 4 else 6; L = [(SHOT[x], SHOT[x]["a"] + (i + .5) / k * (SHOT[x]["b"] - SHOT[x]["a"])) for x in N(v[2]) for i in range(k)]
        else: L = [([S for S in SHOT.values() if S["a"] <= float(t) < S["b"]][-1], float(t)) for t in v[2].split(",")]
        for S, t in L: t0 = time.time(); im = final(S, F_(t), q).copy(); cv2.putText(im, f"{S['name']} {t:.2f}", (5, im.shape[0] - 6), 0, .42, (90, 255, 120), 1); ims.append(im); print(S["name"], round(t, 2), f"{time.time() - t0:.1f} s", flush=True)
        os.makedirs(V2 + "/previews", exist_ok=True); sheet(ims, int(os.environ.get("COLS", max(1, min(len(ims), int(1900 / ims[0].shape[1]))))), os.environ.get("OUTJPG", V2 + "/previews/look.jpg"))
    elif m == "shots":
        """every shot is written in pieces of 30 pictures, so that stopped work goes on where it was"""
        q = float(v[3]) if len(v) > 3 else 1.0; w, ws = (int(v[4]), int(v[5])) if len(v) > 5 else (0, 1); J = [(S, k) for S in sorted((SHOT[x] for x in N(v[2])), key=lambda s: s["a"]) for k in range(0, count(S), 30)]
        for S, k in J[w::ws]:
            d = f"{OUT}/{S['name']}"; os.makedirs(d, exist_ok=True); p = f"{d}/{k:05d}.mkv"
            if os.path.exists(p): continue
            x, W_, H_ = writer(p + ".part.mkv", q); t0 = time.time(); e = min(k + 30, count(S))
            for i in range(k, e):
                im = final(S, S["a"] + i / FPS, q)[:H_, :W_]
                if im.shape[:2] != (H_, W_): im = cv2.resize(im, (W_, H_))
                x.stdin.write(np.ascontiguousarray(im).tobytes())
            x.stdin.close(); assert x.wait() == 0; os.replace(p + ".part.mkv", p); print(S["name"], k, e, f"{(time.time() - t0) / (e - k):.2f} s each", time.strftime("%H:%M"), flush=True)
