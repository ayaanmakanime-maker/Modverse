# NEXUS STUDIO

Production system for the channel NEXUS: one rigged 3D presenter, one voice, one look, and a tool that turns a topic into an episode.

**Episode 001: 2026 WAS ACTUALLY INSANE** (vertical, 2:57, English)

## Finished files

| File | What it is |
| --- | --- |
| `exports/NEXUS_2026_FINAL.mp4` | the film with captions, 1080 x 1920, 30 pictures per second |
| `exports/NEXUS_2026_CLEAN.mp4` | the same film without burned-in captions |
| `exports/NEXUS_2026_FINAL_light.mp4` | the film again with a lower data rate, small enough for this repository and for sending; upload the big one |
| `exports/NEXUS_CAPTIONS.srt` | subtitle file |
| `exports/NEXUS_THUMBNAIL.png` | cover; two more ideas are in `exports/posting/` |
| `exports/NEXUS_TURNTABLE.mp4` | the character from all sides |
| `exports/NEXUS_PERFORMANCE_TEST.mp4` | narrated acting test |
| `exports/NEXUS_CHARACTER.blend` | the rigged character with 20 actions (Blender 5.0 or newer) |
| `exports/NEXUS_NARRATION.wav` | the voice alone |
| `exports/NEXUS_VOICE_PRESET.json` | settings of the voice |
| `exports/NEXUS_SCRIPT.txt` | narration script |
| `exports/NEXUS_SOURCES.csv` | 33 checked events of 2026 with sources, evidence and uncertainty |
| `exports/NEXUS_ASSET_LICENCES.csv` | every clip, photo, sound and font with its licence |
| `exports/NEXUS_EPISODE_TEMPLATE.json` | form for a new episode |
| `exports/posting/` | titles, descriptions, hashtags, pinned comment, covers |

The two big films (194 MB each) and the project archive are too large for this repository and were delivered directly.

## Next episode

```bash
python generate_episode.py --topic "The Dark Side of Artificial Intelligence" --duration 175 --language en --format vertical
```

Installation, folders, every command and the known limits: [`docs/SETUP.md`](docs/SETUP.md).
Scenes of episode 001: [`docs/STORYBOARD.md`](docs/STORYBOARD.md). References: [`docs/REFERENCES.md`](docs/REFERENCES.md). Credits: [`credits/CREDITS.md`](credits/CREDITS.md).
