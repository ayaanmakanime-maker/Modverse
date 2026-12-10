"""Stage 03 - media / licensing manifest.

Lists every asset in the film with its origin and licence, and every stock-footage candidate the
OpenMontage search adapter found, with the reason each was or was not used.
Writes reports/media_manifest.json and reports/MEDIA_MANIFEST.md.
"""
import json
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
VOICE = yaml.safe_load((ROOT / "configuration/sparc.yaml").read_text())["voice"]["voice"].rsplit("-", 1)[0]
cand = json.loads((ROOT / "cache/footage/candidates.json").read_text())

USED = [
    {"asset": "Official SPARC logo", "file": "assets/branding/SPARC_LOGO_ORIGINAL.jpg (IMG_1671.jpeg as supplied)", "origin": "Supplied by the user (official club artwork)",
     "licence": "Club's own mark - used with the club's supply; not recoloured, redrawn or regenerated",
     "derived": "SPARC_LOGO_TRANSPARENT / _MARK / _SYMBOL / _TIGHT / _REVEAL_CARD: denoise + 2x Lanczos + background matte only (scripts/stage04_logo.py, reports/logo/)"},
    {"asset": "All picture (S1-S7)", "file": "scenes/sparc/*.tsx -> cache/render/SPARC_picture.mp4", "origin": "Original procedural 3D + motion graphics written for this film (Remotion + three.js)", "licence": "Original work, no third-party footage"},
    {"asset": "Narration", "file": "output/SPARC_VOICEOVER.wav", "origin": f"Microsoft Edge online neural TTS (voice {VOICE}) called through MoneyPrinterTurbo's voice service",
     "licence": "Synthetic voice, no real person imitated. Microsoft's terms for the free Edge read-aloud endpoint are not a published commercial licence - see limitations; Kokoro (Apache-2.0) is the configured fallback"},
    {"asset": "Music score", "file": "assets/music/SPARC_SCORE.wav (+ stems)", "origin": "Original, synthesised in code (scripts/stage10_music.py) - no samples, no loops", "licence": "Original work"},
    {"asset": "Sound effects", "file": "assets/sound_effects/SPARC_SFX_BUS.wav", "origin": "Original, synthesised in code (scripts/audio/sfx.py, sfx_sparc.py; cue sheet reports/sfx_cues.json)", "licence": "Original work"},
    {"asset": "Space Grotesk", "file": "assets/fonts/SpaceGrotesk-VF.ttf", "origin": "Florian Karsten", "licence": "SIL Open Font License 1.1 (assets/fonts/OFL-*.txt)"},
    {"asset": "Manrope", "file": "assets/fonts/Manrope-VF.ttf (+ static instances for subtitles)", "origin": "Mikhail Sharanda", "licence": "SIL Open Font License 1.1"},
    {"asset": "Inter", "file": "assets/fonts/Inter-VF.ttf", "origin": "Rasmus Andersson", "licence": "SIL Open Font License 1.1"},
    {"asset": "JetBrains Mono", "file": "assets/fonts/JetBrainsMono-VF.ttf", "origin": "JetBrains", "licence": "SIL Open Font License 1.1"},
]

PROBED = {
    "AMD_K5_CPU_Delid": ("Wikimedia Commons, CC BY 3.0, EvilmonkeyzDesignz", "Shows a third-party trademark (AMD) on the die/IHS; amateur bench lighting cannot be matched to the dark-purple grade"),
    "Hand-made_robotic_arm_with_Arduino": ("Wikimedia Commons, CC BY-SA 4.0, Giacomo Alessandroni", "Share-alike licence would bind the whole reel; amateur framing; would read as SPARC's own project, which it is not"),
    "Parking-Sensor-with-Arduino": ("Wikimedia Commons, CC BY-SA 4.0, Giacomo Alessandroni", "Share-alike; low resolution; same risk of implying club work"),
    "So_werden_Mikrochips_hergestellt": ("Wikimedia Commons, CC BY 4.0, ZDF/Terra X", "Carries a broadcaster logo bug; would need attribution on screen; documentary grade clashes"),
    "Zoom_Into_a_Microchip": ("Wikimedia Commons, CC BY 3.0, NISENet", "Not frame-probed (probe batch error); not used - the S3 microprocessor shot is original 3D"),
}

