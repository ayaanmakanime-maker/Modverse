"""Short moving pictures of the film's own scenes for the twelve month panels of the ending. usage: recap.py [month ...]   -> footage/work/rc_<month>/*.jpg"""
import sys, os, time; os.environ.setdefault("NXTOL", "99")
import film as F
from film import *
import ch1, ch2, ch3, ch4, ch5, acts as AC
SH = {s[0]: s for s in F.SHOTS}
def at(name, k): a, b = SH[name][1:3]; return a + (b - a) * k
PICK = {}                                                                                        # month: (shot, start inside the shot 0..1, seconds)
def pick(m, name, k, n=40): PICK[m] = (name, at(name, k), n)
if __name__ == "__main__":
    names = [s[0] for s in F.SHOTS]; print(names)
    for l in json.load(open(R + "/scripts/recap.json")): pick(*l)
    for m in (sys.argv[1:] or PICK):
        nm, t0, n = PICK[m]; f = SH[nm][3]; a, b = SH[nm][1:3]; d = f"{R}/footage/work/rc_{m}"; os.makedirs(d, exist_ok=True); [os.remove(p) for p in glob.glob(d + "/*.jpg")]; c0 = time.time()
        for i in range(n): x = f(min(t0 + i / 30, b - .03), .36); cv2.imwrite(f"{d}/{i:04d}.jpg", finish(x, i, grain=0, vig=.2)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(m, nm, round(t0, 2), n, f"{time.time() - c0:.0f} s", flush=True)
