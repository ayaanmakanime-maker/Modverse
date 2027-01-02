"""Where every shot begins (film seconds), tied to the spoken words. Used by performances, shots and sound."""
from actlib2 import W, E, END
PUSH0, FLING = W("N02", "slightly") - .05, W("N02", "second") + .02                                 # he leans into the hand; it gets away
STEPB = W("N01", "second", end=True) + .02                                                       # one step back
LET = W("N27", end=True) + .46                                                                   # he opens his fingers
SNAP = LET + .17                                                                                 # midnight
CUT = [("S01", 0), ("S01b", 1.30), ("S02", 2.0333), ("S03", W("N02") - .06), ("S04", W("N03") - .14), ("S04b", W("N04") - .12), ("S05", W("N05") - .18), ("S05b", W("N05", "and") - .12), ("S06", W("N06a") - .14), ("S06b", W("N06a", "Strait") - .40), ("S06c", W("N06b") - .10), ("S07", W("N07") - .14),
       ("S08", W("N08a") - .14), ("S08b", W("N08b") - .08), ("S08c", W("N08c") - .20), ("S09", W("N09a") - .16), ("S09b", W("N09a", "farther") - .22), ("S09c", W("N09b") - .14), ("S10", W("N10a") - .16), ("S10b", W("N10b") - .10), ("S11", W("N11") - .24), ("S12", W("N12a") - .30), ("S12b", W("N12b") - .06), ("S13", W("N13") - .16), ("S13b", W("N13", "Spain") - .18), ("S14", W("N14a") - .10), ("S14b", W("N14b") - .10),
       ("S15", W("N15") - .14), ("S15b", W("N15", "comment") - .62), ("S16", W("N16") - .22), ("S17", W("N17") - .18), ("S18", W("N18") - .14), ("S18b", W("N18", "No") - .12), ("S18c", W("N18", "No", 1) - .10), ("S19", W("N19") - .14), ("S19b", W("N19", "reached") - .12), ("S20", W("N20a") - .14), ("S20b", W("N20a", "nineteen") - .12), ("S20c", W("N20b") - .22), ("S21", W("N21") - .34), ("S22", W("N22") - .24), ("S23", W("N23") - .28), ("S23b", W("N23", "nearly") - .10),
       ("S24", W("N24") - .30), ("S24b", W("N24", "even") - .20), ("S25", W("N25a") - .34), ("S25b", W("N25b") - .24), ("S26", W("N26") - .34), ("S27", W("N27") - .30), ("S28", SNAP - .034), ("S29", W("N29") - .42), ("S30", E("N29") + .46), ("END", END)]
T0 = {n: round(t * 30) / 30 for n, t in CUT}; _n = [n for n, _ in CUT]; T1 = {n: T0[m] for n, m in zip(_n, _n[1:])}
