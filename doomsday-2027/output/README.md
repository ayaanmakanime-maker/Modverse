# DOOMSDAY: THE END OF 2026

A 39.8-second vertical fan edit (1080 × 1920, 60 frames per second), cut to **ALL CAPS** by Madvillain (MF DOOM and Madlib). Doctor Doom from the supplied *Avengers: Doomsday* clips is the backbone; *Secret Wars* pages, cartoon shots and original 3D effects are built around him.

104 shots, up to 6 cuts a second. The cuts follow the beats of the song and their fractions; the big ones land on kick and snare.

## Files in `output/`

| File | What it is |
|---|---|
| `DOOMSDAY_2027_FINAL.mp4` | The film with the song and the effects |
| `DOOMSDAY_2027_SFX_ONLY.mp4` | Same picture, sound effects only. Use it to add the song inside Instagram |
| `DOOMSDAY_2027_CLEAN.mp4` | With the song, no words on screen |
| `DOOMSDAY_2027_COVER.png` | Cover picture |
| `beat_map.json`, `timeline.json` | The song's beats and every cut |
| `markers.csv`, `markers_resolve.edl` | The same as markers for an editing program (the second one loads in DaVinci Resolve) |
| `stems/` | Song edit, effects, clock and drones as separate WAV files |

**Not on GitHub:** the clips, comic pages, song, and every video, picture or sound made from them. They belong to Disney, Marvel and the owners of the song (`docs/CREDITS.md`). This folder holds the code, the timing and the notes.

## What was done to the material

- **Song:** one unbroken stretch, from 13.0 s to 52.8 s, at its own speed and pitch. Echo in its two pauses, a tape stop as Doom's hand closes, complete silence at midnight.
- **Actors:** only cropped, moved, timed and colour-graded. No face, body or action was changed. The sharpening program ran on Doom's mask, armour, scenery, comics and cartoons, never on an actor's face.
- **Comics:** speech bubbles were taken out of two panels; three panels are turned into glowing line art.
- **Clips are never stretched**, and they keep their own frame rhythm.

## Render it again

Unzip your clips into `assets/doomsday`, `assets/comics` and `assets/animation`, and put the song at `assets/audio/ALL_CAPS.mp3`. They are only ever read.

```
python3.12 -m venv .venv      && .venv/bin/pip install -r requirements.txt torch
python3.11 -m venv .venv-bpy  && .venv-bpy/bin/pip install bpy==5.0.1 numpy

src/run_world.sh; src/queue.sh; src/queue_doom.sh       # 3D shots in Blender (about 2 hours on 4 CPU cores)
python src/clips.py                                     # which moments are used
python src/up.py realesr-general-x4v3.pth               # larger working pictures (weights: Real-ESRGAN project)
python src/pages.py; python src/track.py                # comic pages, eye positions
python src/matte.py walk begin c_god                    # cut-outs, so words can stand behind Doom
python src/song_doom.py assets/audio/ALL_CAPS.mp3; python src/sound_doom.py; python src/mix_doom.py song sfx
src/final.sh                                            # film, cover and all three MP4s (about 25 minutes)
python src/qc.py output/DOOMSDAY_2027_FINAL.mp4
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

An earlier version made before the clips arrived, with no Marvel material in it, is still here: `CUT=original python src/comp.py film renders/original.mkv`.

Fonts: Anton, Bebas Neue, Cinzel, Oswald, Space Grotesk and JetBrains Mono, all under the SIL Open Font License.
