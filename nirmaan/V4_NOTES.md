# "2 days to go" reel (v4)

9:16, 25.9 s, 30 fps. Drawn entirely in code; no footage and no AI imagery.

| Time (s) | Scene |
|---|---|
| 0-4.4 | "Every idea" / "begins with a sparc." The dot of the i becomes the spark |
| 4.4-8.3 | Tower rises on the drop, "SPARC presents" |
| 8.3-12.2 | The spark blooms, NIRMAAN is stamped in one letter per half beat |
| 12.2-16.6 | Tunnel, then 3 is knocked to "2 days to go." |
| 16.6-20.0 | "Register now" button, clicked in the gap before the second drop |
| 20.0-25.9 | Countdown poster from v3, now counting 9 to 2 |

**Rebuild:** `./render_v4.sh` (about 3 minutes) writes `out/Nirmaan27_2_days_to_go_reel.mp4`. It needs `assets/site/`, `assets/v3/nmims.png`
and the music track, which are not in git (see `V3_NOTES.md` and `tjr-clipper/assets/music/fetch_music.py`).

**For another day count:** change the number in `S9` (`Math.max(2, ...` and `* 7.001`), and the two digits in `days()` and `layoutD()` in `teaser4.html`.

**Music:** "Cauliflower - Day 27" by Zane Little Music, CC0 1.0, https://opengameart.org/content/cauliflower-day-27.
Interface sounds are synthesised in `music_v4.py`. The structure follows a motion reference the client supplied; none of its picture or sound is used.
