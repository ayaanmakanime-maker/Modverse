"""The narration of episode 001 with acting notes -> scripts/nexus_2026.json and exports/NEXUS_SCRIPT.txt. Every claim is listed in research/events.py with its sources."""
import json, os, re; R = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
L = [
 # id, chapter, text shown, text spoken (None = the same), acting notes
 ("N01", 1, "Sorry. Can we go back a second?", None, ["politely interrupting, amused, close to the microphone, dry, a small pause after sorry", "calm, faintly amused, as if he just stopped the whole world, unhurried"]),
 ("N02", 1, "Okay. Slightly more than a second.", None, ["understated, dry, a little smile", "deadpan, casually admitting it"]),
 ("N03", 1, "Because somewhere between January and December, this year completely lost its mind.", None, ["building energy, incredulous, stressing completely lost its mind", "telling a friend an unbelievable story, bright, rising"]),
 ("N04", 1, "And chances are, you've already forgotten half of it.", None, ["knowing, teasing, leaning in", "confident, playful, a raised eyebrow in the voice"]),
 ("N05", 2, "Day three. American forces raid Caracas, and fly out with Venezuela's president.", None, ["serious, clear, controlled, factual storyteller", "focused, grave, steady pace"]),
 ("N06", 2, "Eight weeks later, the US and Israel strike Iran, and the Strait of Hormuz nearly empties. One narrow gap that carried a fifth of the world's oil.", "Eight weeks later, the U.S. and Israel strike Iran, and the Strait of Hormuz nearly empties. One narrow gap that carried a fifth of the world's oil.", ["serious, tense, clear, explaining something important", "grave, measured, pointing at a map"]),
 ("N07", 2, "The largest oil supply disruption in history.", None, ["slow, heavy, letting it sink in", "quiet, serious, weight on every word"]),
 ("N08", 2, "In September, the UN even voted on the map itself. One sixty-four to one, for showing Africa at its true size. It only took four hundred and fifty-seven years.", "In September, the U.N. even voted on the map itself. One sixty-four to one, for showing Africa at its true size. It only took four hundred and fifty-seven years.", ["curious, lighter, dry humour on the last sentence", "interested, witty, sarcastic punchline at the end"]),
 ("N09", 3, "In April, four people flew around the Moon, farther from home than any human before them. Considering how the year had started, I understand the impulse.", "In April, four people flew around the Moon, farther from home than any human before them. Considering how the year had started... I understand the impulse.", ["full of wonder, then dry and funny on the last sentence", "awed, warm, then deadpan humour"]),
 ("N10", 3, "Then a mathematician and an AI published a proof of a problem that had beaten humanity for a hundred and sixty-seven years. Seventeen million lines of code. And so far, no human understands it.", "Then a mathematician and an A.I. published a proof of a problem that had beaten humanity for a hundred and sixty-seven years. Seventeen million lines of code. And so far, no human understands it.", ["fascinated, intelligent, slowing down, mysterious at the end", "excited by the idea, then quiet and uneasy"]),
 ("N11", 3, "Now, even as someone who technically lives inside a computer, I find that concerning.", None, ["deadpan, self-aware, dry", "quiet, honest, slightly worried, funny"]),
 ("N12", 4, "I would love to tell you that humanity learned its lesson. Unfortunately, I have access to the internet.", None, ["sincere at first, then a tired, sarcastic punchline", "warm, a pause, then deadpan"]),
 ("N13", 4, "For thirty-nine days, the planet was a football. Spain won, in extra time.", None, ["fast, excited, smiling", "energetic, joyful, quick"]),
 ("N14", 4, "Bulgaria won Eurovision with a song called Bangaranga. And somehow, that wasn't even the strangest thing this year.", None, ["fast, amused, enjoying the word Bangaranga", "quick, cheeky, laughing voice"]),
 ("N15", 4, "Someone built a social network where only AIs can post, and humans just watch. No comment.", "Someone built a social network where only A.I.s can post, and humans just watch. No comment.", ["quick, incredulous, then flat on no comment", "fast, amused, then completely deadpan"]),
 ("N16", 4, "And after thirteen years, GTA Six made almost four billion dollars. In one day.", "And after thirteen years, G.T.A. Six made almost four billion dollars. In one day.", ["fast, impressed, short pause before in one day", "energetic, disbelieving"]),
 ("N17", 5, "Now, India. One in six humans alive.", None, ["warm, proud, smiling", "calm, warm, affectionate"]),
 ("N18", 5, "In March, India won the T20 World Cup at home. No host had ever done that. No team had ever won three.", "In March, India won the T-Twenty World Cup at home. No host had ever done that. No team had ever won three.", ["proud, energetic, rhythmic", "excited, building, punchy short sentences"]),
 ("N19", 5, "In July, a startup from Hyderabad reached orbit on its very first try.", None, ["admiring, bright, proud", "impressed, upbeat"]),
 ("N20", 5, "And in December, India and Europe signed a trade deal for two billion people, nineteen years after talks began. Still faster than any group chat planning a trip to Goa.", None, ["informative, then a cheeky joke at the end", "clear, smiling, playful punchline"]),
 ("N21", 6, "But some of the biggest stories were quiet.", None, ["soft, slow, reflective, intimate", "gentle, quiet, sincere"]),
 ("N22", 6, "A man ran a marathon in under two hours.", None, ["quiet wonder, slow", "gentle awe, soft"]),
 ("N23", 6, "A pill nearly doubled survival in one of the deadliest cancers.", None, ["gentle, hopeful, sincere, slow", "soft, moved, hopeful"]),
 ("N24", 6, "And a spacecraft from 1977 went so far that even light needs a full day to reach it.", "And a spacecraft from nineteen seventy-seven went so far, that even light needs a full day to reach it.", ["quiet wonder, slow, poetic", "soft, awed, intimate"]),
 ("N25", 7, "And in October, the world's timekeepers voted to abolish the leap second. No more extra seconds. So technically, I shouldn't even have this one.", None, ["calm, intrigued, then a small confession", "quiet, clever, a smile on the last sentence"]),
 ("N26", 7, "Twelve months. Billions of stories. And somehow, we're still here.", None, ["reflective, moved, slow, warm", "soft, sincere, hopeful, with pauses"]),
 ("N27", 7, "All right. You can have your second back.", None, ["warm, generous, a small smile", "gentle, amused, letting go"]),
 ("N28", 7, "Welcome to 2027.", "Welcome to twenty twenty-seven.", ["warm, grand but intimate, smiling", "bright, confident, inviting"]),
 ("N29", 7, "Let's see what humanity does this time.", None, ["amused, mysterious, a knowing smile", "dry, curious, playful"])]
