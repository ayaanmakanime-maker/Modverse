"""Supplied footage -> shots. Finds every shot in assets/{doomsday,live_action,comics,animation,secret_wars}, rates it, looks for a face or a bright pair of eyes to use as
the alignment point, draws contact sheets into previews/ and writes data/footage_shots.json. Nothing is ever written into assets/.
   python src/scan.py            scan
   python src/scan.py --assign   also propose slots: data/footage.json (then check it by eye and correct slot, t0, eye)"""
import cv2, numpy as np, json, os, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VID, IMG = (".mp4", ".mov", ".mkv", ".webm", ".m4v"), (".jpg", ".jpeg", ".png", ".webp"); DIR = ["doomsday", "live_action", "comics", "animation", "secret_wars"]
def cascade():
    p = getattr(getattr(cv2, "data", None), "haarcascades", ""); f = os.path.join(p, "haarcascade_frontalface_default.xml"); return cv2.CascadeClassifier(f) if hasattr(cv2, "CascadeClassifier") and os.path.exists(f) else None
FC = cascade()
def anchor(f):
    """where the eyes sit, 0..1; found=False means: set it by hand"""
    h, w = f.shape[:2]; g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    if FC is not None:
        r = FC.detectMultiScale(cv2.equalizeHist(g), 1.12, 5, minSize=(h // 9, h // 9))
        if len(r): x, y, a, b = max(r, key=lambda q: q[2] * q[3]); return [round(float((x + a / 2) / w), 4), round(float((y + b * .40) / h), 4)], True, float(b / h)
    s = cv2.GaussianBlur(np.abs(cv2.Laplacian(g, cv2.CV_32F)), (0, 0), h / 16); y, x = np.unravel_index(np.argmax(s), s.shape); return [round(x / w, 4), round(y / h, 4)], False, 0.0
def shots(p):
    c = cv2.VideoCapture(p); fps = c.get(cv2.CAP_PROP_FPS) or 24; prev = None; cuts, n, mo = [0], 0, []
    while True:
        ok, f = c.read()
        if not ok: break
        s = cv2.resize(f, (64, 36), interpolation=cv2.INTER_AREA); h = cv2.calcHist([cv2.cvtColor(s, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 5, 5], [0, 180, 0, 256, 0, 256]); h = cv2.normalize(h, None, 1, 0, cv2.NORM_L1).ravel()
        if prev is not None:
            d, m = float(np.abs(h - prev[0]).sum() / 2), float(np.abs(s.astype(int) - prev[1]).mean()); mo.append(m)
            if d > .42 and m > 14 and n - cuts[-1] > 4: cuts.append(n)
        prev = (h, s.astype(int)); n += 1
    cuts.append(n); return fps, [(a, b) for a, b in zip(cuts, cuts[1:]) if b - a >= 5], mo
def rate(f): g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); return dict(sharp=round(float(cv2.Laplacian(cv2.resize(g, (640, 360)), cv2.CV_32F).std()), 1), light=round(float(g.mean() / 255), 3), contrast=round(float(g.std() / 128), 3))
def main():
    out, tiles = [], {}
    for d in DIR:
        for p in sorted(glob.glob(f"{ROOT}/assets/{d}/**/*", recursive=True)):
            e = os.path.splitext(p)[1].lower(); rel = os.path.relpath(p, ROOT); T = []
            if e in IMG:
                f = cv2.imread(p)
                if f is None: continue
                a, ok, sz = anchor(f); out.append(dict(file=rel, group=d, kind="image", t0=0, t1=0, eye=a, eye_found=ok, size=sz, **rate(f))); T = [(f, out[-1], len(out) - 1)]
            elif e in VID:
                fps, sh, mo = shots(p); c = cv2.VideoCapture(p)
                for a_, b_ in sh:
                    c.set(cv2.CAP_PROP_POS_FRAMES, (a_ + b_) // 2); ok_, f = c.read()
                    if not ok_: continue
                    a, ok, sz = anchor(f); out.append(dict(file=rel, group=d, kind="video", t0=round(a_ / fps, 3), t1=round(b_ / fps, 3), eye=a, eye_found=ok, size=sz, motion=round(float(np.mean(mo[a_:b_ - 1] or [0])), 1), **rate(f))); T.append((f, out[-1], len(out) - 1))
            if T:
                os.makedirs(f"{ROOT}/previews", exist_ok=True); L = []
                for f, o, i in T:
                    q = cv2.resize(f, (320, max(1, int(320 * f.shape[0] / f.shape[1])))); q = q[:320]; k = np.zeros((344, 320, 3), np.uint8); k[24:24 + len(q)] = q; x, y = int(o["eye"][0] * 320), int(o["eye"][1] * 320 * f.shape[0] / f.shape[1]) + 24; cv2.drawMarker(k, (x, y), (60, 255, 120) if o["eye_found"] else (60, 140, 255), cv2.MARKER_CROSS, 18, 2); cv2.putText(k, f"#{i} {o['t0']}-{o['t1']}s", (4, 16), 0, .42, (255, 255, 255), 1, cv2.LINE_AA); L.append(k)
                while len(L) % 6: L.append(np.zeros_like(L[0]))
                n = "contact_" + os.path.basename(p).rsplit(".", 1)[0].replace(" ", "_") + ".jpg"; cv2.imwrite(f"{ROOT}/previews/{n}", np.concatenate([np.concatenate(L[i:i + 6], 1) for i in range(0, len(L), 6)])); print(rel, len(T), "shots ->", "previews/" + n)
    json.dump(out, open(f"{ROOT}/data/footage_shots.json", "w"), indent=1); print(len(out), "shots or pages in all")
    if "--assign" in sys.argv and out:
        sys.path.insert(0, f"{ROOT}/src"); os.path.exists(f"{ROOT}/data/footage.json") and os.rename(f"{ROOT}/data/footage.json", f"{ROOT}/data/footage_previous.json"); import timeline as TL
        q = lambda o: o["sharp"] * .02 + o["contrast"] + 1.5 * o["eye_found"] + o["size"]; pool = {d: sorted([o for o in out if o["group"] == d], key=q, reverse=True) for d in DIR}; live = pool["doomsday"] + pool["live_action"]; res = []
        want = {"comic": pool["comics"] + pool["secret_wars"], "cel": pool["animation"], "engrave": pool["comics"], None: live}; idx = {}
        for s in TL.SLOTS:
            if s["scene"] in ("pullout", "black", "zero", "hero", "strips", "panels") or (s["a"].get("name") or "").startswith(("sec_", "2026", "counter")): continue
            w = want.get(s["look"]) or live
            if not w: continue
            k = "live" if w is live else s["look"]; o = w[idx.get(k, 0) % len(w)]; idx[k] = idx.get(k, 0) + 1; res.append(dict(slot=s["i"], file=o["file"], t0=o["t0"] + .1, eye=o["eye"], look=None if w is not live else s["look"]))
        json.dump(dict(slots=res), open(f"{ROOT}/data/footage.json", "w"), indent=1); print("proposed", len(res), "slots -> data/footage.json")
if __name__ == "__main__": main()
