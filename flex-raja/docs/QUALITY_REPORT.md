# Episode 01 quality report

Every figure below was measured on the finished file, `output/FLEX_RAJA_Ep01_1080x1920_24fps.mp4`.

| Check | Result |
|---|---|
| Picture | 1080×1920, 24 fps, 1344 frames, 56.0 s, H.264 yuv420p (bt709) |
| Sound | AAC 48 kHz stereo, 56.0 s, −14.3 LUFS, true peak −1.2 dBFS |
| File | 89.8 MB, faststart |
| Timeline | 30 shots, no gaps or overlaps |
| Black, empty or frozen frames | none |
| Flashing | at most 4 whole-picture brightness jumps in any second (the usual safety limit is 6) |
| Script | all 11 spoken cues and 23 captions match the script text, uncensored |
| Caption area | all inside x 90–900, y 230–1500, two lines at most |
| Sound against picture | all 11 lines start on their planned frame |
| Lips | no loud frame with the mouth at rest |

A speech recogniser listened to the finished file, cue by cue (`scripts/qa/listen.py`). All eleven lines came back recognisable, with spelling differences and small slips: ज़िंदा heard as "जिन्ना", one लाख as "लाग", "आए?" as "आई", the last "आया" of the credit-card line as "आए", and the swear words misspelt.

**Looked at by eye:** four frames from each of the 30 shots, first and last included, from the rendered picture; then sixteen frames of the corrected moments from the finished file.

## Clues and running details

| Detail | Where |
|---|---|
| Reversed "सुलू प्रेस • लॉट ४७" in the empty photo | 5.8–8.2 s and 10.2–12.0 s |
| Glycerine bottle "असली आँसू • रीफ़िल" | 26.3–28.3 s |
| Paan spat on the other end of the call | 55.5 s, with nothing else playing |
| Bride in black sunglasses; two men with an iron box | 13.8–15.9 s |
| Burnt half of the moustache is on the opposite side in every print | throughout |
| Raghu's right hand always hidden by bandage or garland | throughout |
| Nose stays crooked after the phone thunk | from 37.1 s |
| Used badge shows an empty silhouette; the booklet he only entered keeps its face | 42–50 s |

## Corrected in the second pass

| Time | What was wrong | Now |
|---|---|---|
| Throughout | Bodies stopped at the waist in the closer shots; no floor behind them | Legs, skirts, feet and a floor wherever the frame shows them |
| 1.0 s | The priest had his back to the photo, yet the drop hit the front of his glasses | He faces the photo, takes the drop, then turns round |
| 4.0 s | Incense, smoke and blood vanished just before the tear | They stay until the paper tears |
| 5.4 s | Raghu landed with no arms; the floor ended short of the frame; a marigold hung still | Both hands planted, floor runs off the frame, marigold removed |
| 5.8 s | He dangled behind the altar table; the priest was gone; the seated mourner had no legs | In front of the table; priest present; mourner sits cross-legged |
| 8.2 s | Aai raised the slipper in one hand and hit with the other; paan changed cheek; the burst was on her face | Same hand, same cheek, burst on his |
| 13.8 s | Sash over the wrong shoulder from behind | Same shoulder |
| 19.3 s | Printed face hung off the sheet; his hand was sliced | Fits the sheet; whole hand |
| 26.3 s | Bhau had lost his arms, tie, badge and tears; caption over the label; the drop looked like drool | All restored; label clear from its first frame |
| 33.0 s | Hair hid part of "मृतक" | Readable |
| 28.9 s | Pintya's samosa never reached his pocket, though the grease spot appeared | He lowers it, tucks it in, then the spot shows |
| 35.0 s | The samosa pocket had disappeared | Stays on the shirt, grease spot included |
| 48.4 s | The mic jumped from the far stand into his hand | He reaches out and takes it |
| 51.0 s | Raghu had no arms before the phone came up | Arms drawn |
| 14.8 s | Sound compression added a spike of +0.4 dBFS as the wedding photo freezes | Encoded at 320 kbit/s, true peak −1.2 dBFS; packaging now stops if a peak passes −0.9 |

## Not perfect

- **The voices are synthetic**, not actors. They are clear, but a real performer would give the jokes more timing and bite, above all "मादरचोद! प्रिंट चाहिए!". See the README for replacing them.
- "आए?" (29.5 s) was stretched from 0.45 to 0.67 s so it can be caught. The recogniser now hears "आई", which sounds almost the same; before, it heard something else.
- No person has listened to the mix yet. Balance was set from measurements, so check it on a phone speaker.
- The opening line starts at 0.75 s, over the priest, because the reading needs 3.2 s. The photo's face is on screen from 2.3 s.
- 1080p was the only size made. The near-lossless picture (257 MB) is not stored in the repository; `npm run render` makes it again.
