"""Small test views of sets. usage: setlook.py write <folder> name:set:x,y,z:lx,ly,lz:lens[:args json] ...   (python of .venv-nx) -> jobs.json for plates.py;  setlook.py show <folder> <out.jpg> [gain]"""
import sys, os, json, glob, numpy as np, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../engine"))
from cam import Cam
d = sys.argv[2]; os.makedirs(d, exist_ok=True)
if sys.argv[1] == "write":
    J = []
    for a in sys.argv[3:]: q = a.split(":", 5); p, l = [np.array([float(v) for v in q[i].split(",")]) for i in (2, 3)]; c = Cam(p[None], l[None], np.array([float(q[4])]), 0.0, 1080, 1920); o = f"{d}/{q[0]}"; os.makedirs(o, exist_ok=True); np.savez(o + "/cam.npz", loc=c.loc, look=c.look, lens=c.lens, roll=np.zeros(1), R=c.R); J.append(dict(set=q[1], args=json.loads(q[5]) if len(q) > 5 else {}, cam=o + "/cam.npz", frames=[0], out=o, scale=float(os.environ.get("SC", .30)), spp=int(os.environ.get("SPP", 20)), threads=4, over=.02, tag=q[0], geo=o + "/geo.npz"))
    json.dump(J, open(d + "/jobs.json", "w"))
else:
    import OpenEXR, look; ims = []
    for o in json.load(open(d + "/jobs.json")):
        p = o["out"] + "/00000.exr"
        if not os.path.exists(p): continue
        f = OpenEXR.File(p); g = {q.name(): next(iter(q.channels.values())).pixels for q in f.parts}; x = sum(np.asarray(g[k][..., :3], np.float32) for k in ("key", "amb", "prac", "fx")) * (float(sys.argv[4]) if len(sys.argv) > 4 else 1); im = look.to8(look.film(look.bloom(x))).copy(); cv2.putText(im, o["tag"], (5, 16), 0, .5, (90, 255, 120), 1); ims.append(im)
    h = max(i.shape[0] for i in ims); cv2.imwrite(sys.argv[3], np.hstack([cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, 4, 0) for i in ims])[..., ::-1], [1, 90])
