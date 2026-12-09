# Media & licensing manifest — SPARC: Engineer the Future

Cost of all assets: **$0**. No paid service, subscription, API credit or paid generator was used.

## Assets in the film

| Asset | File | Origin | Licence |
|---|---|---|---|
| Official SPARC logo | `assets/branding/SPARC_LOGO_ORIGINAL.jpg (IMG_1671.jpeg as supplied)` | Supplied by the user (official club artwork) | Club's own mark - used with the club's supply; not recoloured, redrawn or regenerated |
| All picture (S1-S7) | `scenes/sparc/*.tsx -> cache/render/SPARC_picture.mp4` | Original procedural 3D + motion graphics written for this film (Remotion + three.js) | Original work, no third-party footage |
| Narration | `output/SPARC_VOICEOVER.wav` | Microsoft Edge online neural TTS (voice en-US-AndrewMultilingualNeural) called through MoneyPrinterTurbo's voice service | Synthetic voice, no real person imitated. Microsoft's terms for the free Edge read-aloud endpoint are not a published commercial licence - see limitations; Kokoro (Apache-2.0) is the configured fallback |
| Music score | `assets/music/SPARC_SCORE.wav (+ stems)` | Original, synthesised in code (scripts/stage10_music.py) - no samples, no loops | Original work |
| Sound effects | `assets/sound_effects/SPARC_SFX_BUS.wav` | Original, synthesised in code (scripts/audio/sfx.py, sfx_sparc.py; cue sheet reports/sfx_cues.json) | Original work |
| Space Grotesk | `assets/fonts/SpaceGrotesk-VF.ttf` | Florian Karsten | SIL Open Font License 1.1 (assets/fonts/OFL-*.txt) |
| Manrope | `assets/fonts/Manrope-VF.ttf (+ static instances for subtitles)` | Mikhail Sharanda | SIL Open Font License 1.1 |
| Inter | `assets/fonts/Inter-VF.ttf` | Rasmus Andersson | SIL Open Font License 1.1 |
| JetBrains Mono | `assets/fonts/JetBrainsMono-VF.ttf` | JetBrains | SIL Open Font License 1.1 |

Logo derivatives: SPARC_LOGO_TRANSPARENT / _MARK / _SYMBOL / _TIGHT / _REVEAL_CARD: denoise + 2x Lanczos + background matte only (scripts/stage04_logo.py, reports/logo/).

## Stock footage search (OpenMontage adapters)

Sources queried: coverr, archive_org, openverse, wikimedia, nasa, loc (Coverr answered 401 without a key; LoC timed out; Openverse returned no video). Unavailable without keys: pexels, pixabay_video, unsplash, mixkit, videvo, nara, pond5_pd, esa, noaa, dareful, jaxa.

78 candidates found (archive_org: 26, nasa: 24, wikimedia: 28).

| Probed candidate | Source / licence | Decision |
|---|---|---|
| AMD_K5_CPU_Delid | Wikimedia Commons, CC BY 3.0, EvilmonkeyzDesignz | Rejected — Shows a third-party trademark (AMD) on the die/IHS; amateur bench lighting cannot be matched to the dark-purple grade |
| Hand-made_robotic_arm_with_Arduino | Wikimedia Commons, CC BY-SA 4.0, Giacomo Alessandroni | Rejected — Share-alike licence would bind the whole reel; amateur framing; would read as SPARC's own project, which it is not |
| Parking-Sensor-with-Arduino | Wikimedia Commons, CC BY-SA 4.0, Giacomo Alessandroni | Rejected — Share-alike; low resolution; same risk of implying club work |
| So_werden_Mikrochips_hergestellt | Wikimedia Commons, CC BY 4.0, ZDF/Terra X | Rejected — Carries a broadcaster logo bug; would need attribution on screen; documentary grade clashes |
| Zoom_Into_a_Microchip | Wikimedia Commons, CC BY 3.0, NISENet | Rejected — Not frame-probed (probe batch error); not used - the S3 microprocessor shot is original 3D |

- **archive.org** (26): rejected as a class: licence field is uploader-claimed ('Public Domain / CC - verify per item'); many are YouTube re-uploads with unverifiable rights.
- **Wikimedia, not probed** (23): the other 23 Wikimedia items were screened on metadata only (not viewed): 15 are share-alike or GPL, which would bind the whole reel; the 8 CC BY items are 16:9 landscape, so a 9:16 crop of a 1080p frame is 608x1080 upscaled ~1.8x (soft next to native 1080x1920 renders) and each would need on-screen attribution.
- **NASA** (24): rejected: space/aeronautics subjects do not match any storyboard slot (smart room, factory, vehicle, lab bench).
- **Keyed providers**: Pexels, Pixabay, Unsplash, Mixkit, Videvo, Coverr need API keys; per the brief no keys were requested and no paid service was used.
- **Official footage**: No official SPARC or MPSTME footage was supplied, so none is shown and no generic footage is presented as club or campus footage.

**Result:** No stock footage used. Every shot is original procedural 3D / motion graphics (priority 4-5 in the brief's order).

The full candidate list (URL, creator, licence, slot) is in `reports/media_manifest.json`.