CH = {1: "THE INTERRUPTION", 2: "THE WORLD IN MOTION", 3: "THE FUTURE ARRIVED EARLY", 4: "THE INTERNET LOST ITS MIND", 5: "INDIA'S YEAR", 6: "THE STORIES WE ALMOST FORGOT", 7: "THE FINAL COUNTDOWN"}
if __name__ == "__main__":
    o = dict(title="2026 WAS ACTUALLY INSANE", channel="NEXUS", episode="001", language="en", perspective="2 January 2027", chapters=CH, lines=[dict(id=a, chapter=b, text=c, say=d or c, mood=e) for a, b, c, d, e in L]); json.dump(o, open(R + "/scripts/nexus_2026.json", "w"), ensure_ascii=False, indent=1); W = sum(len(re.sub(r"[^\w'’ -]", "", c).replace("-", " ").split()) for _, _, c, _, _ in L)
    t = ["NEXUS · Episode 001", "2026 WAS ACTUALLY INSANE", "", f"{W} spoken words. The crowd counts \"Three! Two! One!\" before the first line.", ""]; k = 0
    for a, b, c, d, e in L:
        if b != k: t += ["", f"{b}. {CH[b]}", ""]; k = b
        t += [f"{a}  {c}", f"      ({e[0]})"]
    os.makedirs(R + "/exports", exist_ok=True); open(R + "/exports/NEXUS_SCRIPT.txt", "w").write("\n".join(t) + "\n"); print("words", W)
