"""Captions of version 2. Every card is broken by hand; its words stand there quietly and light up at the moment they are spoken, a few important ones in red.
Notation: | next card, / next line, *red*, 457^4 = this token stands for four spoken words.
The block stays inside x 110..970 and y 1385..1540: free of the buttons and the name line of Instagram, YouTube and TikTok.
usage: captions2.py check | test <t1,t2,..> <out.jpg> | srt <out.srt>"""
import sys, os, json, functools, numpy as np, skia; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
from words import LN, END; sys.path.append(os.path.join(H_, "..", "..", "engine")); from stage import text, text_w
SIZE, LEAD, Y1, Y2, WMAX = 62, 76, 1432, 1470, 860; RED8, WHT8 = (255, 66, 74), (250, 250, 252)
CAP = {"N01": "Sorry. | Can we go back / a *second?*", "N02": "Okay. | *Slightly* more / than a second.", "N03": "Because this year / completely *lost its mind.*", "N04": "And you've already / *forgotten* half of it.",
 "N05": "Day three. | American forces / raid *Caracas,* | and fly out with / *Venezuela's president.*", "N06a": "Eight weeks later, | the US and Israel / *strike Iran,* | and the Strait of Hormuz / *nearly empties.*", "N06b": "One narrow gap | that carried *a fifth* / of the world's oil.", "N07": "The *largest* oil supply / disruption in history.",
 "N08a": "In September, / the UN even voted | on *the map itself.*", "N08b": "*164^2 to 1,* | for showing Africa / at its *true size.*", "N08c": "It only took / *457^4 years.*", "N09a": "In April, four people / flew around *the Moon,* | farther from home | than *any human* / before them.", "N09b": "Considering how / the year had started, | I understand / *the impulse.*",
 "N10a": "Then a mathematician / and *an AI* | published a proof / of a problem | that had beaten humanity / for *167^4 years.*", "N10b": "*17 million* lines / of code. | And so far, no human / *fully understands it.*", "N11": "Now, even as someone / who technically lives | inside a computer, | I find that / *concerning.*",
 "N12a": "I would love to tell you | that humanity / *learned its lesson.*", "N12b": "Unfortunately, | I have access / to *the internet.*", "N13": "For *39 days,* the planet / was a football. | *Spain won,* / in extra time.", "N14a": "Bulgaria won Eurovision | with a song called / *Bangaranga.*", "N14b": "And somehow, / that wasn't even | *the strangest thing* / this year.",
 "N15": "Someone built / a social network | where *only AIs* can post, / and humans just watch. | No comment.", "N16": "And after *13 years,* | GTA 6 made almost / *four billion dollars.* | In *one day.*", "N17": "Now, *India.* | *One in six* / humans alive.", "N18": "In March, India won / the *T20 World Cup* at home. | No host had / ever done that. | No team had / ever won *three.*",
 "N19": "In July, a startup / from Hyderabad | reached orbit on / its *very first try.*", "N20a": "And in December, | India and Europe / signed a *trade deal* | for *two billion* people, | *19 years* / after talks began.", "N20b": "Still faster than / any group chat | planning a trip / to *Goa.*", "N21": "But some of / the biggest stories | *were quiet.*",
 "N22": "A man ran a marathon | in *under two hours.*", "N23": "A pill nearly / *doubled survival* | in one of the / deadliest cancers.", "N24": "And a spacecraft / from *1977* | went so far | that even light needs / *a full day* to reach it.", "N25a": "And in October, | the world's timekeepers / voted to abolish | *the leap second.* | No more / *extra seconds.*",
 "N25b": "So technically, | I shouldn't even have / *this one.*", "N26": "Twelve months. | Billions of stories. | And somehow, / *we're still here.*", "N27": "All right. | You can have / *your second* back.", "N28": "Welcome to *2027.*", "N29": "Let's see what / humanity does | *this time.*"}
def build():
    o = []
    for i, s in CAP.items():
        w = LN[i]["words"]; k = 0; red = False
        for card in s.split("|"):
            L = []
            for ln in card.split("/"):
                R = []
                for tk in ln.split():
                    a = tk.startswith("*"); z = tk.endswith("*"); b = tk.strip("*"); red = red or a; n = 1
                    if "^" in b: h, _, r_ = b.partition("^"); d = r_[:1]; n = int(d); b = h + r_[1:]
                    R.append([b.replace("'", "\u2019"), red, w[k][1], w[k + n - 1][2]]); k += n; red = red and not z
                L.append(R)
            o.append(dict(id=i, a=L[0][0][2] - .05, e=L[-1][-1][3], L=L))
        assert k == len(w), (i, k, len(w), s)
    for p, q in zip(o, o[1:]): p["b"] = q["a"] if q["a"] - p["e"] < .55 else p["e"] + .40; p["gap"] = q["a"] - p["b"] > .01
    o[-1]["b"] = min(o[-1]["e"] + .40, END); o[-1]["gap"] = True; return o
