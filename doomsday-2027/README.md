# DOOMSDAY: THE END OF 2026

A 39.8-second vertical fan edit (1080 × 1920, 60 frames per second), cut to **ALL CAPS** by Madvillain (MF DOOM and Madlib). Doctor Doom from the supplied *Avengers: Doomsday* clips is the backbone; *Secret Wars* pages, cartoon shots and original 3D effects are built around him.

This is version 2. In version 1 most film shots were enlarged until they filled the tall screen, so only about a third of each picture was left. Now nothing is cropped to fill the screen: film shots show the full height of the picture and roughly half its width while the view travels across it, comic panels and cartoon shots are seen whole, and soft, dark light from the same picture fills the space above and below. Heroes appear in stacks of three or four pictures at once. The words are plain white letters.

101 shots, up to 6 cuts a second. The cuts follow the beats of the song and their fractions; the big ones land on kick and snare.

## Files in `output/`

| File | What it is |
|---|---|
| `DOOMSDAY_2027_V2.mp4` | The film with the song and the effects |
| `DOOMSDAY_2027_V2_SFX_ONLY.mp4` | Same picture, sound effects only. Use it to add the song inside Instagram |
| `DOOMSDAY_2027_V2_CLEAN.mp4` | With the song, no words on screen |
| `DOOMSDAY_2027_V2_COVER.png` | Cover picture |
| `beat_map.json`, `timeline.json` | The song's beats and every cut |
| `markers.csv`, `markers_resolve.edl` | The same as markers for an editing program (the second one loads in DaVinci Resolve) |
| `stems/` | Song edit, effects, clock and drones as separate WAV files |

**Not on GitHub:** the clips, comic pages, song, and every video, picture or sound made from them. They belong to Disney, Marvel and the owners of the song (`docs/CREDITS.md`). This folder holds the code, the timing and the notes.

## What was done to the material

- **Song:** one unbroken stretch, from 13.0 s to 52.8 s, at its own speed and pitch. Echo in its two pauses, a tape stop on the last count, complete silence at midnight.
- **Actors:** only moved, timed and colour-graded, with the picture edges trimmed. No face, body or action was changed. Film pictures got light noise reduction, enlargement and ordinary sharpening. The sharpening program (Real-ESRGAN) ran on comics, cartoons and one still of Doom in his mask, never on an actor's face.
- **Comics:** the bubble over one mask drawing was taken out; two drawings are turned into glowing line art. Panels with speech bubbles are shown as they are.
- **Clips are never stretched**, and they keep their own frame rhythm.

## Render it again

Unzip your clips into `assets/doomsday`, `assets/comics` and `assets/animation`, and put the song at `assets/audio/ALL_CAPS.mp3`. They are only ever read.

```
python3.12 -m venv .venv      && .venv/bin/pip install -r requirements.txt torch
python3.11 -m venv .venv-bpy  && .venv-bpy/bin/pip install bpy==5.0.1 numpy

src/run_world.sh; src/queue.sh; src/queue_doom.sh       # 3D shots in Blender (about 2 hours on 4 CPU cores)
python src/clips.py                                     # which moments are used
python src/wide.py                                      # the same film shots at full width
python src/up.py realesr-general-x4v3.pth               # larger working pictures (weights: Real-ESRGAN project)
python src/pages.py; python src/track.py                # comic pages, eye positions
python src/matte.py walk begin c_god                    # cut-outs, so words can stand behind Doom
python src/song_doom.py assets/audio/ALL_CAPS.mp3; python src/sound_doom.py; python src/mix_doom.py song sfx
src/final.sh                                            # film, cover and all three MP4s (about 25 minutes)
python src/qc.py output/DOOMSDAY_2027_V2.mp4
```

Quick look first: `S=.4 python src/comp.py film renders/preview.mkv` renders a small film in about two minutes, and `python src/flash.py renders/preview.mkv` shows where it flashes too much. `TYPE=0` leaves the words out.

## Where things are

| Path | Contents |
|---|---|
| `src/timeline.py` | Every cut, transition and word, in beats of the song |
| `src/doom.py` | Everything made from the supplied clips, pages and cartoons |
| `src/scenes.py`, `src/worlds.py`, `src/looks.py`, `src/trans.py`, `src/typo.py` | Planets, drawing styles, transitions, metal type |
| `src/blender/` | 3D: birth of the last world, 2026 numerals, city, countdown machine |
| `src/song_doom.py`, `src/sound_doom.py`, `src/mix_doom.py` | Song edit, effects, mix |
| `data/` | Beat map, words, clip list, eye positions, timeline |
| `docs/` | Credits, research notes, quality report |

Version 1 is in the history of this folder (commit `5dba9f25`). A cut made before the clips arrived, with no Marvel material in it, is still here: `CUT=original python src/comp.py film renders/original.mkv`.

Fonts: Anton, Bebas Neue, Cinzel, Oswald, Space Grotesk and JetBrains Mono, all under the SIL Open Font License.
