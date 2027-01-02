"""Writes credits/CREDITS.md from the licence list and a short guide into every folder of the project, so the structure of the brief can be used directly.
usage: python3 scripts/write_folders.py"""
import csv, os, shutil
R = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def put(p, s): os.makedirs(os.path.dirname(f"{R}/{p}"), exist_ok=True); open(f"{R}/{p}", "w", encoding="utf-8").write(s.strip() + "\n"); print(p)
A = list(csv.DictReader(open(R + "/exports/NEXUS_ASSET_LICENCES.csv", encoding="utf-8-sig"))); G = {}
for a in A: G.setdefault(a["type"], []).append(a)
c = ["# Credits of NEXUS 001, 2026 WAS ACTUALLY INSANE", "", "Written, designed, animated, scored and mixed with the tools in this folder. NEXUS, his clothes, rig and voice are original.", ""]
for k, l in G.items():
    c += [f"## {k[0].upper() + k[1:]}", ""]
    for a in l: c.append(f"- **{a['asset']}**, {a['creator']}. {a['licence']}. {a['source_url']}" + (f" ({a['attribution']})" if a["attribution"] and a["attribution"] != "not required" else ""))
    c.append("")
c += ["Facts and their sources: `exports/NEXUS_SOURCES.csv`. Complete licence table: `exports/NEXUS_ASSET_LICENCES.csv`."]
put("credits/CREDITS.md", "\n".join(c))
put("environment/README.md", """
# Environment: the archive of time

The world around NEXUS is real 3D space, drawn by code in metres. Nothing here is a flat background.

| Part | Code |
| --- | --- |
| dark archive with the twelve month panels | `engine/ch6.py` (`where`, `lit_at`, `tiles`) |
| giant clock, glass panels, hanging screens, confetti, solid letters | `engine/elements.py` |
| space, lens, depth of field, reflections on the floor, dust, light beams, glass | `engine/stage.py` |
| Earth, Moon, terrain relief, ships, spacecraft | `engine/mesh.py`, `engine/ch1.py`, `engine/ch2.py`, `engine/ch5.py` |
| map data and satellite pictures | `assets/geo/`, made by `scripts/geo.py` and `scripts/geo_lights.py` |
| lights on NEXUS | `engine/nexus_render.py` (`RIG`: portrait, film, clock, walk, table, moon, quiet, phone, day, close) |
""")
put("graphics/README.md", """
# Graphics: type, colour, interface pieces

Colours: `#08090D` ground, `#E01525` crimson, `#550812` deep red, `#F2F2F2` white, `#8294AA` steel, `#0C1524` navy (in `engine/stage.py`).
Type: Archivo (headlines, numbers) and Inter (labels, captions). Both are in `assets/fonts/` with their open licence.
Headline, label with a pin, source line, progress bar, calendar page, phone feed, chat and chart are functions in `engine/film.py`, `engine/stage.py`, `engine/elements.py` and `engine/episode.py`. They are drawn as vectors at the final size, so text is always sharp.
""")
put("motion/README.md", """
# Motion

| Part | Code |
| --- | --- |
| easing with overshoot and settling (`sp`, `expo`, `u`, `sm`), camera paths | `engine/film.py`, `engine/cam.py` |
| acting of NEXUS: poses, faces, gaze, blinking, steps, hands that hold something | `engine/perform.py` |
| performances of this film | `engine/acts.py` |
| cloth and cords that follow the body | `engine/skel.py`, `character/rigs/` |
| 20 library actions | `character/library.py`, saved in `exports/NEXUS_CHARACTER.blend` |
| pictures between the computed ones | `engine/between.py` |
""")
put("compositions/README.md", """
# Compositions

Every scene is one function with `@shot("name", from, to)`. Film 001 has 52 of them in `engine/ch0.py` to `engine/ch6.py`; `docs/STORYBOARD.md` lists them all with time, picture and camera.
`engine/make.py` renders and joins them, `engine/join.py` adds captions. Other episodes use the scene library in `engine/episode.py`.
""")
put("music/README.md", """
# Music

The score is original and made from synthesised instruments: `audio/instr.py` (instruments), `audio/score.py` (score of film 001, tied to the word times), `audio/auto.py` (automatic score for other episodes). No recorded music and no samples of songs are used.
Separate tracks are written to `audio/stems/` when the score is computed (two minutes).
""")
put("sound/README.md", """
# Sound effects and mix

`audio/sfx.py` places and builds the effects, `audio/sfx_list.json` lists the free Mixkit sounds (downloaded by `audio/fetch_sfx.py`), `audio/mix.py` mixes voice, music and effects: music makes room for the voice, -14 LUFS, true peak below -1 dBTP, 48 kHz stereo, checked in mono.
The roar of the Moon rocket is made by synthesis, because the NASA clip has no sound.
""")
put("subtitles/README.md", """
# Subtitles

`NEXUS_CAPTIONS.srt` is the finished subtitle file (the same as in `exports/`). `captions.json` holds the cards that are drawn into the film: at most two lines, `*strong words*` in red. Both come from `scripts/write_captions.py` and the measured word times in `scripts/timing.json`.
""")
shutil.copyfile(R + "/exports/NEXUS_CAPTIONS.srt", R + "/subtitles/NEXUS_CAPTIONS.srt"); shutil.copyfile(R + "/scripts/captions.json", R + "/subtitles/captions.json")