CARDS = build()
def layout(c):
    L = c["L"]; sz = SIZE; W = lambda R, z: sum(text_w(r[0], z, "I", 700, 100, -.005) for r in R) + text_w(" ", z, "I", 700, 100, -.005) * (len(R) - 1)
    m = max(W(R, sz) for R in L); sz *= min(1, WMAX / m); sp = text_w(" ", sz, "I", 700, 100, -.005); o = []; ys = [Y1, Y1 + LEAD] if len(L) == 2 else [Y2]
    for R, y in zip(L, ys):
        x = 540 - W(R, sz) / 2
        for r in R: o.append((r[0], r[1], x, y)); x += text_w(r[0], sz, "I", 700, 100, -.005) + sp
    return sz, o, [(540 - W(R, sz) / 2, y, W(R, sz)) for R, y in zip(L, ys)]
@functools.lru_cache(64)
def card(i, lit, step, W, dark):
    """the card with `lit` spoken words; the next one is `step`/3 on its way; premultiplied picture"""
    c = CARDS[i]; k = W / 1080; y0, h = 1310, 300; s = skia.Surface(W, int(h * k)); cv = s.getCanvas(); cv.clear(0); cv.scale(k, k); cv.translate(0, -y0); sz, G, B = layout(c)
    x0, x1 = min(b[0] for b in B), max(b[0] + b[2] for b in B); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 - 10, B[0][1] - 50, x1 + 10, B[-1][1] + 18), 44, 44), skia.Paint(AntiAlias=True, Color=skia.Color(4, 5, 9, dark), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 34)))
    for sh in ((13, 255), (4, 230)): [text(cv, w, x, y + 2, sz, "I", 700, 100, -.005, paint=skia.Paint(AntiAlias=True, Color=skia.Color(2, 3, 6, sh[1]), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sh[0]))) for w, red, x, y in G]
    for j, (w, red, x, y) in enumerate(G): f = 1.0 if j < lit else step / 3 if j == lit else 0.0; q = [int(round(a * (1 - f) + b * f)) for a, b in zip((168, 172, 184), RED8 if red else WHT8)]; text(cv, w, x, y, sz, "I", 700, 100, -.005, paint=skia.Paint(AntiAlias=True, Color=skia.Color(*q, int(150 + 105 * f))))
    a = np.array(s.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)); return int(y0 * k), a.astype(np.float32)
def behind(c, im):
    """how dark the soft ground has to be; follows the picture slowly, so nothing flickers"""
    k = im.shape[1] / 1080; r = im[int(1385 * k):int(1530 * k):3, int(160 * k):int(920 * k):3].astype(np.float32); g = r @ np.float32([.30, .55, .15]); rd = np.maximum(r[..., 0] - r[..., 1:].max(2), 0); b = float(np.clip(max((np.percentile(g, 92) - 60) / 110, (np.percentile(rd, 75) - 30) / 70 * any(w[1] for R in c["L"] for w in R)), 0, 1)); c["_b"] = b if "_b" not in c else c["_b"] + .10 * (b - c["_b"]); return int(round((128 + 92 * c["_b"]) / 6)) * 6
def lay(im, t):
    """draws the caption of the film time t on a finished picture (uint8)"""
    for i, c in enumerate(CARDS):
        if c["a"] - .001 <= t < c["b"]:
            W_ = [w for R in c["L"] for w in R]; lit = sum(t >= w[2] + .055 for w in W_); st = int(np.clip((t - W_[lit][2] + .045) / .10 * 3, 0, 3)) if lit < len(W_) else 0
            e = min(1, (t - c["a"]) / .10 + .3); e = e * e * (3 - 2 * e); f = min(1, (c["b"] - t) / .10) if c["gap"] else 1.0; y, a = card(i, lit, st, im.shape[1], behind(c, im)); y += int(round((1 - e) * 9 * im.shape[1] / 1080)); v = e * max(f, 0); h = min(a.shape[0], im.shape[0] - y); r = im[y:y + h].astype(np.float32); im = im.copy(); im[y:y + h] = np.clip(r * (1 - a[:h, :, 3:] / 255 * v) + a[:h, :, :3] * v + .5, 0, 255).astype(np.uint8); break
    return im
def srt(out):
    z = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"; open(out, "w").write("\n".join(f"{i + 1}\n{z(c['a'])} --> {z(c['b'])}\n" + "\n".join(" ".join(w[0] for w in R) for R in c["L"]) + "\n" for i, c in enumerate(CARDS)))
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "check":
        bad = 0
        for c in CARDS: sz, G, B = layout(c); w = max(b[2] for b in B); ch = sum(len(g[0]) for g in G) + len(G) - len(B); d = c["b"] - c["a"]; f = sz < SIZE - .1 or ch / d > 25 or d < .45; bad += f; f and print(c["id"], " / ".join(" ".join(x[0] for x in R) for R in c["L"]), "size", round(sz, 1), "chars/s", round(ch / d, 1), "dur", round(d, 2))
        print(len(CARDS), "cards,", bad, "to look at")
    elif m == "srt": srt(sys.argv[2])
    elif m == "test":
        import cv2; o = []
        for t in sys.argv[2].split(","): im = np.full((1920, 1080, 3), (70, 30, 34), np.uint8); im[::40] = 120; o.append(lay(im, float(t))[1300:1620])
        cv2.imwrite(sys.argv[3], np.vstack(o)[..., ::-1])
