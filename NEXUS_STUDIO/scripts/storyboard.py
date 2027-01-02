"""Shot-by-shot storyboard of episode 001: times and spoken words come from the film's own data, pictures from the rendered shots.
usage (with .venv-nx): storyboard.py   -> docs/STORYBOARD.md
       storyboard.py pictures   -> also docs/storyboard.jpg (one picture per shot from renders/shots, or renders/animatic)     run with .venv-nx"""
import sys, os; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + "/engine")
CH = (("THE INTERRUPTION", "S01"), ("THE WORLD IN MOTION", "S06"), ("THE FUTURE ARRIVED EARLY", "S09a"), ("THE INTERNET LOST ITS MIND", "S12"), ("INDIA'S YEAR", "S17"), ("THE STORIES WE ALMOST FORGOT", "S21"), ("THE FINAL COUNTDOWN", "S26"))
B = {   # picture | movement (the lens and the numbers are read from the film itself) | how it becomes the next shot
"S01": ("New Year's Eve above a city. A huge glass clock hangs over the crowd; the crowd counts, the red second hand ticks on every number.", "towards the clock", "macro cut on ONE"),
"S01b": ("A matte black hand closes around the red second hand. Confetti, fireworks and sound stop in the same frame.", "macro, almost still", "cut wide, the same grip"),
"S02": ("NEXUS stands in the frozen celebration, one hand on the second hand, and looks at us.", "slow push", "same take goes on"),
"S03": ("He pushes the hand backwards; the year clock spins back from December to January, confetti flies upwards.", "falls into the centre of the clock", "through the hub of the clock"),
"S04": ("Inside: hundreds of small moving pictures. They gather into the number 2026 and burst when he says that the year lost its mind.", "flight towards the number", "the camera flies through the burst"),
"S05": ("NEXUS walks between two rows of hanging footage; on the word forgotten one gesture switches half of them off. Then the title stands in the room: 2026 WAS ACTUALLY INSANE.", "waits while he walks up", "cut to the calendar"),
"S06": ("Calendar pages flip to 3 January. A red route over a relief map with real city lights lands in Caracas; the second route leads to New York.", "rises with the routes", "from one relief map to the next"),
"S07": ("The Strait of Hormuz with a stream of ships. The stream thins out; only a few lights stay.", "turns and sinks to the strait", "the same map, seen from his side"),
"S07b": ("NEXUS leans over the map. One of five drops turns red: a fifth of the world's oil.", "around the table", "the map leaves, a tanker from above stays"),
"S07c": ("The line of daily crossings falls off a cliff: about 120 a day before, about 6 in March. Below it the sentence of the energy agency.", "slow turn", "the red line stays and unfolds into a map"),
"S08": ("The old Mercator map. The seats fill up: 164 for, 1 against. Then the map melts from Mercator to true areas; Africa grows, Greenland shrinks.", "slow push", "the map moves behind his shoulder"),
"S08b": ("The counter runs for 457 years; NEXUS waits for it to finish and looks at us.", "almost still", "the flat map curls into a globe"),
"S09a": ("The map is now a globe. A red line leaves Florida straight upwards.", "falls towards Florida", "cut on the ignition"),
"S09b": ("The real launch of Artemis II, NASA footage, 1 April 2026.", "original NASA camera", "cut to the Moon, the red route goes on"),
"S09c": ("The route bends around the Moon.", "flight along the line", "down to the lunar ground"),
"S09d": ("Real photo of the Artemis II crew: the Earth sets behind the edge of the Moon. Distance counter: 406,771 km.", "photo, slow push", "the Earth grows and fills the window behind him"),
"S09e": ("NEXUS sits on a ledge in front of the Earth (real photo of the crew). He understands the impulse.", "from low, slow push", "the red line behind him becomes a curve"),
"S10a": ("The red line becomes the real curve of the zeta function, a spiral through points on one axis, while the years count from 1859 to 2026.", "flight along the axis", "the curve gives way to lines of code"),
"S10b": ("A wall of real proof code (the open library Mathlib) rushes past while the counter climbs to about 17 million lines.", "ride away from the code", "he stands between the columns"),
"S10c": ("NEXUS turns around in front of the code.", "from low", "cut to his eyes"),
"S11": ("Close on his face: he lives inside a computer and finds this concerning.", "close-up, slow push", "cut to the archive"),
"S12": ("NEXUS would love to say something nice. Then he lifts a phone, and hearts and numbers climb beside him.", "falls into the phone", "the globe on the screen becomes the real globe"),
"S13": ("The globe turns into a football: 39 days, 11 June to 19 July.", "orbit", "the ball flies out over a stadium"),
"S13b": ("Spain celebrates with the trophy (photo, public domain). 1:0 after extra time, goal in minute 106.", "photo, slow push", "the raised arms become a concert crowd"),
"S14": ("Concert lights and crowd (stock footage, labelled): Bulgaria, 516 points. Then the title BANGARANGA fills the picture.", "towards the stage", "the song shrinks to one line of a list"),
"S14b": ("His private ranking of the year's strange things: the song is only number four. Numbers three to one stay hidden.", "vertical ride up the list", "number one opens"),
"S15": ("A social network for machines: posts type themselves, a sign says that humans may only watch, real people stand in front of the glass.", "slow pull back behind the crowd", "turn to NEXUS"),
"S15b": ("Arms folded. No comment.", "almost still", "cut to the city at night"),
"S16": ("A loading bar fills for thirteen years.", "frontal", "the full bar bends into a ring"),
"S16b": ("The ring is a 24-hour clock; the money runs around it: 3.79 billion dollars on the first day.", "slow turn", "the ring closes, a field of people appears"),
"S17": ("A field of small figures; one in six glows saffron. NEXUS turns to us among them, pictures of India behind him.", "around him, rises slowly", "the lights blur and a ball comes out of them"),
"S18a": ("March. A cricket ball flies towards us.", "the ball does the moving", "the ball lands in the stadium"),
"S18b": ("A stadium in 3D, the ball is hit into the night: INDIA, T20 World Cup champions, at home, in Ahmedabad.", "follows the ball upwards", "a table slides in front of the stands"),
"S18c": ("The hosts of all ten tournaments: nine are crossed out, 2026 stays.", "frontal", "the table leaves, he stands there with the ball"),
"S18d": ("Three stars for 2007, 2024 and 2026; NEXUS throws the ball up.", "looks up after the ball", "the ball becomes the tip of a rocket"),
"S19": ("Vikram-1 climbs out of the clouds (our own 3D model, labelled).", "rides beside the rocket", "the trail draws the orbit"),
"S19b": ("The orbit closes around the Earth on the first try.", "orbit", "the orbit line turns into a trade line"),
"S20": ("Trade lines join India and the European Union on the globe: two billion people.", "slow push", "the line is pulled straight into a wire"),
"S20b": ("A wall calendar on that wire: the years of talks fall off one by one, 2007 to 2026.", "slow turn", "the last page leaves, he stands behind it"),
"S20c": ("NEXUS opens a group chat: a trip to Goa that was never booked. The lights go out.", "almost still", "dark; only a heartbeat line remains"),
"S21": ("The quiet chapter. A heartbeat line lights a small corner; NEXUS sits.", "slow push", "the heartbeat line runs on under a runner"),
"S22": ("A runner on wet asphalt (stock footage, labelled) and a clock that stops below two hours: 1:59:30.", "close to the ground", "the red line falls away; one capsule in the dark"),
"S23": ("Median survival drawn in capsules, one per month: 6.7 months with chemotherapy, 13.2 months with the new pill.", "almost still", "one capsule lifts off"),
"S24a": ("The capsule flies up beside the rocket of 1977 (archive photo of NASA).", "photo, slow push", "cut to the sky as Voyager saw it"),
"S24b": ("The Pale Blue Dot, the real picture that Voyager 1 took of the Earth.", "photo, moves away from the dot", "the dot sends out a pulse of light"),
"S24c": ("The pulse needs 24 hours to reach the spacecraft; the clock counts the hours.", "rides with the light", "the clock stays, the spacecraft leaves"),
"S25a": ("A clock above the turning Earth shows 23:59:60. The leap second is voted out and the red 60 falls. A list shows 27 leap seconds in 54 years, then none.", "low Earth orbit", "cut back to the frozen clock"),
"S25b": ("NEXUS still holds the second that he should not have.", "slow push", "cut: he stands in the middle of the year"),
"S26": ("Twelve months hang around him as glass panels and light up one after the other, then they burst, and the pieces form a giant 2026.", "comes down in a circle around him", "cut back to the clock"),
"S27": ("He looks at the hand in his fist and lets it go.", "almost still, then back", "the second hand falls on twelve"),
"S28": ("Midnight. The tiles of 2026 turn, the 6 breaks and becomes a red 7. Fireworks, the crowd moves again.", "from low, slow push", "push in to the face"),
"S29": ("He looks at us and raises a hand for goodbye. The camera falls into his eye, and inside the pupil the clock is counting again.", "close-up, then into the pupil", "LOOP: the first frame of the film")}
def cameras(M):
    """lens, distance, turn and height of every shot, read from the film's own code (nothing is rendered)"""
    import numpy as np
    class Got(Exception): pass
    def grab(loc, look, lens, *a, **k): raise Got((np.array(loc, float), np.array(look, float), float(lens)))
    old = [(m, m.stage) for m in list(sys.modules.values()) if "/engine/" in (getattr(m, "__file__", None) or "") and callable(getattr(m, "stage", None))]; o = {}
    for m, _ in old: m.stage = grab
    try:
        for n, a, b, f in [s[:4] for s in M.SH]:
            k = []
            for t in np.linspace(a + .02, min(b, M.END) - .04, 5):
                try: f(float(t), .1)
                except Got as g: k.append(g.args[0])
            if len(k) < 2: continue
            L = [x[2] for x in k]; D = [float(np.linalg.norm(x[1] - x[0])) for x in k]; az = [float(np.degrees(np.arctan2(*(x[1] - x[0])[:2]))) for x in k]; H = [float(x[0][2]) for x in k]
            if max(D) == min(D) == 1.0: continue                                        # a photo or an original recording fills the picture: no camera of ours
            w = [f"{L[0]:.0f} mm" if abs(L[0] - L[-1]) < 1 else f"{L[0]:.0f} to {L[-1]:.0f} mm"]; (w.append(f"distance {D[0]:.1f} to {D[-1]:.1f} m") if abs(D[-1] / D[0] - 1) > .05 else None); (w.append(f"turns {abs(az[-1] - az[0]):.0f} degrees") if abs(az[-1] - az[0]) >= 7 else None); (w.append(f"{'rises' if H[-1] > H[0] else 'sinks'} {abs(H[-1] - H[0]):.1f} m") if abs(H[-1] - H[0]) > .3 else None); o[n] = ", ".join(w)
    finally:
        for m, f in old: m.stage = f
    return o