c = cand["candidates"]
by_source = Counter(x["source"] for x in c)
by_slot = Counter(x.get("slot") for x in c)
manifest = {
    "used": USED,
    "footage_search": {
        "tool": "OpenMontage source adapters via scripts/adapters/om_footage_search.py",
        "sources": cand["sources"], "candidates_found": len(c), "by_source": by_source, "by_slot": by_slot,
        "probed": [{"item": k, "source_licence": v[0], "decision": "rejected", "reason": v[1]} for k, v in PROBED.items()],
        "archive_org_items": "rejected as a class: licence field is uploader-claimed ('Public Domain / CC - verify per item'); many are YouTube re-uploads with unverifiable rights",
        "wikimedia_unprobed": "the other 23 Wikimedia items were screened on metadata only (not viewed): 15 are share-alike or GPL, which would bind the whole reel; the 8 CC BY items are 16:9 landscape, so a 9:16 crop of a 1080p frame is 608x1080 upscaled ~1.8x (soft next to native 1080x1920 renders) and each would need on-screen attribution",
        "nasa_items": "rejected: space/aeronautics subjects do not match any storyboard slot (smart room, factory, vehicle, lab bench)",
        "keyed_sources": "Pexels, Pixabay, Unsplash, Mixkit, Videvo, Coverr need API keys; per the brief no keys were requested and no paid service was used",
        "official_footage": "No official SPARC or MPSTME footage was supplied, so none is shown and no generic footage is presented as club or campus footage",
        "result": "No stock footage used. Every shot is original procedural 3D / motion graphics (priority 4-5 in the brief's order).",
    },
    "candidates": [{k: x.get(k) for k in ("source", "source_id", "source_url", "creator", "license", "slot", "width", "height", "duration")} for x in c],
}
(ROOT / "reports/media_manifest.json").write_text(json.dumps(manifest, indent=1, default=dict))

md = ["# Media & licensing manifest — SPARC: Engineer the Future", "",
      "Cost of all assets: **$0**. No paid service, subscription, API credit or paid generator was used.", "",
      "## Assets in the film", "", "| Asset | File | Origin | Licence |", "|---|---|---|---|"]
md += [f"| {u['asset']} | `{u['file']}` | {u['origin']} | {u['licence']} |" for u in USED]
md += ["", "Logo derivatives: " + USED[0]["derived"] + ".", "",
       "## Stock footage search (OpenMontage adapters)", "",
       f"Sources queried: {', '.join(k for k, v in cand['sources'].items() if v == 'available')} (Coverr answered 401 without a key; LoC timed out; Openverse returned no video). "
       f"Unavailable without keys: {', '.join(k for k, v in cand['sources'].items() if v != 'available')}.", "",
       f"{len(c)} candidates found ({', '.join(f'{k}: {v}' for k, v in by_source.items())}).", "",
       "| Probed candidate | Source / licence | Decision |", "|---|---|---|"]
md += [f"| {k} | {v[0]} | Rejected — {v[1]} |" for k, v in PROBED.items()]
md += ["", "- **archive.org** (" + str(by_source.get("archive_org", 0)) + "): " + manifest["footage_search"]["archive_org_items"] + ".",
       "- **Wikimedia, not probed** (23): " + manifest["footage_search"]["wikimedia_unprobed"] + ".",
       "- **NASA** (" + str(by_source.get("nasa", 0)) + "): " + manifest["footage_search"]["nasa_items"] + ".",
       "- **Keyed providers**: " + manifest["footage_search"]["keyed_sources"] + ".",
       "- **Official footage**: " + manifest["footage_search"]["official_footage"] + ".", "",
       "**Result:** " + manifest["footage_search"]["result"], "",
       "The full candidate list (URL, creator, licence, slot) is in `reports/media_manifest.json`.", ""]
(ROOT / "reports/MEDIA_MANIFEST.md").write_text("\n".join(md))
print("\n".join(md))
