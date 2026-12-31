"""Cover picture: the finished world with the title standing behind its horizon.   python src/cover.py   -> output/DOOMSDAY_2027_COVER.png (words inside the 3:4 crop of the profile grid)"""
import os; os.environ.setdefault("S", "1")
from core import *; import scenes, typo; from typo import metal, flat
def T(img, lay=None):
    if lay == "back":
        z = typo.fitsize("DOOMSDAY", "anton", 940); glowdisc(img, 540, 640, 620, LEM, .10); put(img, metal("DOOMSDAY", "anton", z, 0, 1.55, "steel", 13, (0, 40), glow=.06), 540, 560)
    if lay == "front": put(img, metal("THE END OF 2026", "oswald", 66, .30, 1.0, "white", 2.4, (0, 4)), 540, 262)
    return img
im = scenes.hero(7.12, 7.2, {"burst": 0}, T); im = show(im, 1.05, 1.08, 1.0); r = np.random.default_rng(4); x, y = grid(W, H); im = im * (1 - .16 * np.clip(np.hypot((x - W / 2) / W, (y - H / 2) / H) * 1.5 - .35, 0, 1))[..., None] + r.normal(0, .010, (H, W, 1)); os.makedirs(f"{ROOT}/output", exist_ok=True); cv2.imwrite(f"{ROOT}/output/DOOMSDAY_2027_COVER.png", (np.clip(im, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)); print("cover", im.shape)
