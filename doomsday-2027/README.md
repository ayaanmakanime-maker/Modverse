# DOOMSDAY: THE END OF 2026

A 38.4-second vertical film (1080 × 1920, 60 frames per second) about the last seconds of 2026 and the birth of a new world.

**Read this first.** No Avengers: Doomsday footage, comic scans, animation or song arrived, so none is in the film: no Doctor Doom, no Marvel material and no copy of any song. What you see was made for this project, except twelve short cuts of real destruction from the public domain: NASA's solar eruptions and the 1955 blast-test film *Operation Cue* (`docs/CREDITS.md` has the links and the credit line). `MISSING_ASSETS.md` lists what to send. The name `DOOMSDAY_2027_FINAL.mp4` is kept free for the version that contains them.

## Files in `output/`

| File | What it is |
|---|---|
| `DOOMSDAY_2027_SFX_ONLY.mp4` | The film with sound effects only. Lay a song under this one. |
| `DOOMSDAY_2027_GUIDE_BEAT.mp4` | Same picture with an original dusty hip-hop beat, bent to the cut the way your song will be. It is a stand-in, not an MF DOOM track. |
| `DOOMSDAY_2027_CLEAN.mp4` | No words on screen. |
| `DOOMSDAY_2027_COVER.png` | Cover picture. |
| `beat_map.json`, `timeline.json` | Beat grid and every cut. |
| `markers.csv`, `markers_resolve.edl` | Markers for syncing music by hand (the second one loads in DaVinci Resolve). |
| `stems/` | Effects, tones, music and an empty music track, all 38.4 s, 48 kHz (kept out of git, included in the project zip). |

## Put the real song in (a few minutes, no picture is rendered again)

```
cp ALL_CAPS.mp3 assets/audio/
src/song.sh assets/audio/ALL_CAPS.mp3          # add a number to choose the start second yourself
```

This finds the song's beats, picks the best 64, lays them on the film's beats one by one, and applies the moves in `data/remix.json`: filtered opening, stutters before the big cuts, a half-second played backwards, tape stop into the silence, long echo at the end. Edit that file to change them. The film runs at 100 beats per minute, so a slower song plays a little faster and higher.
To re-time the picture to the song instead: `python src/beats.py song.mp3 --film`, then render everything again.

## Put the film clips, comics and animation in

1. Drop them into `assets/doomsday`, `assets/live_action`, `assets/comics`, `assets/animation`, `assets/secret_wars`. They are only ever read.
2. `python src/scan.py --assign` finds every shot, draws contact sheets into `previews/` and proposes a clip for each cut in `data/footage.json`.
3. Look at the sheets, correct `slot`, `t0` (start second) and `eye` (where the eyes are, 0 to 1). The eyes are placed on the same point in every shot.
4. In `data/text.json` set `"use": "footage"` for the words written for that version (VICTOR / VON / DOOM, DOOM REMAINS, BATTLEWORLD).
5. Render.

## Render

```
python3.12 -m venv .venv      && .venv/bin/pip install -r requirements.txt
python3.11 -m venv .venv-bpy  && .venv-bpy/bin/pip install bpy==5.0.1 numpy
src/run_world.sh && src/queue.sh          # 3D shots (Blender, about 1.5 hours on 4 CPU cores)
python src/comp.py plate                  # last frame, used as the reflection in the first one
python src/comp.py film renders/final.mkv # about 15 minutes; S=.5 for a half-size preview, TYPE=0 for no words
python src/sound.py && python src/beat.py && python src/remix.py assets/audio/original_beat.wav && python src/mix.py sfx beat
python src/deliver.py renders/final.mkv DOOMSDAY_2027_SFX_ONLY sfx
python src/qc.py output/DOOMSDAY_2027_SFX_ONLY.mp4
```

## Where things are

| Path | Contents |
|---|---|
| `src/timeline.py` | Every cut, transition, look and word, in beats |
| `src/scenes.py`, `src/worlds.py`, `src/looks.py`, `src/trans.py`, `src/typo.py` | Scenes, planets, drawing styles, transitions, metal type |
| `src/blender/` | 3D: world formation, clock, 2026 numerals, city, countdown machine |
| `src/sound.py`, `src/beat.py`, `src/remix.py`, `src/mix.py` | Effects, stand-in beat, song manipulation, mix |
| `data/` | Beat map, words, remix moves, timeline |
| `assets/public_domain/` | The real solar and blast footage, trimmed |
| `docs/` | Research notes, footage credits and quality report |

Fonts: Anton, Bebas Neue, Cinzel, Oswald, Space Grotesk and JetBrains Mono, all under the SIL Open Font License.
