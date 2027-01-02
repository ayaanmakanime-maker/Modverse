"""Packs the editable project of version 2 into v2/exports/NEXUS_2026_V2_PROJECT.zip: everything of version 2 that is in git and the parts of version 1 it builds on (character, drawing engine, fonts, maps, scripts, documents).
Stock clips, stock sounds, textures and motion recordings are not inside: their licences allow use in a film but not always passing on the files; the tools in scripts/ and v2/scripts/ fetch them again.
The film itself, the single takes of the voice and the exports of version 1 are left out as well. The chosen takes of the voice are packed as FLAC (no loss); timing2.py reads both. usage: .venv-nx/bin/python v2/scripts/package2.py"""
import os, io, subprocess, zipfile, time, soundfile as sf
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); OUT = R + "/v2/exports/NEXUS_2026_V2_PROJECT.zip"
NO = ("exports/", "narration/takes/", "narration/clean/", "narration/auditions/", "episodes/", "previews/", "v2/previews/", "v2/exports/NEXUS_NARRATION_V2.wav", "renders/"); SKIP = (".mp4", ".mkv", ".zip", ".blend1", ".pyc"); EXTRA = ["character/build/body_base.npz", "character/build/hoodie.npz", "character/build/trousers.npz", "character/models/skin.npz"]
def files(): l = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "."], cwd=R, capture_output=True, text=True).stdout.split("\n"); return sorted({f for f in l + EXTRA if f and os.path.isfile(f"{R}/{f}") and not f.endswith(SKIP) and not f.startswith(NO)})
if __name__ == "__main__":
    c = time.time(); L = files()
    with zipfile.ZipFile(OUT + ".part", "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in L:
            if f.startswith("v2/narration/clean/") and f.endswith(".wav"): y, sr = sf.read(f"{R}/{f}", dtype="int32"); b = io.BytesIO(); sf.write(b, y, sr, format="FLAC", subtype="PCM_24"); z.writestr("NEXUS_STUDIO/" + f[:-4] + ".flac", b.getvalue(), zipfile.ZIP_STORED); continue
            z.write(f"{R}/{f}", "NEXUS_STUDIO/" + f, zipfile.ZIP_STORED if f.endswith((".png", ".jpg", ".npz", ".ttf", ".flac", ".mp3")) else zipfile.ZIP_DEFLATED)
    assert zipfile.ZipFile(OUT + ".part").testzip() is None; os.replace(OUT + ".part", OUT); print(len(L), "files", round(os.path.getsize(OUT) / 1e6, 1), "MB", f"{time.time() - c:.0f} s")
