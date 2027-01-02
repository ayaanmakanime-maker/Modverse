"""Cuts the real footage that is new in version 2 into 30 fps frames: footage/work/<name>/0000.jpg ...  The sources are fetched from the publishers' own servers into v2/footage/raw (not kept in git).
usage: cut2.py fetch | cut [names]"""
import os, sys, subprocess, shutil; V2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); ROOT = os.path.abspath(V2 + "/.."); RAW = V2 + "/footage/raw"; WORK = ROOT + "/footage/work"
NASA = "https://images-assets.nasa.gov/video/jsc2026m000073_ArtemisIIFlightDay6Highlights_NoLowerThirds/jsc2026m000073_ArtemisIIFlightDay6Highlights_NoLowerThirds~orig.mp4"
SRC = {"blockade.mp4": "https://d34w7g4gy10iej.cloudfront.net/video/2605/DOD_111688730/DOD_111688730.mp4",      # U.S. Forces Enforce Blockade Against Iran, NAVCENT Public Affairs, 25 April 2026, public domain, dvidshub.net/video/1006057
       "tripoli.mp4": "https://d34w7g4gy10iej.cloudfront.net/video/2605/DOD_111688566/DOD_111688566.mp4",       # USS Tripoli (LHA 7) Sails in the Arabian Sea, NAVCENT Public Affairs, 24 April 2026, public domain, dvidshub.net/video/1006026
       "flyby.mkv": (NASA, 1186, 152)}                                                                          # Artemis II Flight Day 6 Highlights, NASA, 6 April 2026: camera on Orion's solar wing
# name: (source, ffmpeg filter, start, seconds)
C = {
 "blockade":  ("blockade.mp4", "fps=30,scale=1280:-2:flags=lanczos", 33.0, 10),
 "blockade_v": ("blockade.mp4", "fps=30,crop=1460:2130:x='(3840*(.653-.0075*max(t-3.0,0))-730)':y=0,scale=1160:-2:flags=lanczos", 39.0, 5.4),       # upright cut that follows the ship
 "tripoli":   ("tripoli.mp4", "fps=30,scale=1280:-2:flags=lanczos", 1.0, 10),
 # Earth sets behind the Moon: 146 s in 4.9 s. Every picture is the mean of 15 neighbours (less noise). Turned by 90 degrees, so that the capsule is below and the Moon above
 "flyby":     ("flyby.mkv", "fps=15,tmix=frames=15,framestep=15,transpose=2", 2.0, 146),
}
def fetch():
    os.makedirs(RAW, exist_ok=True)
    for f, u in SRC.items():
        if os.path.exists(f"{RAW}/{f}"): continue
        a = ["-ss", str(u[1]), "-t", str(u[2])] if isinstance(u, tuple) else []; u = u[0] if isinstance(u, tuple) else u
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-user_agent", "Mozilla/5.0", *a[:2], "-i", u, *a[2:], "-map", "0:v", "-c", "copy", f"{RAW}/{f}"], check=True); print(f, "fetched")
def cut(names):
    for n in names:
        s, f, a, d = C[n]; o = f"{WORK}/{n}"; shutil.rmtree(o, ignore_errors=True) if os.path.isdir(o) and n in C else None; os.makedirs(o)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(d), "-i", f"{RAW}/{s}", "-an", "-vf", f, "-fps_mode", "passthrough", "-start_number", "0", "-q:v", "2", f"{o}/%04d.jpg"], check=True); print(n, len(os.listdir(o)), "pictures")
if __name__ == "__main__": fetch() if sys.argv[1] == "fetch" else cut(sys.argv[2:] or list(C))
