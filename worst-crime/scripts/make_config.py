"""Shot list -> config/film.json and analysis/storyboard.json. Every cut is tied to a word in analysis/word_timestamps.json."""
import json
FPS, FRAMES = 24, 2155
words = json.load(open("analysis/word_timestamps.json"))["words"]
def wt(n, after=0.0):
    """start of the first word equal to n at or after a time (punctuation ignored)"""
    return next(w["s"] for w in words if w["w"].strip(".,?").lower() == n.lower() and w["s"] >= after)
LEAD = 0.07  # pictures cut a hair before the word
# id, start, poem line, what we see, print style, cues {name: time}
SC = [
 ("S01", 0.0, "The worst crime in all of mankind.", "Colour plates slam into register: a neon city canyon at night, searchlights, a billboard carrying the poem's title. The camera drops down the face of the towers.", "Neon city", {"crime": wt("crime", 0), "mankind": wt("mankind", 0)}),
 ("S02", wt("They", 3) - LEAD, "They caught this man, we all know who he is.", "A searchlight pins Adam to a brick wall, hands up. Three panels slam in: eyes, profile, mugshot.", "Neon city / panels", {"man": wt("man", 3), "know": wt("know", 3), "who": wt("who", 3), "he": wt("he", 3), "is": wt("is", 3)}),
 ("S03", wt("It", 5.3) - LEAD, "It was the strangest thing we'd all seen in years.", "Six windows light up one after another; neighbours lean out, gape, lift their phones.", "Comic window grid", {"strangest": wt("strangest", 5.3), "seen": wt("seen", 5.3), "years": wt("years", 5.3)}),
 ("S04", wt("arrested", 7.4) - 0.04, "They arrested him on his way to the gym,", "Adam walks to the gym with his kit bag; police lights sweep up behind him.", "Neon city", {"way": wt("way", 7.4)}),
 ("S05", wt("way", 8.5) + 0.12, "(on his way to the gym)", "Close on his wrists: the cuffs snap shut; the kit bag drops, a dumb-bell rolls out.", "Impact frame", {"gym": wt("gym", 8.5)}),
 ("S06", wt("there's", 9.6) - LEAD, "and there's a lot of confusion about what he did.", "Adam's face slips between clashing print versions of himself while whispering mouths crowd in.", "Glitch / plate slip", {"confusion": wt("confusion", 9.6), "did": wt("did", 9.6)}),
 ("S07", wt("See", 11.7) - LEAD, "See, he slept with that girl, and she had his kid,", "Watercolour memory: two heads together at a window. The wash runs down the paper and becomes her, holding a baby.", "Watercolour", {"slept": wt("slept", 11.7), "had": wt("had", 11.7), "kid": wt("kid", 11.7)}),
 ("S08", wt("kid", 14.5) - 0.43, "and the kid didn't know who his father is,", "A small boy lowers his crayon drawing: Mum, me, and a father with no face.", "Crayon and wash", {"know": wt("know", 13.9), "father": wt("father", 13.9)}),
 ("S09", wt("good", 16.4) - 0.27, "and the good book states that's a hell of a sin.", "A stained-glass angel wakes in its leading and points straight down; the panes at its feet catch fire.", "Stained glass", {"book": wt("book", 16.4), "hell": wt("hell", 16.4), "sin": wt("sin", 16.4)}),
 ("S10", 18.6, "A man must provide, that's 5:8-10.", "Old engraving: Adam climbs a stair of stone tablets with a house, a pram and a tower of groceries on his back.", "Engraving", {"provide": wt("provide", 18.3), "five": wt("5-8-10", 18.3)}),
 ("S11", wt("was", 21.2) - LEAD, "It was the prettiest court, an all-female jury,", "The courtroom: gilt, flowers, chandeliers. Twelve women in the jury box turn their heads together.", "Baroque court", {"prettiest": wt("prettiest", 21.2), "jury": wt("jury", 21.2)}),
 ("S12", wt("lot", 23.5) - 0.12, "and a lot of us said, that's a stitch-up, surely,", "Adam's friends mutter in the gallery. A needle comes through the paper and sews the panel shut.", "Panel and thread", {"stitch": wt("stitch-up", 23.5), "surely": wt("surely", 23.5)}),
 ("S13", wt("but", 25.5) - LEAD, "but the female judge", "The judge rises from the bottom of the frame, colossal, gavel in hand.", "Baroque court", {"judge": wt("judge", 25.5)}),
 ("S14", wt("all", 26.4) - LEAD, "and all the law girlies,", "Three lawyers stride at us as torn-paper cut-outs on photocopied stripes.", "Punk collage", {"law": wt("law", 26.4), "girlies": wt("girlies", 26.4)}),
 ("S15", wt("verdict", 28) - 0.12, "the verdict arrived in just one minute thirty.", "A stopwatch tears round to 1:30. The gavel comes down.", "Impact frame", {"one": wt("one", 28), "thirty": wt("thirty", 28)}),
 ("S16", wt("brothers", 30.4) - 0.42, "And all my brothers, we cried at the sentence.", "Locker room: four enormous men weep and hold each other.", "Neon city", {"brothers": wt("brothers", 30.4), "cried": wt("cried", 30.4), "sentence": wt("sentence", 30.4)}),
 ("S17", wt("rushed", 32.5) - 0.12, "They rushed through the bill with such evil intention,", "The bill flies down a tunnel of hands that stamp and sign it; the judge smiles in the dark.", "Speed lines", {"bill": wt("bill", 32.5), "evil": wt("evil", 32.5), "intention": wt("intention", 32.5)}),
 ("S18", wt("said", 34.7) - LEAD, "said, from this day forth, all men who are dads", "The judge, a hologram as tall as the city, addresses streets full of men holding babies.", "Hologram", {"day": wt("day", 34.7), "men": wt("men", 34.7), "dads": wt("dads", 34.7)}),
 ("S19", wt("do", 37) - LEAD, "who do not give up all that they have,", "Hands reach in from every edge and strip him: watch, keys, wallet, hoodie, colour.", "Colour drain", {"give": wt("give", 37), "all": wt("all", 37), "have": wt("have", 37)}),
 ("S20", wt("blood", 39.4) - 0.06, "in blood, sweat, and tears, and physical pain,", "Four panels slam down the page: a taped fist, a wet brow, an eye, clenched teeth.", "Panels", {"blood": wt("blood", 39.4), "sweat": wt("sweat", 39.4), "tears": wt("tears", 39.4), "pain": wt("physical", 39.4)}),
 ("S21", wt("raise", 42) - 0.12, "to raise a child in God's good name,", "He lifts the baby into gilded light.", "Icon / gold leaf", {"child": wt("child", 42), "name": wt("name", 42)}),
 ("S22", wt("must", 43.6) - LEAD, "must live out their lives in permanent shame,", "One walk across three panels: young, middle-aged, old. The shadows of pointing hands follow him.", "Panels, colour drained", {"lives": wt("lives", 43.6), "permanent": wt("permanent", 43.6), "shame": wt("shame", 43.6)}),
 ("S23", wt("must", 46.4) - LEAD, "must risk their health and be labelled insane,", "An X-ray: ribs, a stumbling heart. A stamp hits his file.", "Anaglyph X-ray", {"health": wt("health", 46.4), "insane": wt("insane", 46.4)}),
 ("S24", wt("feeling", 48.5) - 0.12, "for feeling the burden of an unwanted life is a dangerous promise to make.", "He crosses a tightrope under a dark planet with a sleeping child drawn in its stars. The rope frays.", "Kirby cosmos", {"burden": wt("burden", 48.5), "life": wt("life", 48.5), "dangerous": wt("dangerous", 48.5), "make": wt("make", 48.5)}),
 ("S25", wt("wife", 51.9) - 0.12, "And his wife shall not be responsible or held in contempt.", "His wife on a pool float, sunglasses, a drink. The summons lands on the water; she flicks it away.", "Flat pastel pop", {"wife": wt("wife", 51.9), "not": wt("not", 51.9), "responsible": wt("responsible", 51.9), "contempt": wt("contempt", 51.9)}),
 ("S26", 54.72, "And at this part, a chill to my spine was sent", "Ice climbs his spine, one vertebra at a time.", "Anaglyph X-ray", {"chill": wt("chill", 54.6), "spine": wt("spine", 54.6), "sent": wt("sent", 54.6)}),
 ("S27", wt("when", 57.2) - LEAD, "when they chose castration as punishment.", "Every hand on the jury goes up. A giant pair of shears closes on a stem of two cherries.", "Impact frame", {"chose": wt("chose", 57.2), "castration": wt("castration", 57.2), "punishment": wt("punishment", 57.2)}),
 ("S28", wt("If", 60) - LEAD, "If he can't raise a child or can't close his legs,", "Split page: a father losing an argument with a crying baby; a pair of knees in the dock, wide apart, told to close.", "Split panel", {"child": wt("child", 60), "or": wt("or", 60), "close": wt("close", 60), "legs": wt("legs", 60)}),
 ("S29", wt("then", 62.3) - LEAD, "then his right to create is forfeit, she said.", "The judge reads it out. FORFEIT is stamped across a golden tree and its leaves go out.", "Baroque court", {"right": wt("right", 62.3), "create": wt("create", 62.3), "forfeit": wt("forfeit", 62.3), "she": wt("she", 62.3)}),
 ("S30", wt("with", 65.4) - 0.12, "And with tears in his eyes, he said,", "One eye fills. The court is reflected in it.", "Extreme close-up", {"tears": wt("tears", 65.4), "eyes": wt("eyes", 65.4)}),
 ("S31", wt("I'm", 66.9) - LEAD, "I'm sorry, but don't tell me what to do with my body.", "Adam to camera. The court falls away until there is only him, and every colour comes back at once.", "All styles", {"sorry": wt("sorry", 66.9), "dont": wt("don't", 66.9), "tell": wt("tell", 66.9), "my": wt("my", 66.9), "body": wt("body", 66.9)}),
 ("S32", wt("Then", 69.9) - LEAD, "Then the lights came on,", "House lights. The halftone, the ink rims and the neon switch off; he is an actor on a stage, blinking.", "Print effects off", {"lights": wt("lights", 69.9), "on": wt("on", 69.9)}),
 ("S33", wt("walls", 71.1) - 0.14, "and the walls collapsed,", "The painted court tips over backwards, flat by flat, onto the boards.", "Stage, flat light", {"walls": wt("walls", 71.1), "collapsed": wt("collapsed", 71.1)}),
 ("S34", 72.38, "and the audience cheered, and everyone clapped,", "The audience, on its feet.", "Stage, flat light", {"cheered": wt("cheered", 72.2), "clapped": wt("clapped", 72.2)}),
 ("S35", wt("all-woman", 74.9) - 0.32, "and the all-woman jury sat back and relaxed,", "The jury, out of character: shoes off, wig off, a flask of tea, a phone.", "Stage, flat light", {"sat": wt("sat", 74.9), "back": wt("back", 74.9), "relaxed": wt("relaxed", 74.9)}),
 ("S36", wt("some", 77.5) - LEAD, "and some pregnant woman sat right at the back.", "Past the clapping hands, a dark auditorium. One woman in saffron, in the last row, not clapping.", "Halftone returns", {"pregnant": wt("pregnant", 77.5), "back": wt("back", 77.5)}),
 ("S37", wt("turned", 80.1) - 0.12, "She turned to the camera with blood in her hands,", "She turns to us. Her hands come up out of the dark, printed solid red.", "One ink: red", {"camera": wt("camera", 80.1), "blood": wt("blood", 80.1), "hands": wt("hands", 80.1)}),
 ("S38", 83.0, "said, your body is yours?", "Close. She asks us.", "One ink: red", {"yours": wt("yours", 83)}),
 ("S39", 85.12, "Oh, you do understand.", "She puts her hand flat against the page. The red stays.", "One ink: red", {"understand": wt("understand", 85.2)}),
]
scenes, cues, board = [], {}, []
for i, (id, s, line, see, style, cu) in enumerate(SC):
    e = SC[i + 1][1] if i + 1 < len(SC) else FRAMES / FPS
    assert e - s > 0.5, (id, s, e)
    s, e = round(s * FPS) / FPS, round(e * FPS) / FPS
    scenes.append(dict(id=id, start=round(s, 5), end=round(e, 5), line=line))
    for k, v in cu.items():
        cues[f"{id}.{k}"] = v
    board.append(dict(id=id, start=round(s, 3), end=round(e, 3), poem=line, picture=see, style=style))
speech = [[w["s"], min(w["e"], w["s"] + 0.62)] for w in words]
json.dump(dict(title="The Worst Crime in All of Mankind", width=1080, height=1920, fps=FPS, frames=FRAMES, duration_s=round(FRAMES / FPS, 4), audio="audio.mp3",
               render=dict(workers=4, crf_final=15, crf_preview=20, grain=1), scenes=scenes, cues=cues, speech=speech), open("config/film.json", "w"), indent=1)
json.dump(board, open("analysis/storyboard.json", "w"), indent=1, ensure_ascii=False)
for b in board: print(f"{b['id']} {b['start']:6.2f}-{b['end']:6.2f} {b['end']-b['start']:5.2f}s  {b['poem']}")
