"""All shots of version 2."""
import film2 as F2; from film2 import *; import clockwork as CW, acts2 as A2
A = L2.ACTS
# ---------------------------------------------------------------- the clock
@shot2("S02", 2.02, W("N02"), set="clockhall", mv=CW.moves, plates=2, acts=["S02"], room=dict(focus=2.6, fstop=.5, haze=.42))
def _(S, t, q): s = room(S, t, q); s.see(); s.him(); return s
if __name__ == "__main__": main(sys.argv)
