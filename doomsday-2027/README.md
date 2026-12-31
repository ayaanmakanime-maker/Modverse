# DOOMSDAY 2027: Doctor Doom fan edit

A 37.9-second vertical fan edit (1080 × 1920, 60 frames per second) to a slowed, echoing **ALL CAPS** by Madvillain (MF DOOM and Madlib). This is **version 3, the flowing cut**: every picture fills the whole phone screen, everything plays in slow motion, and each shot melts, glides or flies into the next. No countdown, no slogans, no words at all.

**The idea:** Doom alone in the dark. His eye opens and the camera flies through it into the cathedral, just as the drums come in. Then the same face in every reality: film, cartoon, comic, fire, stone. His eyes stay in one place while the world around them changes. The heroes glide past, the storm comes, the song holds its breath, he stands before the sun. His eye closes on the last note, and the film begins again.

## Files in `output/`

| File | What it is |
|---|---|
| `DOOMSDAY_2027_V3.mp4` | The flowing cut |
| `DOOMSDAY_2027_V3_COVER.png` | A still from it, for the cover |
| `DOOMSDAY_2027_V2*.mp4` | The earlier, fast cut with words (101 shots), see below |

**Not on GitHub:** the clips, comic pages, song, and every video, picture or sound made from them. They belong to Disney, Marvel and the owners of the song (`docs/CREDITS.md`). This folder holds the code, the timing and the notes.

## How the flowing cut is made

- **Whole screen, not zoomed in.** Film pictures are wide, phones are tall. Instead of enlarging a slice, the scenery is painted on above and below (LaMa) until the picture is tall enough. The film picture keeps its full height and stays about 1,150 to 1,300 pixels tall (filling the screen by zooming would take 1,920), so 35 to 40 % of its width shows at a time while the camera drifts across it. Only the opening eye is a little closer. Only sky, walls, darkness and cloth are painted, never a face or a body part that was not there. In the split-mask cartoon the lightning is drawn on to the top and bottom of the screen, because the small original cuts it off.
- **True slow motion.** For every frame of the film the picture between two source pictures is worked out at exactly that moment, then drawn from the full-size originals. RIFE does this where fire, lightning or cloth move wildly; in calm shots plain optical flow gives the same picture. Speed surges softly on each beat and floats in between.
- **Transitions.** Same face in the next reality (eyes aligned), flight through the eye, long zoom, sideways glide, melting light. All with real motion blur from up to 22 in-between positions, no shakes, no flashes.
- **Song.** The supplied file from its very first note, unbroken, at 85 % speed (pitch and tempo together), drums softened, a long hall around it. No other sound.
- **Actors:** only moved, timed and colour-graded. The sharpening program (Real-ESRGAN) ran on Doom's mask, armour and scenery, comics and cartoons, never on an actor's face or on the eye behind the mask.
- **Comics:** speech bubbles painted out, a depth map lets the camera slide around the figure.

## Render version 3 again

Unzip your clips into `assets/doomsday`, `assets/comics` and `assets/animation`, and put the song at `assets/audio/ALL_CAPS.mp3`. They are only ever read. First make the working pictures (`clips.py`, `wide.py`, `up.py`, see version 2 below), then:

```
python src/extend.py big-lama.pt renders/v3/ext ent church cowl ...      # paint on above and below (list of shots: src/flow.py)
python src/enhance.py realesr-general-x4v3.pth ent church cowl ...       # Doom's shots only
python src/still.py realesr-general-x4v3.pth big-lama.pt depth.onnx      # comic panels
python src/bolt.py                                                       # the lightning, after extend.py
python src/smooth.py need; python src/between.py path/to/rife-ncnn-vulkan 3 a_split a_front a_spell a_eyes ground thorhd mask prof   # slow motion
python src/mix_smooth.py                                                 # the song
python src/smooth.py film renders/v3/film.mkv                            # all frames, about 15 minutes on 4 CPU cores
python src/encode.py renders/v3/film.mkv renders/v3/film_h264.mp4 24
python src/flowcheck.py output/DOOMSDAY_2027_V3.mp4                      # jumps, flicker, black bars, loop
```

Quick look first: `S=.2 python src/smooth.py film renders/v3/pv.mkv`, or `S=.4 python src/smooth.py sheet look.jpg 6 40 400 870` for single frames.

The cut itself is one short file, `src/flow.py`: one line per shot with the beat, the camera and the way in. `src/smooth.py` draws it.

---

# Version 2: the fast cut

A 39.8-second vertical fan edit (1080 × 1920, 60 frames per second), cut to **ALL CAPS** by Madvillain (MF DOOM and Madlib). Doctor Doom from the supplied *Avengers: Doomsday* clips is the backbone; *Secret Wars* pages, cartoon shots and original 3D effects are built around him.

In version 1 most film shots were enlarged until they filled the tall screen, so only about a third of each picture was left. Now nothing is cropped to fill the screen: film shots show the full height of the picture and roughly half its width while the view travels across it, comic panels and cartoon shots are seen whole, and soft, dark light from the same picture fills the space above and below. Heroes appear in stacks of three or four pictures at once. The words are plain white letters.

101 shots, up to 6 cuts a second. The cuts follow the beats of the song and their fractions; the big ones land on kick and snare.

### Its files in `output/`

| File | What it is |
|---|---|
| `DOOMSDAY_2027_V2.mp4` | The film with the song and the effects |
| `DOOMSDAY_2027_V2_SFX_ONLY.mp4` | Same picture, sound effects only. Use it to add the song inside Instagram |
| `DOOMSDAY_2027_V2_CLEAN.mp4` | With the song, no words on screen |
| `DOOMSDAY_2027_V2_COVER.png` | Cover picture |
| `beat_map.json`, `timeline.json` | The song's beats and every cut |
| `markers.csv`, `markers_resolve.edl` | The same as markers for an editing program (the second one loads in DaVinci Resolve) |
| `stems/` | Song edit, effects, clock and drones as separate WAV files |

### What was done to the material

- **Song:** one unbroken stretch, from 13.0 s to 52.8 s, at its own speed and pitch. Echo in its two pauses, a tape stop on the last count, complete silence at midnight.
- **Actors:** only moved, timed and colour-graded, with the picture edges trimmed. No face, body or action was changed. Film pictures got light noise reduction, enlargement and ordinary sharpening. The sharpening program (Real-ESRGAN) ran on comics, cartoons and one still of Doom in his mask, never on an actor's face.
- **Comics:** the bubble over one mask drawing was taken out; two drawings are turned into glowing line art. Panels with speech bubbles are shown as they are.
- **Clips are never stretched**, and they keep their own frame rhythm.

### Render it again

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

### Where things are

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
