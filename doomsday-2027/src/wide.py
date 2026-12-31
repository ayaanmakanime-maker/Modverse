"""Whole film pictures for the fan cut -> renders/wf/<name>/<source frame>.jpg. Only a normal filter is used here (light noise reduction, Lanczos enlargement, sharpening), so faces are never redrawn.
Frames are cut out of the letterbox, nothing else is cropped.   python src/wide.py [name ...]      SH lists every shot: file, first and last source frame"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24000 / 1001
FL = dict(F="Doomsday_Final_Trailer", O="Doomsday_Official_Trailer", S="Doomsday_Special_Look", E="Doctor_Doom_Entrance", G="Doctor_Doom_Green_Energy", L="Doctor_Doom_Lightning", M="Doctor_Doom_Mask", T="Doctor_Doom_Throne")
SH = dict(ent="E 0 41", witch="E 43 58", army="G 44 103", ground="G 0 13", fallen="G 15 42", silh="L 0 15", strike="L 16 23", bolts="L 24 35", prof="L 41 52", thorhd="L 54 67", mask="L 69 87", thorblue="L 89 106", ruin="L 108 130", hand="L 139 145", thrown="L 147 166", throne="T 60 200", eye="M 0 31",
    arms="S 2363 2431", begin="F 3315 3364", cowl="S 1236 1276", hood="S 1010 1080", church="S 580 636", blast="F 3158 3167", palm="F 2436 2448", green="F 3247 3278",
    thor1="F 2332 2342", thor2="F 2361 2371", thor3="S 2012 2031", thorface="S 1870 1934", hammer="O 2682 2706", forest="F 3199 3224", thorarms="F 2991 3025", reed="F 1038 1086", reed2="F 3130 3138", four="F 970 1034", corr="F 2872 2890",
    cap="F 1088 1128", capsil="F 2784 2805", capred="F 2807 2822", shuri="F 3081 3094", panther="O 1091 1121", yelena="O 1720 1770", cyc="F 3863 3873", scream="F 3875 3884", cycfire="S 1603 1631", cycred="F 2713 2745",
    sue="F 3169 3180", sue2="O 2154 2185", fire="O 1290 1313", red="O 2129 2152", johnny="O 262 302", city="F 2481 2520", city2="F 2612 2640", ship="F 2824 2870", night="F 2214 2256", ruins="S 1086 1160", statue="F 2415 2434",
    wave="F 3027 3058", meet="F 3060 3079", team="F 2947 2989", beam="F 3886 3897", magneto="S 1385 1416", xavier="O 1865 1892", loki="S 1543 1568", gambit="O 1348 1367", fight="O 1378 1429", shang="F 3367 3420", thing="F 2543 2561", thing2="O 2090 2127",
    bw="F 1324 1357", bucky="F 1359 1374", ant="F 1376 1398", laser="F 2771 2777")
def main(names):
    json.dump({k: dict(file=f"doomsday/{FL[v.split()[0]]}.mp4", a=int(v.split()[1]), b=int(v.split()[2])) for k, v in SH.items()}, open(f"{ROOT}/data/wide.json", "w"), indent=1)
    def go(n):
        k, a, b = SH[n].split(); a, b = int(a), int(b); d = f"{ROOT}/renders/wf/{n}"; os.makedirs(d, exist_ok=True); hd = k in "EGLMT"
        vf = "crop=1280:530:0:95,hqdn3d=1:1:3:3,unsharp=5:5:0.55:5:5:0" if hd else "crop=768:318:0:57,hqdn3d=1.6:1.4:4:4,scale=1536:636:flags=lanczos+accurate_rnd+full_chroma_int,unsharp=7:7:0.75:5:5:0"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, (a - .5) / FPS):.5f}", "-i", f"{ROOT}/assets/doomsday/{FL[k]}.mp4", "-frames:v", str(b - a + 1), "-vf", vf, "-pix_fmt", "yuvj444p", "-q:v", "2", "-start_number", str(a), f"{d}/%05d.jpg"], check=True); return len(os.listdir(d))
    with ThreadPoolExecutor(4) as P: print(sum(P.map(go, names)), "pictures of", len(names), "shots")
if __name__ == "__main__": main(sys.argv[1:] or list(SH))
