"""The flowing cut (version 3), in beats of the slowed song. One line per shot:
  b     beat on which the picture has arrived (the way in starts before it, the way out runs past the next one)
  n     picture source: film shots from wide.py, a_ cartoons, c_ comics        fr = first and last source frame used, ramp = how much slower the middle is than the ends
  cam   (x, y, height) of the camera at the start and at the end: the point of the picture in the middle of the screen, and how high the picture stands on the screen (1920 = screen)
  tr    how it arrives: (kind, beats it takes, options)       eyes = (x, y, distance) of the eyes at the start and the end, for the cuts on Doom's face"""
from mix_smooth import BEAT, BEATS
DRUMS, STOPS, MOTES = 7, ((38, 39), (46, 47)), .5
def shot(b, n, cam, tr=None, **k): d = dict(b=b, n=n, cam=cam, **k); d.update(dict(tr=tr) if tr else {}); return d
SHOTS = [
    # alone in the dark: only the melody
    shot(0, "eye", [(.345, .47, 1400), (.368, .46, 1560)], fr=(9, 31), g=1.5, ramp=.1, pre=-.36),
    shot(2.6, "church", [(.410, .50, 1130), (.560, .52, 1210)], ("melt", 1.3, dict(glow=.35)), fr=(8, 56), g=1.55, ramp=.3),
    shot(4.8, "cowl", [(.690, .47, 1290), (.712, .47, 1390)], ("zoom", 1.25, dict(z=2.3, at=(.58, .67))), fr=(2, 40), g=2.0, ramp=.25, eyes=[(.70, .47, .1), (.752, .462, .1)]),
    # the beat comes in, he walks
    shot(7, "ent", [(.476, .55, 1190), (.507, .57, 1270)], ("eye", 1.15, dict(z=6.5, lead=.62, r=(.12, .05))), fr=(0, 41), g=1.65, ramp=.45, eyes=[(.474, .235, .026), (.506, .36, .028)]),
    shot(10, "throne", [(.484, .50, 1130), (.484, .49, 1320)], ("zoom", 1.1, dict(z=.52)), fr=(62, 114), g=1.35, ramp=.4),
    shot(12.5, "army", [(.585, .50, 1150), (.552, .50, 1250)], ("slide", 1.15, dict(d=(0, -1), seam=.42)), fr=(9, 51), g=1.35, ramp=.4),
    # one Doom, every reality
    shot(15, "a_front", [(.530, .49, 1190), (.526, .48, 1270)], ("melt", 1.05, dict(glow=.7, tint=(.75, 1.1, .8))), fr=(.8, 4.2), g=.92, ramp=0, vel=.3, eyes=[(.533, .30, .1085), (.533, .295, .1085)]),
    shot(17, "c_god", [(.518, .55, 1290), (.522, .53, 1210)], ("face", 1.0, {}), g=.92, par=(26, 10, .05), eyes=[(.520, .276, .048), (.520, .276, .048)]),
    shot(19, "a_spell", [(.5, .495, 1965), (.5, .485, 2060)], ("face", 1.0, {}), fr=(2, 34), g=.62, ramp=-.25, eyes=[(.534, .2615, .199), (.534, .2615, .199)]),
    shot(21, "c_statue", [(.5, .47, 1560), (.5, .50, 1650)], ("face", 1.0, {}), g=.95, par=(18, 14, .06), eyes=[(.5, .168, .3135), (.5, .168, .3135)]),
    # they feel him coming
    shot(23, "cap", [(.635, .50, 1190), (.690, .50, 1220)], ("slide", .95, dict(d=(1, 0))), fr=(8, 28), g=1.45, ramp=.3),
    shot(24.25, "reed", [(.350, .50, 1200), (.405, .50, 1230)], ("slide", .85, dict(d=(1, 0))), fr=(11, 31), g=1.3, ramp=.3),
    shot(25.5, "shuri", [(.390, .50, 1190), (.435, .50, 1220)], ("slide", .85, dict(d=(1, 0))), fr=(0, 13), g=1.1, ramp=.2),
    shot(26.75, "cycfire", [(.520, .50, 1190), (.565, .50, 1220)], ("slide", .85, dict(d=(1, 0))), fr=(4, 26), g=2.7, ramp=.3),
    shot(28, "a_split", [(.530, .48, 1210), (.524, .48, 1310)], ("zoom", 1.0, dict(z=1.9, rot=14)), fr=(2, 21), g=1.3, ramp=0, bolt=1, seam=.022, eyes=[(.537, .34, .226), (.522, .35, .20)]),
    shot(29.5, "c_mask", [(.49, .52, 1370), (.49, .50, 1450)], ("face", .9, {}), g=.95, par=(16, 10, .06), eyes=[(.49, .442, .575), (.49, .442, .575)]),
    # the storm
    shot(31, "silh", [(.530, .50, 1150), (.575, .52, 1230)], ("eye", 1.1, dict(z=5.0, lead=.6, r=(.16, .04), side=1)), fr=(0, 15), g=1.05, ramp=.2),
    shot(32.5, "thorhd", [(.455, .50, 1180), (.485, .50, 1250)], ("zoom", .9, dict(z=1.9, at=(.42, .5))), fr=(4.2, 13), g=1.05, ramp=.1),
    shot(33.75, "prof", [(.590, .50, 1190), (.700, .50, 1240)], ("slide", .9, dict(d=(1, 0))), fr=(3, 11), g=1.08, ramp=.1),
    shot(35.3, "mask", [(.625, .49, 1180), (.650, .48, 1290)], ("melt", .95, dict(glow=.4)), fr=(0, 18), g=2.5, ramp=.25),
    shot(37, "ground", [(.350, .50, 1220), (.470, .50, 1160)], ("zoom", .9, dict(z=.56)), fr=(0, 12), g=1.0, ramp=.1),
    # the song holds its breath
    shot(38.1, "a_eyes", [(.498, .46, 1200), (.498, .45, 1270)], ("melt", .8, dict(glow=.5, tint=(.7, 1.1, .8))), fr=(1.5, 7), g=1.15, ramp=.2),
    shot(39.4, "c_page", [(.600, .435, 2300), (.600, .565, 2300)], ("melt", 1.0, dict(glow=.3, push=.10)), g=.80, par=(14, 6, .03)),
    # all of them were him; his eye closes with the last note and the film begins again
    shot(41.5, "arms", [(.560, .48, 1160), (.585, .47, 1260)], ("zoom", 1.2, dict(z=2.1, at=(.27, .50))), fr=(0, 62), g=1.5, ramp=.35),
    shot(44.4, "cowl", [(.725, .47, 1330), (.700, .47, 1420)], ("zoom", 1.25, dict(z=2.6, at=(.50, .36))), fr=(40, 4), g=2.0, ramp=.15, eyes=[(.752, .462, .1), (.70, .47, .1)]),
]
LOOP = ("fade", 1.1, {})
WORDS = []
