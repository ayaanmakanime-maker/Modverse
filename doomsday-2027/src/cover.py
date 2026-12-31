"""Cover picture: Doom with his arms spread, the whole shot, one plain word above him.   python src/cover.py   -> output/DOOMSDAY_2027_V2_COVER.png   (the word lies inside the 3:4 crop of the profile grid)"""
import os; os.environ.setdefault("S", "1")
from core import *; import doom; from typo import flat
a = dict(n="arms", hold=int(os.environ.get("AT", 38)), hh=880, y=1110, c=(.585, .585), z=(1.0, 1.0), g=1.7)
im = show(doom.wide(.5, 1.0, a, lambda im, lay=None: im), 1.05, 1.08, 1.0); put(im, flat("DOOM", "anton", 400, 0, 1.0, (.95, .97, .94), .05, (.8, 1, .88)), 540, 470)
r = np.random.default_rng(4); x, y = grid(W, H); im = im * (1 - .28 * np.clip(np.hypot((x - W / 2) / W, (y - H / 2) / H) * 1.5 - .35, 0, 1))[..., None] + r.normal(0, .007, (H, W, 1))
os.makedirs(f"{ROOT}/output", exist_ok=True); p = os.environ.get("OUT", f"{ROOT}/output/DOOMSDAY_2027_V2_COVER.png"); cv2.imwrite(p, (np.clip(im, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)); print("cover", im.shape, p)
