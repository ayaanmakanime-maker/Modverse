"""Packs the whole project into exports/NEXUS_PROJECT.zip: everything that is in git plus the finished character data, so the film can be rendered again without modelling first.
Stock clips and stock sounds are not inside: their licences allow use in a film but not passing on the files. footage/fetch.py and audio/fetch_sfx.py download them again from the same addresses.
usage: python3 scripts/package.py"""
import os, subprocess, zipfile, time
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); OUT = R + "/exports/NEXUS_PROJECT.zip"
EXTRA = ["character/build/body_base.npz", "character/build/hoodie.npz", "character/build/trousers.npz", "character/models/skin.npz", "audio/work/master.wav"]
SKIP = (".mp4", ".mkv", ".zip", ".blend1", ".pyc"); NO = ("episodes/scene-gallery/",)
def files():
    l = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "."], cwd=R, capture_output=True, text=True).stdout.split("\n"); return sorted({f for f in l + EXTRA if f and os.path.isfile(f"{R}/{f}") and not f.endswith(SKIP) and not f.startswith(NO)})
if __name__ == "__main__":
    c = time.time(); L = files()
    with zipfile.ZipFile(OUT + ".part", "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in L: z.write(f"{R}/{f}", "NEXUS_STUDIO/" + f, zipfile.ZIP_STORED if f.endswith((".png", ".jpg", ".npz", ".ttf", ".flac", ".mp3")) else zipfile.ZIP_DEFLATED)
    assert zipfile.ZipFile(OUT + ".part").testzip() is None; os.replace(OUT + ".part", OUT); print(len(L), "files", round(os.path.getsize(OUT) / 1e6, 1), "MB", f"{time.time() - c:.0f} s")
