# NEXUS_2026_V2

The improved version of episode 001 "2026 WAS ACTUALLY INSANE". Version 1 (everything outside this folder) is unchanged; version 2 uses its character, its voice and its drawing engine and adds its own acting, rooms, cameras, pictures and sound.

## What is where

| Folder | Content |
|---|---|
| `scripts/` | script (`script.json`), timing of the finished voice (`timing.json`), tools for maps, textures and new real footage (`get_maps.py`, `get_textures.py`, `cut2.py`), sources and licences (`licences2.py`) |
| `engine/acts2.py` | the 37 performances of NEXUS with their cameras: what he does on which word |
| `engine/act2.py`, `skel2.py`, `mocap.py` | acting system: recorded human movement, hands that reach their goal, planted feet, breathing, blinking, looks |
| `engine/cloth2.py`, `cloth2_post.py` | simulation of hoodie, hood and cords |
| `engine/render2.py` | renders the key pictures of him (Blender/Cycles); settings measured against version 1 |
| `engine/inbetween.py`, `between2.py`, `finemesh.py` | the pictures between the key pictures, drawn from the true surface with movement blur |
| `engine/batter.py` | the batsman in the cricket shot |
| `engine/sets.py`, `sets2.py`, `kit.py`, `plates.py` | the 3D rooms and their render (Blender/Cycles) |
| `engine/setview.py` | puts him into the rooms: true shadows, mirror image in the floor, haze with light beams, lens blur |
| `engine/sh1.py` to `sh6.py` | the 52 shots |
| `engine/shots2.py`, `farm.py`, `join2.py` | preview, render queue, transitions, captions, final file |
| `audio/` | music (`score2.py`), effects and ambience (`sfx2.py`), mix (`mix2.py`) |
| `motion/clips.npz` | the parts of the motion recordings that the film uses |
| `docs/` | brief to result (`CHANGES_V2.md`), sources and licences (`SOURCES_AND_LICENCES.md`) |
| `exports/` | script, narration, captions, source and licence tables |

## Change something

All commands run in `NEXUS_STUDIO/`. `.venv-nx` is the normal Python, `.venv-bpy` the one with Blender (see `docs/SETUP.md`).

```
.venv-nx/bin/python v2/engine/acts2.py look S14 6          # quick picture sheet of a performance
.venv-nx/bin/python v2/engine/shots2.py look S14 .3 6      # quick picture sheet of a shot
.venv-nx/bin/python v2/engine/acts2.py export S14          # after changing a performance
bash v2/engine/run2.sh cloth S14; bash v2/engine/run2.sh keys S14; bash v2/engine/run2.sh render S14; bash v2/engine/run2.sh fill S14
.venv-nx/bin/python v2/engine/shots2.py order S14; bash v2/engine/run2.sh plates S14      # after changing a room or a camera
.venv-nx/bin/python v2/engine/farm.py wait                 # assembles every shot whose parts are ready
.venv-nx/bin/python v2/audio/cue2.py all; .venv-nx/bin/python v2/audio/score2.py; .venv-nx/bin/python v2/audio/sfx2.py; .venv-nx/bin/python v2/audio/mix2.py
.venv-nx/bin/python v2/engine/join2.py check; .venv-nx/bin/python v2/engine/join2.py film v2/exports/NEXUS_2026_V2.mp4
```

Finished work is kept: delete the pictures of an act (`v2/renders/cy/<act>`, `v2/renders/nexus/<act>`), of a room (`v2/renders/sets/<shot>/*.exr`) or of a shot (`v2/renders/shots/<shot>`) to make them new.

Downloaded raw material (`footage/raw`, textures, satellite pictures, motion recordings) is not in the repository because of its size; the tools in `scripts/` fetch it again and `docs/SOURCES_AND_LICENCES.md` names every source.
