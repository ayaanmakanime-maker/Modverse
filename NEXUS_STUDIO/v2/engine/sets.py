"""The sets of version 2 (Blender). NEXUS lives inside an archive: one monumental dark hall with ribs, thousands of drawers, pendant lamps and a giant round window. Every story gets its own place in it
or a door out of it. A set is a function that builds geometry and lamps; plates.py renders it, setview.py films it."""
from kit import *
SETS = {}
def setfn(f): SETS[f.__name__] = f; return f
def mats():
    return dict(floor=mat("w:floor", "concrete_floor_02", 3.2, (.17, .18, .21), rough=(.22, .62), bump=.5, wet=.62), wall=mat("w:wall", "concrete_wall_008", 3.0, (.20, .21, .24), rough=(.55, .9), bump=.6, grime=.55), rib=mat("w:rib", "brushed_concrete_03", 2.4, (.16, .17, .20), rough=(.45, .85), bump=.5, grime=.5), steel=mat("w:steel", "metal_plate_02", 1.2, (.13, .14, .16), rough=(.25, .55), metal=1.0, bump=.25, grime=.3), dark=mat("dark", flat=(.012, .013, .016), rough=(.35, .5), spec=.5), brass=mat("w:brass", "metal_plate_02", .9, (.62, .36, .13), rough=(.16, .42), metal=1.0, bump=.12, grime=.35), iron=mat("w:iron", "rusty_metal_02", 1.4, (.22, .20, .20), rough=(.35, .75), metal=.85, bump=.35), white=mat("white", flat=(.72, .73, .76), rough=(.3, .5)), red=mat("redpaint", flat=(.62, .012, .016), rough=(.22, .32), coat=.6, emit=.35, ecol=(1, .02, .03)), black=mat("blacksteel", flat=(.02, .021, .025), rough=(.22, .3), metal=.9))
def arch_path(w, h, n=40):
    """pointed arch: from the floor at -w up to the tip and down at +w"""
    s = h * .46; r = ((h - s) ** 2 + w * w) / (2 * w); t1 = math.asin(min(1, (h - s) / r)); a = np.linspace(0, t1, n); l = np.stack([-w + r - r * np.cos(a), 0 * a, s + r * np.sin(a)], 1); return np.concatenate([[(-w, 0, 0)], l, (l * [-1, 1, 1])[::-1][1:], [(w, 0, 0)]])
def drawers(M, x, y0, y1, z0, z1, side, rng, dw=.46, dh=.23):
    """a wall of small archive drawers; every one holds a day"""
    ny, nz = int((y1 - y0) / dw), int((z1 - z0) / dh); Y, Z = np.meshgrid(y0 + (np.arange(ny) + .5) * (y1 - y0) / ny, z0 + (np.arange(nz) + .5) * (z1 - z0) / nz); Y, Z = Y.ravel(), Z.ravel(); n = len(Y); out = np.abs(rng.normal(0, .012, n)) + (rng.random(n) < .035) * rng.uniform(.06, .22, n); X = np.full(n, x) - side * out / 2; C = np.c_[X, Y, Z]; S = np.c_[.05 + out, np.full(n, (y1 - y0) / ny - .03), np.full(n, (z1 - z0) / nz - .03)]
    boxes(f"drawers{x:.1f}{y0:.1f}", C, S, M["steel"]); f = x - side * (out + .032); boxes(f"plates{x:.1f}{y0:.1f}", np.c_[f, Y, Z + .035], np.c_[np.full(n, .012), np.full(n, .15), np.full(n, .05)], M["brass"]); k = rng.random(n) < .13; boxes(f"leds{x:.1f}{y0:.1f}", np.c_[f[k], Y[k] + .14, Z[k] + .035], (.014, .016, .016), glow("led", (1, .06, .04), 26), group="prac", cast=False); k = rng.random(n) < .05; boxes(f"ledw{x:.1f}{y0:.1f}", np.c_[f[k], Y[k] + .14, Z[k] + .035], (.014, .016, .016), glow("ledw", (.55, .75, 1), 20), group="prac", cast=False)
