"""Collects the project into output/DOOMSDAY_2027_PROJECT.zip (source, data, fonts, sound stems, markers, docs). The rendered 3D frames are left out: they are several gigabytes and src/run_world.sh and src/queue.sh make them again."""
import zipfile, os, glob, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Z = f"{ROOT}/output/DOOMSDAY_2027_PROJECT.zip"; L = []
for n in ("beat_map.json", "timeline.json"): shutil.copy(f"{ROOT}/data/{n}", f"{ROOT}/output/{n}")
shutil.copy(f"{ROOT}/README.md", f"{ROOT}/output/README.md")
for pat in ("README.md", "MISSING_ASSETS.md", "requirements.txt", ".gitignore", "src/*.py", "src/*.sh", "src/blender/*.py", "data/**/*.json", "docs/*", "assets/fonts/*", "assets/textures/env_dark.exr", "assets/audio/original_beat.wav", "assets/public_domain/*.mp4", "assets/**/.gitkeep", "output/stems/*.wav", "output/markers*", "output/*.json", "output/DOOMSDAY_2027_COVER.png", "previews/contact_*.jpg"):
    L += [p for p in glob.glob(f"{ROOT}/{pat}", recursive=True, include_hidden=True) if os.path.isfile(p) and not os.path.basename(p).startswith("t_") and os.path.basename(p) != "al.sh"]
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in sorted(set(L)): z.write(p, "doomsday-2027/" + os.path.relpath(p, ROOT))
print(len(set(L)), "files", round(os.path.getsize(Z) / 1e6, 1), "MB")
