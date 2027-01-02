"""The narration of version 2 (same story, same jokes, tighter opening) with acting notes per sentence -> v2/scripts/script.json and v2/exports/NEXUS_SCRIPT_V2.txt
Every claim was checked a second time on 2 January 2027, see v2/research/second_check.md. Ids: N05 is the whole line, N05b its second sentence, so that every sentence can have its own mood."""
import json, os; R = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
L = [
 # id, chapter, text shown, text spoken (None = the same), moods (one per take)
 ("N01", 1, "Sorry. Can we go back a second?", None, ["politely interrupting a whole party, amused, close to the microphone, a clear pause after sorry, rising at the end", "cheeky, innocent, as if he had just stopped the whole world by accident"]),
 ("N02", 1, "Okay. Slightly more than a second.", None, ["caught in a lie, sheepish okay, then dry understatement with a smirk, drawn out slightly", "deadpan, casually admitting it, a tiny sigh before slightly"]),
 ("N03", 1, "Because this year completely lost its mind.", None, ["incredulous, energetic, hitting the word completely hard, telling a friend an unbelievable story", "bursting out, amazed, rising energy, big stress on lost its mind"]),
 ("N04", 1, "And you've already forgotten half of it.", None, ["leaning in, teasing, lower and slower, knowing smile", "playful accusation, a raised eyebrow in the voice"]),
 ("N05", 2, "Day three. American forces raid Caracas, and fly out with Venezuela's president.", None, ["suddenly serious, a heavy pause after day three, controlled, tense", "grave, low, steady, every word clear"]),
 ("N06a", 2, "Eight weeks later, the US and Israel strike Iran, and the Strait of Hormuz nearly empties.", "Eight weeks later, the U.S. and Israel strike Iran, and the Strait of Hormuz nearly empties.", ["tense, urgent, serious, growing pressure", "grave, quick, like breaking news told by a worried friend"]),
 ("N06b", 2, "One narrow gap that carried a fifth of the world's oil.", None, ["pointing at a map, intense, slower, stressing one narrow gap", "quiet intensity, explaining something important, stress on a fifth"]),
 ("N07", 2, "The largest oil supply disruption in history.", None, ["slow, heavy, low, letting every word sink in", "very quiet, serious, weight on largest"]),
 ("N08a", 2, "In September, the UN even voted on the map itself.", "In September, the U.N. even voted on the map itself.", ["lighter, curious, can you believe it", "amused disbelief, stress on the map itself"]),
 ("N08b", 2, "One sixty-four to one, for showing Africa at its true size.", None, ["clear, a little triumphant, stress on to one", "bright, pleased, stressing true size"]),
 ("N08c", 2, "It only took four hundred and fifty-seven years.", None, ["very sarcastic, bone dry, slow, rolling his eyes", "deadpan sarcasm, flat, drawn out, stress on only"]),
 ("N09a", 3, "In April, four people flew around the Moon, farther from home than any human before them.", None, ["full of wonder, soft, slowly opening up", "awed, warm, breathy, looking up at the sky"]),
 ("N09b", 3, "Considering how the year had started, I understand the impulse.", "Considering how the year had started... I understand the impulse.", ["dry, sarcastic, a long pause in the middle, then deadpan", "wry, tired smile, low voice, very deadpan at the end"]),
 ("N10a", 3, "Then a mathematician and an AI published a proof of a problem that had beaten humanity for a hundred and sixty-seven years.", "Then a mathematician and an A.I. published a proof of a problem that had beaten humanity for a hundred and sixty-seven years.", ["intrigued, mysterious, building up, clear", "fascinated, quicker, leaning in with a secret"]),
 ("N10b", 3, "Seventeen million lines of code. And so far, no human fully understands it.", None, ["amazed at the number, then a worried hush, slower", "impressed, pause, then quiet and uneasy"]),
 ("N11", 3, "Now, even as someone who technically lives inside a computer, I find that concerning.", "Now, even as someone who technically lives inside a computer... I find that concerning.", ["self-aware, confessing, a pause, then flat and deadpan", "honest, slightly offended, dry, funny, slow on concerning"]),
 ("N12a", 4, "I would love to tell you that humanity learned its lesson.", None, ["warm, sincere, hopeful, almost emotional", "kind, gentle, wanting it to be true"]),
 ("N12b", 4, "Unfortunately, I have access to the internet.", "Unfortunately... I have access to the internet.", ["a tired sigh, then a sarcastic punchline, flat", "deadpan, exhausted, stress on internet"]),
 ("N13", 4, "For thirty-nine days, the planet was a football. Spain won, in extra time.", None, ["fast, excited, smiling, like a commentator", "joyful, quick, punchy, big energy"]),
 ("N14a", 4, "Bulgaria won Eurovision with a song called Bangaranga.", None, ["cheeky, loving the word Bangaranga, almost singing it", "laughing voice, quick, savouring Bangaranga"]),
 ("N14b", 4, "And somehow, that wasn't even the strangest thing this year.", None, ["sarcastic, lower, conspiratorial", "incredulous, shaking his head, stress on wasn't even"]),
 ("N15", 4, "Someone built a social network where only AIs can post, and humans just watch. No comment.", "Someone built a social network where only A.I.s can post, and humans just watch... No comment.", ["quick, incredulous, then a long pause and a completely flat no comment", "gossiping, amused, then suddenly stiff and deadpan"]),
 ("N16", 4, "And after thirteen years, GTA Six made almost four billion dollars. In one day.", "And after thirteen years, G.T.A. Six made almost four billion dollars... In one day.", ["fast, impressed, a pause, then stunned disbelief on in one day", "energetic, shocked, stressing four billion, then quiet"]),
 ("N17", 5, "Now, India. One in six humans alive.", None, ["warm, proud, smiling, slower", "affectionate, proud, a little pause after India"]),
 ("N18", 5, "In March, India won the T20 World Cup at home. No host had ever done that. No team had ever won three.", "In March, India won the T-Twenty World Cup at home. No host had ever done that. No team had ever won three.", ["proud, loud, rhythmic, building like a stadium announcer", "thrilled, punchy short sentences, rising each time"]),
 ("N19", 5, "In July, a startup from Hyderabad reached orbit on its very first try.", None, ["admiring, bright, stress on very first try", "impressed, upbeat, a laugh in the voice"]),
 ("N20a", 5, "And in December, India and Europe signed a trade deal for two billion people, nineteen years after talks began.", None, ["informative, clear, then pointedly slower on nineteen years", "smiling, a teasing stress on nineteen years"]),
 ("N20b", 5, "Still faster than any group chat planning a trip to Goa.", None, ["cheeky, very sarcastic, a grin, joking with friends", "playful, dry punchline, stress on Goa"]),
 ("N21", 6, "But some of the biggest stories were quiet.", None, ["soft, slow, intimate, almost a whisper", "gentle, sincere, everything calms down"]),
 ("N22", 6, "A man ran a marathon in under two hours.", None, ["quiet wonder, slow, soft", "gentle awe, a little breathless"]),
 ("N23", 6, "A pill nearly doubled survival in one of the deadliest cancers.", None, ["hopeful, tender, sincere, slow", "soft, moved, careful with every word"]),
 ("N24", 6, "And a spacecraft from 1977 went so far that even light needs a full day to reach it.", "And a spacecraft from nineteen seventy-seven went so far, that even light needs a full day to reach it.", ["quiet wonder, slow, poetic, fading into the distance", "soft, awed, intimate, lonely"]),
 ("N25a", 7, "And in October, the world's timekeepers voted to abolish the leap second. No more extra seconds.", None, ["calm, intrigued, telling a secret, then final", "quiet, clever, matter of fact"]),
 ("N25b", 7, "So technically, I shouldn't even have this one.", "So, technically... I shouldn't even have this one.", ["guilty, amused confession, smiling, slower", "whispering a secret, cheeky, a little guilty"]),
 ("N26", 7, "Twelve months. Billions of stories. And somehow, we're still here.", "Twelve months... Billions of stories... And somehow, we're still here.", ["reflective, moved, slow, warm, long pauses", "soft, sincere, hopeful, a small laugh of relief"]),
 ("N27", 7, "All right. You can have your second back.", "All right... You can have your second back.", ["warm, generous, a small smile, letting go", "gentle, amused, a soft sigh before you can"]),
 ("N28", 7, "Welcome to 2027.", "Welcome to twenty twenty-seven.", ["grand but intimate, smiling, bright", "confident, inviting, warm"]),
 ("N29", 7, "Let's see what humanity does this time.", None, ["mysterious, a knowing smirk, slow, low", "dry, curious, playful, a little dangerous"])]
