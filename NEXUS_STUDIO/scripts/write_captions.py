"""Caption cards of episode 001: short phrases, at most two lines, key words between * * in red; times come from the word timestamps.
usage: write_captions.py   -> scripts/captions.json and exports/NEXUS_CAPTIONS.srt"""
import json, os, re; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = dict(
    N01=[(7, "Sorry. Can we go/back a *second*?")],
    N02=[(1, "Okay."), (5, "Slightly more/than a *second*.")],
    N03=[(6, "Because somewhere between/January and December,"), (6, "this year completely/*lost its mind*.")],
    N04=[(3, "And chances are,"), (6, "you've already *forgotten*/half of it.")],
    N05=[(2, "*Day three*."), (4, "American forces/raid *Caracas*,"), (6, "and fly out with/*Venezuela's president*.")],
    N06=[(3, "Eight weeks later,"), (6, "the US and Israel/*strike Iran*,"), (7, "and the Strait of Hormuz/*nearly empties*."), (5, "One narrow gap/that carried"), (6, "*a fifth* of/the world's oil.")],
    N07=[(7, "The largest oil supply/*disruption in history*.")],
    N08=[(10, "In September, the UN even/voted on *the map itself*."), (4, "*164 to 1*,"), (7, "for showing *Africa*/at its *true size*."), (8, "It only took/*457 years*.")],
    N09=[(8, "In April, four people/flew *around the Moon*,"), (8, "farther from home than/*any human* before them."), (6, "Considering how/the year had started,"), (4, "I understand/*the impulse*.")],
    N10=[(9, "Then a mathematician and/an *AI* published a proof"), (7, "of a problem that had/beaten humanity"), (6, "for *167 years*."), (5, "*17 million* lines/of code."), (7, "And so far,/*no human* understands it.")],
    N11=[(5, "Now, even as someone who"), (5, "technically lives/inside a computer,"), (4, "I find that/*concerning*.")],
    N12=[(6, "I would love to tell you"), (5, "that humanity/learned its lesson."), (1, "Unfortunately,"), (6, "I have access to/*the internet*.")],
    N13=[(3, "For *39 days*,"), (5, "the planet/was a football."), (5, "*Spain won*,/in extra time.")],
    N14=[(3, "Bulgaria won/Eurovision"), (5, "with a song called/*Bangaranga*."), (5, "And somehow,/that wasn't even"), (5, "the *strangest* thing/this year.")],
    N15=[(5, "Someone built/a social network"), (5, "where *only AIs*/can post,"), (4, "and humans/just watch."), (2, "No comment.")],
    N16=[(4, "And after/*thirteen years*,"), (7, "GTA Six made almost/*four billion dollars*."), (3, "In *one day*.")],
    N17=[(2, "Now, *India*."), (5, "*One in six*/humans alive.")],
    N18=[(10, "In March, *India won*/the T20 World Cup at home."), (6, "*No host* had ever/done that."), (6, "*No team* had ever/won three.")],
    N19=[(6, "In July, a startup/from *Hyderabad*"), (7, "reached orbit on/its *very first try*.")],
    N20=[(6, "And in December,/India and Europe"), (8, "signed a trade deal for/*two billion people*,"), (5, "*nineteen years*/after talks began."), (6, "Still faster than/any group chat"), (5, "planning a trip/to *Goa*.")],
    N21=[(8, "But some of the biggest/stories were *quiet*.")],
    N22=[(5, "A man ran a marathon"), (4, "in *under two hours*.")],
    N23=[(5, "A pill *nearly doubled*/survival"), (6, "in one of the/deadliest cancers.")],
    N24=[(5, "And a spacecraft/from *1977*"), (6, "went so far that/even light"), (7, "needs *a full day*/to reach it.")],
    N25=[(6, "And in October,/the world's timekeepers"), (6, "voted to abolish/*the leap second*."), (4, "No more/extra seconds."), (2, "So technically,"), (6, "I shouldn't even/have *this one*.")],
    N26=[(2, "*Twelve months*."), (3, "Billions of stories."), (5, "And somehow,/we're *still here*.")],
    N27=[(2, "All right."), (6, "You can have/*your second* back.")],
    N28=[(3, "Welcome to *2027*.")],
    N29=[(7, "Let's see what humanity/does *this time*.")])
def stamp(t): ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
def main():
    T = json.load(open(R + "/scripts/timing.json")); o = []
    for l in T["lines"]:
        if l["id"] not in C: continue
        w = l["words"]; k = 0; assert sum(n for n, _ in C[l["id"]]) == len(w), (l["id"], sum(n for n, _ in C[l["id"]]), len(w))
        for n, tx in C[l["id"]]: o.append(dict(a=round(w[k][1] - .05, 3), b=round(w[k + n - 1][2] + .22, 3), text=tx, line=l["id"])); k += n
    for p, q in zip(o, o[1:]):
        if q["a"] - p["b"] < .30: p["b"] = q["a"]                                               # no flicker between neighbours
    json.dump(o, open(R + "/scripts/captions.json", "w"), indent=1, ensure_ascii=False)
    with open(R + "/exports/NEXUS_CAPTIONS.srt", "w", encoding="utf-8") as f:
        for i, c in enumerate(o, 1): f.write(f"{i}\n{stamp(c['a'])} --> {stamp(c['b'])}\n" + c["text"].replace("*", "").replace("/", "\n") + "\n\n")
    d = [c["b"] - c["a"] for c in o]; print(len(o), "cards, shortest", round(min(d), 2), "s, longest line", max(len(x) for c in o for x in c["text"].replace("*", "").split("/")), "characters;", "fastest reading", round(max(len(c["text"]) / (c["b"] - c["a"]) for c in o), 1), "characters per second")
if __name__ == "__main__": main()