def hall(M, y0=-14, y1=9, w=5.2, h=10.5, step=3.2, drawer_h=6.6, lamps=True, window=True, seed=1, floor_w=14):
    rng = np.random.default_rng(seed); quad("floor", (0, (y0 + y1) / 2 - 3, 0), (1, 0, 0), (0, 1, 0), floor_w, y1 - y0 + 10, M["floor"], floor=1.0); P = arch_path(w, h); prof = np.array([(-.22, -.34), (.22, -.34), (.22, .10), (.10, .10), (.10, .34), (-.10, .34), (-.10, .10), (-.22, .10)]); ys = np.arange(y0, y1 + .01, step)
    for i, y in enumerate(ys):
        sweep(f"rib{i}", P + [0, y, 0], prof, M["rib"], up=(0, 1, 0)); sweep(f"strip{i}", arch_path(w - .36, h - .42) + [0, y, 0], np.array([(-.012, -.006), (.012, -.006), (.012, .006), (-.012, .006)]), glow("strip", (1, .05, .05), 5.5), up=(0, 1, 0), group="prac", cast=False)
        for sx in (-1, 1): box(f"foot{i}{sx}", (sx * w, y, .35), (.95, .85, .7), M["rib"], bevel=.04)
    for i in range(len(ys) - 1):
        a, b = ys[i] + .30, ys[i + 1] - .30
        for sx in (-1, 1): box(f"back{i}{sx}", (sx * (w + .30), (a + b) / 2, h * .45), (.12, b - a + .7, h * .9), M["wall"]); drawers(M, sx * (w + .16), a, b, .72, drawer_h, sx, rng); box(f"ledge{i}{sx}", (sx * (w + .02), (a + b) / 2, drawer_h + .10), (.50, b - a + .1, .12), M["rib"])
        quad(f"roof{i}", (0, (a + b) / 2, h - .2), (1, 0, 0), (0, 1, 0), 2 * w, b - a + .6, M["wall"])
        if lamps:
            for sx in (-1, 1):
                x, z, y = sx * (w - 1.15), 4.35 + .25 * ((i + (sx > 0)) % 2), (a + b) / 2; tube(f"wire{i}{sx}", (x, y, z), (x, y, h * .80), .008, M["black"], 6); ring(f"shade{i}{sx}", (x, y, z), .02, .20, .05, M["brass"], 28, "z"); tube(f"bulb{i}{sx}", (x, y, z - .05), (x, y, z - .13), .045, glow("bulb", (1, .52, .22), 60), 12, group="prac", cast=False); lamp(f"pend{i}{sx}", "point", (x, y, z - .20), (x, y, 0), 26, (1, .50, .22), .05, group="prac")
    if window: rose(M, y1, w, h)
