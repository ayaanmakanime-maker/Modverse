"""Shot-by-shot storyboard of episode 001: times and spoken words come from the film's own data, pictures from the rendered shots.
usage: storyboard.py            -> docs/STORYBOARD.md
       storyboard.py pictures   -> also docs/storyboard.jpg (one picture per shot from renders/shots, or renders/animatic)     run with .venv-nx"""
import sys, os; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + "/engine")
CH = (("THE INTERRUPTION", "S01"), ("THE WORLD IN MOTION", "S06"), ("THE FUTURE ARRIVED EARLY", "S09a"), ("THE INTERNET LOST ITS MIND", "S12"), ("INDIA'S YEAR", "S17"), ("THE STORIES WE ALMOST FORGOT", "S21"), ("THE FINAL COUNTDOWN", "S26"))
B = {   # picture | camera and movement | how it becomes the next shot
"S01": ("New Year's Eve above a city. A huge glass clock hangs over the crowd; the crowd counts, the red second hand ticks on every number.", "24 mm, slow push towards the clock", "macro cut on the last tick"),
"S01b": ("A matte black hand closes around the red second hand. Confetti, fireworks and sound stop in the same frame.", "52 mm macro, drifts a few centimetres", "pull back along the hand"),
"S02": ("NEXUS stands in the frozen celebration, one hand on the second hand, and looks at us. One eye narrows.", "45 mm presenter shot, slow push", "same take goes on"),
"S03": ("He pushes the hand backwards; the year clock spins back from December to January, confetti flies upwards.", "camera turns with the clock and falls into its centre", "through the clock face"),
"S04": ("Inside: hundreds of floating moving pictures. They gather into the number 2026 and burst when he says that the year lost its mind.", "34 mm flight through the cloud", "the camera flies through the burst"),
"S05": ("NEXUS walks between two rows of hanging footage, switches half of them off with one hand (forgotten), then the title stands in the room: 2026 WAS ACTUALLY INSANE.", "42 mm, walks backwards in front of him", "the red line on the floor becomes an underline"),
"S06": ("Calendar pages flip over to 3 January. The red underline turns into a route over a relief map with real city lights and lands in Caracas; the route out follows.", "map flight, 30 degrees above the ground", "the camera dives through the next calendar page"),
"S07": ("A table-sized relief of the Strait of Hormuz with a stream of ships. The stream thins out; only a few lights stay.", "orbit around the table", "the same table, seen from his side"),
"S07b": ("NEXUS leans over the strait and shows the gap between thumb and finger: one fifth of the world's oil.", "42 mm over the table", "his finger line becomes the chart line"),
"S07c": ("The line of daily crossings falls off a cliff: about 120 a day before, about 6 in March. The sentence of the energy agency is underlined in red.", "flat chart in space, slow drift", "the red line of the chart folds into the edge of a map"),
"S08": ("The line draws the old Mercator map. 171 seats fill up: 164 for, 1 against. Then the map melts from Mercator to true areas and Africa grows while Greenland shrinks.", "frontal, then slow push", "the map rolls behind his shoulder"),
"S08b": ("The counter runs for 457 years; NEXUS waits for it to finish and looks at us.", "50 mm", "the flat map curls into a globe"),
"S09a": ("The map is now a globe. A red line leaves Florida straight upwards.", "pull back from the Earth", "cut on the ignition"),
"S09b": ("The real launch of Artemis II, NASA footage, 1 April 2026.", "original camera", "smoke wipes the picture"),
"S09c": ("The route bends around the Moon.", "flight along the line", "the line leads to the horizon"),
"S09d": ("Distance counter: 406,771 km. The Earth sets behind the edge of the Moon.", "low orbit", "the lunar ground stays"),
"S09e": ("NEXUS sits on a rock on the Moon, the small Earth behind him. He understands the impulse.", "42 mm, from low", "the horizon line becomes the zero line of the function"),
"S10a": ("The red line becomes the curve of the zeta function, a spiral through points on one axis, while the years count from 1859 to 2026.", "flight along the axis", "the spiral dissolves into lines of code"),
"S10b": ("A wall of real proof code falls past: 17 million lines. A green check mark of the computer, not of a person.", "vertical ride", "his shape appears between the lines"),
"S10c": ("NEXUS walks out of the code.", "34 mm, from low", "cut to his eyes on the word Now"),
"S11": ("Close on his face: he lives inside a computer and finds this concerning.", "66 mm close-up", "the light of a phone appears"),
"S12": ("NEXUS lifts a phone, the feed lights his face, hearts and numbers climb beside him. We dive into the screen.", "presenter shot, then a dive into the phone", "the screen becomes the stadium"),
"S13": ("The globe is a football: 39 days, 11 June to 19 July.", "orbit", "the ball is kicked through the picture"),
"S13b": ("Spain celebrates with the trophy (photo). 1:0 after extra time, goal in minute 106.", "slow parallax push", "the gold light becomes stage light"),
"S14": ("Concert lights and crowd; the winning title BANGARANGA in big letters, 516 points.", "through the crowd", "the camera rides up a list"),
"S14b": ("His private ranking of the year's strange things: the song is only number four. Numbers three to one stay hidden.", "vertical ride up the list", "number one turns into a post"),
"S15": ("A social network for machines: posts type themselves, a sign says that humans may only watch, real people stand in front of the glass.", "slow pull back behind the crowd", "turn to NEXUS"),
"S15b": ("Arms folded. No comment.", "50 mm", "his glance leads into the city"),
"S16": ("A loading bar fills for thirteen years.", "frontal", "the full bar bends into a ring"),
"S16b": ("The ring is a 24-hour clock; money runs around it: 3.79 billion dollars on the first day.", "push into the ring", "the city lights become people"),
"S17": ("1,000 points of light, one in six glows saffron; NEXUS walks his hand through them.", "40 mm, rises slowly", "a point becomes a ball"),
"S18a": ("The calendar says March; the ball flies.", "follows the ball", "the ball lands in the stadium"),
"S18b": ("A stadium in 3D, the ball is hit for six into the night: INDIA, T20 World Cup champions.", "follows the ball upwards", "the floodlights become a table"),
"S18c": ("The list of all ten tournament hosts: nine are crossed out, India 2026 stays.", "frontal", "the last line lights his face"),
"S18d": ("NEXUS catches the ball; three stars for 2007, 2024 and 2026; he throws the ball up.", "50 mm, tilts up after the ball", "the ball becomes the tip of a rocket"),
"S19": ("Vikram-1 climbs out of the clouds (our own 3D model, labelled).", "rides beside the rocket", "the trail draws the orbit"),
"S19b": ("The orbit closes around the Earth on the first try.", "orbit", "the orbit line flies to Brussels"),
"S20": ("Trade lines join India and the European Union on the globe: two billion people.", "turn of the globe", "the line is pulled straight into a wire"),
"S20b": ("A wall calendar on that wire: the years of talks fall off one by one, 2007 to 2026.", "frontal", "the last page leaves, he stands behind it"),
"S20c": ("NEXUS pulls a group chat out of a phone: a trip to Goa that was never booked. The lights go out.", "41 mm", "dark; only a heartbeat line remains"),
"S21": ("The quiet chapter. A heartbeat line lights a small corner; NEXUS sits down.", "44 mm, slow", "the heartbeat becomes footsteps"),
"S22": ("One runner at night on wet asphalt, a clock that stays below two hours: 1:59:30.", "runs beside the runner", "the white line of the road becomes a row of capsules"),
"S23": ("Median survival drawn in capsules, one per month: 6.7 months with chemotherapy, 13.2 months with the new pill.", "frontal, almost still", "the last capsule lifts off"),
"S24a": ("The capsule becomes the rocket of 1977 (archive picture).", "upwards", "the flame becomes a far sun"),
"S24b": ("The Pale Blue Dot, the real picture that Voyager 1 took of the Earth.", "moves away from the dot", "the dot sends out a pulse of light"),
"S24c": ("The pulse needs 24 hours to reach the spacecraft; the clock counts the hours.", "rides with the light", "the clock stays, the spacecraft leaves"),
"S25a": ("A clock above the turning Earth shows 23:59:60: the leap second squeezes in as a 61st mark, is voted out, and the ring closes.", "low Earth orbit", "the ring becomes the year clock"),
"S25b": ("Back at the frozen clock. NEXUS still holds the second that he should not have.", "50 mm", "he steps back into the year"),
"S26": ("Twelve months light up around him, one after the other, then collapse into a giant 2026 made of their pictures.", "slow circle around him", "through the number to the clock"),
"S27": ("He looks at the hand in his fist and lets it go.", "47 mm", "the second hand falls on twelve"),
"S28": ("Midnight. The tiles of 2026 turn, the 6 breaks and becomes a red 7. Fireworks, the crowd moves again.", "35 mm from low, slow rise", "push in to the face"),
"S29": ("He salutes with two fingers, both eyes narrow. The camera falls into his eye, and in the iris the clock is counting again.", "62 mm, then into the pupil", "LOOP: the first frame of the film")}
def main(pictures=False):
    import make as M; T = {l["id"]: l for l in M.F.T["lines"]}; o = ["# Storyboard: 2026 WAS ACTUALLY INSANE", "", f"NEXUS, episode 001. {len(M.SH)} shots, {M.END:.2f} seconds, 1080 x 1920, 30 pictures per second. The film never leaves one connected move: every shot says how it turns into the next one. Times are film seconds. Spoken words are the words that start inside the shot.", "", "![one picture per shot](storyboard.jpg)", ""]; heads = {s: n for n, s in CH}; k = 0
    assert set(B) == {s[0] for s in M.SH}, set(B) ^ {s[0] for s in M.SH}
    for s in M.SH:
        if s[0] in heads: k += 1; o += ["", f"## {k}. {heads[s[0]]}", "", "| Shot | Time | Picture | Camera | Becomes the next shot | Spoken |", "|---|---|---|---|---|---|"]
        a, b = s[1], min(s[2], M.END); w = " ".join(w[0] for l in T.values() for w in l["words"] if a <= w[1] < b); p = B[s[0]]; w = "(crowd) Three! Two! One!" if s[0] == "S01" else w; o.append(f"| {s[0]} | {a:.2f} to {b:.2f} | {p[0]} | {p[1]} | {p[2]} | {w or '(no words)'} |")
    open(R + "/docs/STORYBOARD.md", "w").write("\n".join(o) + "\n"); print("docs/STORYBOARD.md", len(M.SH), "shots")
    if pictures:
        import cv2, numpy as np; t = []
        for s in M.SH:
            p = next((f"{R}/renders/{d}/{s[0]}.mkv" for d in ("shots", "animatic") if os.path.exists(f"{R}/renders/{d}/{s[0]}.mkv")), None); c = cv2.VideoCapture(p); n = int(c.get(7)); c.set(1, int(n * .62)); ok, im = c.read(); assert ok, s[0]; im = cv2.resize(im, (216, 384), interpolation=cv2.INTER_AREA); bar = np.full((26, 216, 3), 14, np.uint8); cv2.putText(bar, f"{s[0]}  {s[1]:.1f} s", (6, 18), 0, .46, (225, 225, 230), 1, cv2.LINE_AA); t.append(np.vstack([im, bar]))
        t += [t[0] * 0] * (-len(t) % 13); cv2.imwrite(R + "/docs/storyboard.jpg", np.vstack([np.hstack(t[i:i + 13]) for i in range(0, len(t), 13)]), [1, 86]); print("docs/storyboard.jpg")
if __name__ == "__main__": main("pictures" in sys.argv)