CH = {1: "THE INTERRUPTION", 2: "THE WORLD IN MOTION", 3: "THE FUTURE ARRIVED EARLY", 4: "THE INTERNET LOST ITS MIND", 5: "INDIA'S YEAR", 6: "THE STORIES WE ALMOST FORGOT", 7: "THE FINAL COUNTDOWN"}
if __name__ == "__main__":
    o = dict(title="2026 WAS ACTUALLY INSANE", channel="NEXUS", episode="001", version=2, language="en", perspective="2 January 2027", chapters=CH, lines=[dict(id=a, chapter=b, text=c, say=d or c, mood=e) for a, b, c, d, e in L]); json.dump(o, open(R + "/scripts/script.json", "w"), ensure_ascii=False, indent=1); W = sum(len(c.split()) for _, _, c, _, _ in L)
    t = ["NEXUS · Episode 001 · Version 2", "2026 WAS ACTUALLY INSANE", "", f"{W} spoken words. The crowd counts \"Three! Two!\" before the first line.", ""]; k = 0
    for a, b, c, d, e in L:
        if b != k: t += ["", f"{b}. {CH[b]}", ""]; k = b
        t += [f"{a:5s} {c}", f"      ({e[0]})"]
    os.makedirs(R + "/exports", exist_ok=True); open(R + "/exports/NEXUS_SCRIPT_V2.txt", "w").write("\n".join(t) + "\n"); print("words", W, "lines", len(L))
