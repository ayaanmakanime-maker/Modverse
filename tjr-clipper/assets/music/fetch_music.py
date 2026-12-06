"""Download the CC0 background tracks listed in tracks.json into assets/music/<mood>/.

    python assets/music/fetch_music.py

Each file is checked against the sha256 recorded when the track was reviewed, then converted
to AAC (.m4a). Already-downloaded tracks are skipped. Standard library + ffmpeg only.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    tracks = json.loads((HERE / "tracks.json").read_text())["tracks"]
    ok = 0
    for t in tracks:
        dest = HERE / t["mood"] / t["file"]
        if dest.exists():
            ok += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(t["download"], headers={"User-Agent": "TJRClipper/1.0 (CC0 music fetch)"})
        try:
            data = urllib.request.urlopen(req, timeout=120).read()
        except Exception as e:
            print(f"  could not download {t['title']}: {e}")
            continue
        if hashlib.sha256(data).hexdigest() != t["sha256"]:
            print(f"  {t['title']}: file changed since it was reviewed (checksum mismatch); skipped")
            continue
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / ("src" + Path(t["download"]).suffix)
            src.write_bytes(data)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vn", "-ac", "2", "-ar", "48000",
                            "-c:a", "aac", "-b:a", "192k", str(dest)], check=True)
        ok += 1
        print(f"  {t['mood']:9s} {t['title']} by {t['author']} (CC0)")
    print(f"{ok}/{len(tracks)} tracks ready in {HERE}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
