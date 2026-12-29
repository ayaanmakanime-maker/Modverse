# Episode 01 quality report

Every figure below was measured on the finished file, `output/FLEX_RAJA_Ep01_1080x1920_24fps.mp4`.

| Check | Result |
|---|---|
| Picture | 1080×1920, 24 fps, 1344 frames, 56.0 s, H.264 yuv420p (bt709) |
| Sound | AAC 48 kHz stereo, 56.0 s, −14.3 LUFS, peak −1.0 dBFS |
| File | 89.4 MB, faststart |
| Timeline | 30 shots, no gaps or overlaps |
| Black, empty or frozen frames | none |
| Flashing | at most 3 whole-picture brightness jumps in any second (the usual safety limit is 6) |
| Script | all 11 spoken cues and 23 captions match the script text, uncensored |
| Caption area | all inside x 90–900, y 230–1500, two lines at most |
| Sound against picture | all 11 lines start on their planned frame |
| Lips | no loud frame with the mouth at rest |

A speech recogniser listened to the finished mix, cue by cue. Ten of the eleven lines came back recognisable, with spelling differences and small slips: नाक heard as "नाथ", लाख as "लाग", the last "आया" of the credit-card line as "है", and the swear words misspelt. The eleventh is "आए?", see below.

**Looked at by eye:** every eighth frame of the finished file, consecutive frames through the fast moves in the preview, and full-size crops for ink, text and compression.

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

## Not perfect

- **The voices are synthetic**, not actors. They are clear, but a real performer would give the jokes more timing and bite, above all "मादरचोद! प्रिंट चाहिए!". See the README for replacing them.
- "आए?" (29.6 s) is half a second long. The recogniser misheard it in the mix, though it understood the same take alone. The caption carries it.
- No person has listened to the mix yet. Balance was set from measurements, so check it on a phone speaker.
- The opening line starts at 0.75 s, over the priest, because the reading needs 3.2 s. The photo's face is on screen from 2.3 s.
- 1080p was the only size made. The near-lossless picture (257 MB) is not stored in the repository; `npm run render` makes it again.
