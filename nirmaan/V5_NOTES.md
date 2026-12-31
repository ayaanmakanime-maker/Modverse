# "1 day to go" reel (v5)

9:16, 28 s, 30 fps, no voiceover. One short phrase per beat, each with its own object or photo. The structure follows a motion
reference the client supplied; none of its picture, words or sound is used.

| Time (s) | On screen |
|---|---|
| 0-2.5 | "innovation" (bulb flickers on) / "isn't about perfection" |
| 2.5-4.0 | "it's about building": letters drop in like bricks |
| 4.0-5.5 | "it starts with a": a lighter strikes twice |
| 5.5-8.0 | Dark, embers, "sparc" lands on the music's drop and becomes the club logo |
| 8.0-11.0 | "a simple idea" (pawn) / "and grows" (king) |
| 11-14 | "every scribble" / "every line of code" / "every late night" |
| 14-18 | A workflow builds itself: "connect it." (plug and socket) / "automate it." (AI chip) / "ship it." (robot arm) / "it runs itself." (the whole automation) |
| 18-22 | "your SEAT is waiting" (plastic chair under a spotlight), "JUST BUILD.", "1 day to go." |
| 22-28 | Countdown poster, counting 9 to 1 |

**Rebuild:** `./render_v5.sh` writes `out/Nirmaan27_1_day_to_go_reel.mp4`. Needs `assets/site/`, `assets/v3/nmims.png`,
`assets/v5/` and the music track, none of which are in git.

**Code:** `teaser5.html` (scenes), `kit.js` (drawing helpers and the poster `S9(t, daysLeft)`), `gl3.js` (small WebGL2 renderer for the
3D objects), `music_v5.py` and `synth.py` (soundtrack).

**Sources**
- 3D models: Poly Haven, CC0 (https://polyhaven.com/license): chess_set, cardboard_box_01, lightbulb_01, moon_rock_01/03/05,
  vintage_lighter, plastic_monobloc_chair_01. Downloaded as 1k glTF into `assets/v5/models/<name>/`. The plug, chip, robot arm and
  conveyor belt are modelled in code.
- Photos: Unsplash via picsum.photos, into `assets/v5/photos/`: `notes.jpg` (id 4) and `code.jpg` (id 5) by Alejandro Escamilla,
  `night.jpg` (id 1078). No identifiable faces. The code on the laptop screen is added.
- Music: "Progress" by josepharaoh99, CC0 1.0, https://opengameart.org/content/progress. Sound effects are synthesised.
