"""Collects the project into output/DOOMSDAY_2027_V2_PROJECT.zip (source, data, fonts, sound stems, markers, docs). The rendered 3D frames are left out (src/run_world.sh, src/queue.sh and src/queue_doom.sh make them again), and so are the supplied clips, pages and song: unzip them into assets/."""
import zipfile, os, glob, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Z = f"{ROOT}/output/DOOMSDAY_2027_V2_PROJECT.zip"; L = []
shutil.copy(f"{ROOT}/data/beat_map_doom.json", f"{ROOT}/output/beat_map.json"); shutil.copy(f"{ROOT}/data/timeline.json", f"{ROOT}/output/timeline.json")
shutil.copy(f"{ROOT}/README.md", f"{ROOT}/output/README.md")
for pat in ("README.md", "MISSING_ASSETS.md", "requirements.txt", ".gitignore", "src/*.py", "src/*.sh", "src/blender/*.py", "data/**/*.json", "docs/*", "assets/fonts/*", "assets/textures/env_dark.exr", "assets/audio/original_beat.wav", "assets/public_domain/*.mp4", "assets/**/.gitkeep", "output/stems/*.wav", "output/markers*", "output/*.json", "output/DOOMSDAY_2027_V2_COVER.png", "previews/film_contact.jpg"):
    L += [p for p in glob.glob(f"{ROOT}/{pat}", recursive=True, include_hidden=True) if os.path.isfile(p) and not os.path.basename(p).startswith("t_") and os.path.basename(p) != "al.sh"]
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in sorted(set(L)): z.write(p, "doomsday-2027/" + os.path.relpath(p, ROOT))
print(len(set(L)), "files", round(os.path.getsize(Z) / 1e6, 1), "MB")