def main(pictures=False):
    import make as M; T = {l["id"]: l for l in M.F.T["lines"]}; o = ["# Storyboard: 2026 WAS ACTUALLY INSANE", "", f"NEXUS, episode 001. {len(M.SH)} shots, {M.END:.2f} seconds, 1080 x 1920, 30 pictures per second. Most shots turn into the next one, some are plain cuts; the table says how. Times are film seconds. Spoken words are the words that start inside the shot. Lens, distance and turn of the camera are read from the film's own code.", "", "![one picture per shot](storyboard.jpg)", ""]; heads = {s: n for n, s in CH}; k = 0; cam = cameras(M)
    assert set(B) == {s[0] for s in M.SH}, set(B) ^ {s[0] for s in M.SH}
    for s in M.SH:
        if s[0] in heads: k += 1; o += ["", f"## {k}. {heads[s[0]]}", "", "| Shot | Time | Picture | Camera | Becomes the next shot | Spoken |", "|---|---|---|---|---|---|"]
        a, b = s[1], min(s[2], M.END); w = " ".join(w[0] for l in T.values() for w in l["words"] if a <= w[1] < b); p = B[s[0]]; w = "(crowd) Three! Two! One!" if s[0] == "S01" else w; o.append(f"| {s[0]} | {a:.2f} to {b:.2f} | {p[0]} | {cam[s[0]] + chr(58) + chr(32) if s[0] in cam else str()}{p[1]} | {p[2]} | {w or '(no words)'} |")
    open(R + "/docs/STORYBOARD.md", "w").write("\n".join(o) + "\n"); print("docs/STORYBOARD.md", len(M.SH), "shots")
    if pictures:
        import cv2, subprocess, numpy as np; t = []; film = R + "/exports/NEXUS_2026_FINAL.mp4"; film = film if os.path.exists(film) else None
        for s in M.SH:
            a, b = s[1], min(s[2], M.END); p = film or next(f"{R}/renders/{d}/{s[0]}.mkv" for d in ("shots", "animatic") if os.path.exists(f"{R}/renders/{d}/{s[0]}.mkv")); at = (b - a) * .62 + (a if film else 0)
            im = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{at:.3f}", "-i", p, "-frames:v", "1", "-vf", "scale=216:384:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]), np.uint8).reshape(384, 216, 3); bar = np.full((26, 216, 3), 14, np.uint8); cv2.putText(bar, f"{s[0]}  {a:.1f} s", (6, 18), 0, .46, (225, 225, 230), 1, cv2.LINE_AA); t.append(np.vstack([im, bar]))
        t += [t[0] * 0] * (-len(t) % 13); cv2.imwrite(R + "/docs/storyboard.jpg", np.vstack([np.hstack(t[i:i + 13]) for i in range(0, len(t), 13)]), [1, 86]); print("docs/storyboard.jpg")
if __name__ == "__main__": main("pictures" in sys.argv)
