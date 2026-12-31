"""Markers for syncing a song by hand in any editor: output/markers.csv (every cut, beat, bar and word) and output/markers_resolve.edl (DaVinci Resolve: Timelines > Import > Timeline Markers from EDL)."""
import csv, json, os; import timeline as TL
ROOT = TL.ROOT; M = []; what = dict(shot="3D shot", dial="clock face", one="world", pair="two worlds", city="city", iris="eye", panels="floating panels", eclipse="eclipse", pullout="opening", strips="three realities", black="BLACK, silence", zero="00:00:00", hero="the last world", wide="whole picture", stack="several pictures at once", clip="clip", tri="three realities", god="God Emperor", pages="flight through the pages", finale="the last world, then back into the mask")
for s in TL.SLOTS: M.append((TL.sec(s["b"]), "cut", f"{what.get(s['scene'], s['scene'])}{' / ' + s['look'] if s['look'] else ''}{' (' + s['a']['name'] + ')' if s['a'].get('name') else ''}{' ' + s['a']['n'] if 'n' in s['a'] else ''}", round(float(s["imp"]), 2)))
for s in TL.SLOTS:
    for t in s["ty"]:
        if t["at"] >= 0: M.append((TL.sec(s["b"] + max(0, t["at"])), "word", TL.TXT.get(t["key"], t.get("raw", "")).replace("\n", " "), ""))
for b in range(TL.BEATS + 1): M.append((TL.sec(b), "bar" if b % 4 == 0 else "beat", f"bar {b // 4 + 1}" if b % 4 == 0 else f"beat {b}", ""))
M.sort(key=lambda m: (round(m[0], 4), ["cut", "word", "bar", "beat"].index(m[1]))); tc = lambda t: (lambda f: f"{f // 3600:02d}:{f // 60 % 60:02d}:{f % 60:02d}")(int(round(t * 60)))
with open(f"{ROOT}/output/markers.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["seconds", "minutes:seconds:frames (60 fps)", "frame", "kind", "note", "impact"]); [w.writerow([f"{t:.4f}", tc(t), round(t * 60), k, n, i]) for t, k, n, i in M]
with open(f"{ROOT}/output/markers_resolve.edl", "w") as f:
    f.write("TITLE: DOOMSDAY 2027\nFCM: NON-DROP FRAME\n\n"); n = 0
    for t, k, note, i in M:
        if k == "beat" or t >= TL.sec(TL.BEATS): continue
        n += 1; q = int(round(t * 60)); g = lambda q: f"01:{q // 3600:02d}:{q // 60 % 60:02d}:{q % 60:02d}"; f.write(f"{n:03d}  001      V     C        {g(q)} {g(q + 1)} {g(q)} {g(q + 1)}\n |C:ResolveColor{dict(cut='Green', word='Yellow', bar='Blue')[k]} |M:{note} |D:1\n\n")
print(len(M), "markers")
