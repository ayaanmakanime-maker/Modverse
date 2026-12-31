"""Cover picture for the Doom cut: Doom from the supplied film clip, the title standing behind his hood.   python src/cover.py   -> output/DOOMSDAY_2027_COVER.png   (all words lie inside the 3:4 crop of the profile grid)"""
import os; os.environ.setdefault("S", "1")
from core import *; import doom, typo; from typo import metal, flat; from scenes import glowdisc
def T(img, lay=None):
    if lay == "back":
        glowdisc(img, 540, 760, 700, LEM, .16); put(img, metal("DOOMSDAY", "anton", typo.fitsize("DOOMSDAY", "anton", 985), 0, 1.75, os.environ.get("STY", "white"), 12, (0, 44), glow=.10), 540, 485)
    if lay == "front":
        x, y = grid(W, H); img = img * (1 - .86 * smn(1120 * S, 1420 * S, y) * smn(1920 * S, 1700 * S, y) ** .3)[..., None].astype(np.float32); put(img, metal("THE END OF 2026", "oswald", 104, .07, 1.15, "white", 5, (0, 10), glow=.05), 540, 1490); put(img, flat("31.12.2026  23:59:57", "monob", 46, .10, 1.0, (.06, 1.0, .40), glow=.25), 540, 1602)
    return img
a = dict(n="begin", hold=float(os.environ.get("AT", 10)), D=(float(os.environ.get("DD", 165)),) * 2, at=(540, float(os.environ.get("AY", 880))), g=1.9, back=.62, matte=1)
im = doom.clip(.5, 1.0, a, T); im = show(im, 1.05, 1.08, 1.0); r = np.random.default_rng(4); x, y = grid(W, H); im = im * (1 - .30 * np.clip(np.hypot((x - W / 2) / W, (y - H / 2) / H) * 1.5 - .35, 0, 1))[..., None] + r.normal(0, .008, (H, W, 1)); os.makedirs(f"{ROOT}/output", exist_ok=True); p = os.environ.get("OUT", f"{ROOT}/output/DOOMSDAY_2027_COVER.png"); cv2.imwrite(p, (np.clip(im, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)); print("cover", im.shape, p)
