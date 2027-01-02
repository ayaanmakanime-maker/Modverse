# NEXUS STUDIO: setup and production guide

Everything runs offline on a normal Linux computer with a processor only. No account, no paid service and no key is needed. Internet is used only to download the free tools, licensed footage and research sources.

Tested on: 4 processor cores, 16 GB memory, no graphics card, Ubuntu, 30 GB disk.

## 1. Install the tools

Three separate Python environments, because Blender, the picture engine and the voice need different versions. `uv` (https://docs.astral.sh/uv/) creates them; `ffmpeg` must be installed.

```bash
cd NEXUS_STUDIO

# Blender as a Python module (character, cloth, Cycles rendering, .blend export)
uv venv -p 3.11 .venv-bpy
uv pip install -p .venv-bpy/bin/python "bpy==5.0.1" "numpy==1.26.4" --extra-index-url https://download.blender.org/pypi/

# picture engine, motion graphics, sound, checks
uv venv -p 3.12 .venv-nx
uv pip install -p .venv-nx/bin/python numpy scipy numba skia-python==144.1 opencv-python-headless scikit-image OpenEXR soundfile pyloudnorm pillow fonttools trimesh embreex pymeshlab

# the voice (VoxCPM2) and its judge (Whisper large-v3, DistillMOS)
uv venv -p 3.12 .venv-vox
uv pip install -p .venv-vox/bin/python voxcpm==2.0.3 "torch==2.8.0" soundfile --extra-index-url https://download.pytorch.org/whl/cpu
uv venv -p 3.12 .venv-judge
uv pip install -p .venv-judge/bin/python faster-whisper==1.2.1 distillmos==0.9.1 praat-parselmouth soundfile
```

If the voice environments are somewhere else, tell the tools:

```bash
export NEXUS_VOICE_PY=/path/to/.venv-vox/bin/python
export NEXUS_JUDGE_PY=/path/to/.venv-judge/bin/python
```

The voice model (about 5 GB) and Whisper (3 GB) download themselves the first time.

Stock clips, stock sounds and the NASA maps are not in the archive: their licences allow use in a film, but not passing on the files. Fetch them once before the first film, from the same free addresses (about 4 GB with the cut pictures; the tools leave pauses between the downloads, so it takes a while):

```bash
python3 footage/fetch.py && .venv-nx/bin/python footage/cut.py                        # clips and photos (Mixkit, NASA, Wikimedia Commons)
.venv-nx/bin/python scripts/geo.py && .venv-nx/bin/python scripts/geo_lights.py       # maps, satellite pictures, the Moon
python3 audio/fetch_sfx.py                                                            # sound effects
```

A graphics card is optional. `export NEXUS_DEVICE=GPU` lets the character render on it (Metal, OptiX, CUDA, HIP or oneAPI, whichever is found); without one the processor computes, as it did for episode 001.

### On a MacBook Air

The studio was made on Linux and has not been run on a Mac yet. All tools above exist for Apple chips (checked on 2 January 2027), and the parts that only work on Intel or Linux switch themselves off. What is different:

- First `brew install ffmpeg uv`. Leave out `--extra-index-url https://download.pytorch.org/whl/cpu`. OpenCV 5 needs macOS 15 or newer.
- `export NEXUS_DEVICE=GPU` uses the graphics part of the chip.
- The voice model needs a lot of memory: up to 11 GB were measured here on the processor. On a Mac with 16 GB close other programs first; `export NEXUS_VOICE_DEVICE=mps` moves it to the graphics part of the chip (the model offers this, it was not tested here). With 8 GB record the voice on another computer and copy the folder `episodes/<name>/voice`, or make a silent draft with `--no-voice`.
- Work with `--quality draft` (small, every third picture, simple figure) until the episode is right, and run `--quality final` once at the end. Every step keeps its finished pictures: after a break, or after closing the lid, start the same command again and it goes on where it stopped.

## 2. Where things are

| Folder | Content |
| --- | --- |
| `character/` | model, cloth, rig, 20 library actions, turntable and performance test |
| `engine/` | camera, stage, motion graphics, 3D maps, compositing, in-between pictures, joining |
| `engine/ch0.py` to `ch6.py`, `acts.py` | the shots and performances of episode 001 only |
| `engine/episode.py` | scene library for every other episode |
| `narration/` | voice preset, auditions, takes, choice of the best take |
| `audio/` | instruments, effects, score of episode 001, automatic score for other episodes, mix |
| `research/` | events, automatic source check, source list |
| `footage/` | download list, cutter, licence list |
| `scripts/` | script, captions, storyboard, quality check, posting package |
| `episodes/` | one folder per new episode |
| `exports/` | finished files |

## 3. Make episode 001 again

```bash
# first fetch footage, maps and sounds, see chapter 1
python3 scripts/write_script.py                                          # script
$NEXUS_VOICE_PY narration/act.py act 0 1 all 4                           # voice takes, then judge.py and choose.py
.venv-nx/bin/python scripts/timing.py && python3 scripts/write_captions.py
.venv-nx/bin/python engine/acts.py export all                            # performances
.venv-nx/bin/python engine/between.py keys all                           # which pictures Cycles has to compute
bash engine/queue.sh S29 S11 S05 S12 S17 S10 S28 S09 S21 S20 S15 S02 S03 S01b S27 S25 S26 S18 S07 S08
.venv-nx/bin/python engine/between.py fill all                           # the pictures in between
.venv-nx/bin/python engine/recap.py                                      # small moving pictures of the film itself for the twelve months of the ending
.venv-nx/bin/python engine/make.py shots all 1.0 0 4                     # worker 0 of 4; start 0, 1, 2 and 3 at the same time
.venv-nx/bin/python audio/score.py; .venv-nx/bin/python audio/sfx.py; .venv-nx/bin/python audio/mix.py audio/work/master.wav
.venv-nx/bin/python engine/make.py join exports/NEXUS_2026_FINAL.mp4 scripts/captions.json audio/work/master.wav 8.5 slow
.venv-nx/bin/python engine/make.py join exports/NEXUS_2026_CLEAN.mp4 none audio/work/master.wav 8.5 slow
.venv-nx/bin/python scripts/qc.py exports/NEXUS_2026_FINAL.mp4 exports/NEXUS_CAPTIONS.srt --seconds 165 180
.venv-nx/bin/python scripts/flash.py exports/NEXUS_2026_FINAL.mp4              # flashing light: safe for photosensitive viewers?
$NEXUS_JUDGE_PY scripts/hear.py exports/NEXUS_2026_FINAL.mp4 docs/speech_in_mix.txt             # can every word be understood in the mix?
```

Every tool prints its own help at the top of its file. Each step keeps finished work, so it can be stopped and started again.

To correct a short part of a finished scene without computing all of it again: `engine/make.py patch S12 73.8 73.9 75.1 75.3` (scene, then pairs of start and end in film seconds).

Times on the test computer: character pictures about 4 hours, all shots about 2 hours, voice about 1 hour, sound 2 minutes.

## 4. Make a new episode

```bash
python generate_episode.py --topic "The Dark Side of Artificial Intelligence" --duration 175 --language en --format vertical
```

1. The tool creates `episodes/the-dark-side-of-artificial-intelligence/`, collects possible sources from OpenAlex, Hacker News and Wikipedia, and writes `WRITER_BRIEF.md` and `script.template.json`.
2. Somebody writes `script.json` in that folder. The form is explained in `exports/NEXUS_EPISODE_TEMPLATE.json`. With `--writer claude` the program Claude Code writes it; that uses your own Claude plan, so it only happens when you say so.
3. Run the same command again. It checks the script, records the voice, times the captions, animates NEXUS, renders the scenes, writes the score, mixes and exports. `--quality draft` (default) gives a fast small preview; `--quality final` renders NEXUS in Cycles and all pictures in full size.

Try it with the small example:

```bash
python generate_episode.py --topic "The Dark Side of Artificial Intelligence" --duration 32 --name ai-teaser --script episodes/examples/dark_side_of_ai_teaser.json
```

Measured on the test computer (4 cores, no graphics card): the example is 33 seconds long and took 23 minutes as a draft, 18 of them for the voice, and 29 more minutes in full quality. A film of three minutes therefore needs about four hours once its script is written.

Scene types: presenter, title, number, chart, globe, footage, document, feed, typing, years. To see every one of them in three minutes, make the silent gallery:

```bash
python generate_episode.py --topic "Scene gallery" --duration 56 --name scene-gallery --script episodes/examples/scene_gallery.json --no-voice
```

Actions for the presenter: talk, both, point, fold, pocket, chin, lean, shrug, walk, sit, turn, salute.
Words between `*` in the script are the strong words: NEXUS gestures there, pictures react there, and the captions show them in red.

The checker stops the episode when a factual line has no verified fact with a source, when a placeholder is left, or when footage does not exist.

## 5. The character in Blender

Open `exports/NEXUS_CHARACTER.blend` in Blender 5.0 or newer.

- In the sidebar (key N) the tab NEXUS has the switches between IK and FK for both arms and legs, the look target, eyelids and brows. If the tab is missing, open the text "NEXUS panel" in the text editor and press Run.
- The 20 actions are in the Action editor, names `01_neutral_standing` to `20_signature_closing`. Assign one to the rig and press Space.
- Body 67 bones, separate meshes for hoodie, trousers, shoes, hands, eyes and cords, five fingers per hand with three joints each.

To add a new library action, write it in `character/library.py` and run `character/library.py bake` and then `character/rig_controls.py`.

## 6. What still needs a person, and known limits

- **The script.** The studio does not invent facts or jokes by itself. A person, or Claude Code with `--writer claude`, has to write it, and a person should read the sources.
- **Footage.** New clips must be added to `footage/list.json` with their address and licence, then `fetch.py`, `cut.py` and `licences.py`.
- **Only vertical 1080 x 1920 and only English** are built and tested.
- **Another language.** The voice model speaks Hindi and many other languages with the same preset. Needed for it: the field `say` in the target language, `language` in `narration/judge.py` for the word times, and a font with the right letters (for Hindi for example Noto Sans Devanagari) in `engine/join.py`.
- **After Effects** was not available. Everything that the brief wanted from it was built with Python, Skia, NumPy and Blender.
- **Loudness** is measured (-14 LUFS, true peak below -1 dBTP, mono). It was not judged by human ears during production.
