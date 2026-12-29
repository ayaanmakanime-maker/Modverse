# Episode 01 quality report

Every figure below was measured on the finished file, `output/FLEX_RAJA_Ep01_1080x1920_24fps.mp4`.

| Check | Result |
|---|---|
| Picture | 1080×1920, 24 fps, 2160 frames, 90.0 s, H.264 yuv420p (bt709) |
| Sound | AAC 48 kHz stereo, 90.0 s, −14.2 LUFS, true peak −1.2 dBFS |
| File | 90.0 MB, faststart |
| Timeline | 31 shots, no gaps or overlaps |
| Black, empty or frozen frames | none, except one black frame at 33.1 s, on purpose, as the rod lands |
| Flashing | at most 3 whole-picture brightness jumps in any second (the usual safety limit is 6) |
| Script | all 11 spoken cues and 22 captions match the script text, uncensored |
| Caption area | all inside x 90–900, y 230–1500, two lines at most |
| Sound against picture | all 11 lines start on their planned frame |
| Lips | no loud frame with the mouth at rest |

A speech recogniser listened to the lines in the full mix, effects included (`scripts/qa/listen.py`). Eight of the eleven came back right apart from spelling and small slips (लाख as "लाग", रॉड as "रोड"). The other three:

- The opening line was heard as "आवे आगरबती हटा वे, मेरी नाग में…". The word-perfect take sounded thinner and less natural by the measurements, so this one was kept.
- "आए?" was not recognised from the mix. It is half a second long. The same recording by itself is heard correctly.
- "प्रिंट चाहिए!" was heard as "रेंट चाहिए" in the mix, and correctly by itself. The "प" is soft.

**Looked at by eye:** 72 frames from the finished file, one every 1.25 seconds, plus ten larger ones; the speaking scenes every 7 to 14 frames in the half-size preview.

## What changed in this version

**Easier to follow**

- 90 seconds instead of 56. Each shot now carries one action, and holds long enough to read it. The script asks for 56-second reels, so this is a choice to confirm.
- Pink name tags when a character first matters (पंडित जी, आई, भाऊ बटर, पिंट्या), place signs (रघु की शोकसभा, कल रात, सुलू प्रेस) and "फ़ोन पर: रघु की ही आवाज़" for the last twist. These are picture labels only; the spoken script is unchanged.
- The two men with the iron box are frozen and circled, the rod is seen as a shadow before it lands, and the jump into a print is shown in steps.

**Bodies and movement**

- New jointed bodies: shoulders, elbows, wrists, spine, hips and knees with natural limits, feet that stay planted, weight that shifts.
- Movement goes from one clear pose to the next: hips lead, then chest, head and hands, each settling with a small overshoot.
- Hands redrawn holding the bottle, phone, slipper, samosa and microphone.

**Voices**

- All lines recorded again with a new speech model. Each character was cast from several invented voices, and each line had its own mood directions and three or more takes.
- Takes were chosen on correct words, measured naturalness and pitch movement. Pauses inside lines are real ones from the takes, some shortened.
- Added wordless acting: the sneeze building up, the scream while falling, a yelp at the slap, Bhau's sobs, his yelp when the trousers go, grunts on the blows.

## Clues and running details

| Detail | Where |
|---|---|
| Reversed "सुलू प्रेस • लॉट ४७" in the empty photo | from 13.2 s |
| Two men with an iron box behind the groom | 26.5–30 s |
| Burnt half of the moustache is on the opposite side in every print | throughout |
| Raghu's right hand always hidden by bandage or garland | throughout |
| Glycerine bottle "असली आँसू • रीफ़िल" | 49.5–52.5 s |
| Nose stays crooked after the phone thunk | from 64.9 s |
| Used badge shows an empty silhouette; the booklet he only entered keeps its face | 69–82 s |
| Paan spat on the other end of the call | about 89.3 s, with nothing else playing |

## Not perfect

- **The voices are still synthetic**, not actors. They now carry mood, but a real performer would bring more. See the README for replacing them.
- No person has listened to the voices or the mix yet. They were chosen and balanced from measurements, so check them on a phone speaker.
- The near-lossless picture is not stored in the repository; `npm run render` makes it again.