def rose(M, y, w, h, c=None, r=4.15):
    """end wall with a giant round window"""
    cz = c or 5.35; n = 96; t = np.linspace(0, 2 * np.pi, n, endpoint=False); bx, bz = 9.0, 7.5; d = np.stack([np.sin(t), np.cos(t)], 1); k = np.minimum(bx / np.maximum(np.abs(d[:, 0]), 1e-6), bz / np.maximum(np.abs(d[:, 1]), 1e-6)); o = d * k[:, None]; i_ = d * r
    v = np.concatenate([np.c_[i_[:, 0], np.full(n, y), i_[:, 1] + cz], np.c_[o[:, 0], np.full(n, y), o[:, 1] + cz], np.c_[i_[:, 0], np.full(n, y + .8), i_[:, 1] + cz], np.c_[o[:, 0], np.full(n, y + .8), o[:, 1] + cz]]); q = np.arange(n); z = (q + 1) % n; mesh_ = mesh("endwall", v, np.concatenate([np.stack([q, z, n + z, n + q], 1), np.stack([q, 2 * n + q, 2 * n + z, z], 1), np.stack([2 * n + q, 3 * n + q, 3 * n + z, 2 * n + z], 1)]), M["wall"]); tag(mesh_)
    ring("rimw", (0, y - .05, cz), r - .10, r + .26, .28, M["steel"]); [ring(f"mul{q}", (0, y + .18, cz), q - .045, q + .045, .12, M["black"]) for q in (1.15, 2.55)]
    for i in range(12): a = 2 * np.pi * i / 12; e = V(np.sin(a), 0, np.cos(a)); tube(f"spoke{i}", V(0, y + .18, cz) + e * 1.15, V(0, y + .18, cz) + e * r, .045, M["black"], 8)
    for i in range(24): a = 2 * np.pi * (i + .5) / 24; e = V(np.sin(a), 0, np.cos(a)); tube(f"spok{i}", V(0, y + .18, cz) + e * 2.55, V(0, y + .18, cz) + e * r, .026, M["black"], 6)
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
from clockwork import CC, CR, GEARS, rotT
def clock(M, c=CC, r=CR, hands=True):
    c = np.asarray(c, float); ring("dial0", c, r - .05, r + .17, .22, M["steel"], 160); ring("dial1", c + [0, -.10, 0], r - .31, r - .05, .035, M["black"], 160); ring("dial2", c + [0, -.13, 0], r - .335, r - .305, .05, M["brass"], 160); ring("dial3", c + [0, -.13, 0], r + .10, r + .135, .08, M["brass"], 160); ring("dial4", c + [0, .05, 0], .86, .92, .05, M["steel"], 90)
    for i in range(60): a = 2 * np.pi * i / 60; e = V(np.sin(a), 0, np.cos(a)); big = i % 5 == 0; b = box(f"tick{i}", c + e * (r - .385 - .03 * big) + [0, -.10, 0], (.034 if big else .012, .03, .16 if big else .07), M["brass"] if big else M["white"], rot=(0, math.degrees(a), 0))
    for i, m in enumerate(MONTHS): a = 360 * (i + .5) / 12; e = V(np.sin(np.radians(a)), 0, np.cos(np.radians(a))); text3(f"month{i}", m, c + e * (r - .18) + [0, -.128, 0], .165, glow("month", (1, .90, .78), 1.5), .03, rot=a, group="key")
    for i in range(6): a = 2 * np.pi * (i + .25) / 6; e = V(np.sin(a), 0, np.cos(a)); tube(f"strut{i}", c + e * .18 + [0, .62, 0], c + e * r + [0, .30, 0], .035, M["steel"], 10)
    for n, o, gr, te, th, mt, k in GEARS: gear(n, c + np.array(o), gr, te, th, M[mt], spokes=5 if gr > .3 else 0, mv=n)
    tube("axle", c + [0, -.30, 0], c + [0, .70, 0], .045, M["steel"], 20); disc("cap", c + [0, -.315, 0], .085, .05, M["brass"], 40)
    if hands:
        blade = lambda n, l, w, t, y, m, tail=.22: mesh(n, [c + V(*q) for q in [(-w * .45, y - t / 2, -l * tail), (w * .45, y - t / 2, -l * tail), (w, y - t / 2, l * .04), (w * .30, y - t / 2, l), (-w * .30, y - t / 2, l), (-w, y - t / 2, l * .04), (-w * .45, y + t / 2, -l * tail), (w * .45, y + t / 2, -l * tail), (w, y + t / 2, l * .04), (w * .30, y + t / 2, l), (-w * .30, y + t / 2, l), (-w, y + t / 2, l * .04)]], [(0, 1, 2, 5), (5, 2, 3, 4), (6, 11, 8, 7), (11, 10, 9, 8)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i)[::-1] for i in range(6)], m); tag(blade("hand_h", 1.18, .075, .028, -.17, M["white"]), mv="hand_h"); tag(blade("hand_m", 1.74, .055, .026, -.215, M["white"]), mv="hand_m")
        tube("hand_s", c + [0, -.27, -.46], c + [0, -.27, 1.93], .0135, M["red"], 14, mv="hand_s"); disc("hand_s_w", c + [0, -.27, -.42], .095, .03, M["red"], 40, mv="hand_s"); disc("hand_s_h", c + [0, -.27, 0], .07, .05, M["red"], 40, mv="hand_s"); disc("hand_s_t", c + [0, -.27, 1.70], .05, .022, M["red"], 30, mv="hand_s")
    ring("slot0", (0, c[1], .012), 2.62, 2.70, .024, M["brass"], 90, "z"); boxes("slot", [(0, c[1] - .24, .02), (0, c[1] + .78, .02)], (4.9, .07, .05), M["brass"])
@setfn
def clockhall(warm=1.0, **k):
    """the hall of the archive with the clock of the year and the city behind the window"""
    M = mats(); hall(M); clock(M); world((.006, .009, .018)); quad("city", (0, 30, 7.2), (1, 0, 0), (0, 0, 1), 46, 27, glow("sky", (.10, .12, .22), .45), screen="city", group="fx", cast=False)
    lamp("fire", "area", (0, 15, 9.0), (0, 0, .4), 5200, (1, .62, .46), 5.0, group="fx", beam=1.0); lamp("moonl", "area", (-3.5, 13, 11), (1, -2, .5), 1500, (.34, .52, 1.0), 2.5, group="amb", beam=.5); lamp("keyw", "spot", (1.9, -4.6, 6.4), (0, 1.0, 1.35), 1500, (1, .80, .62), .35, group="key", spot=34, blend=.5, beam=.35); lamp("rimr", "area", (4.3, 2.6, 3.0), (0, .8, 1.2), 130, (1, .07, .05), 1.2, group="prac"); lamp("fillb", "area", (-4.4, -2.0, 3.0), (0, 1, 1.2), 70, (.30, .46, 1.0), 2.0, group="amb")
