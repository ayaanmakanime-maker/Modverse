"""Cuts the chosen seconds of every clip into 30 fps frames: footage/work/<name>/0000.jpg ... (sources stay untouched). usage: cut.py [name ...]"""
import os, sys, subprocess, json; R = os.path.dirname(os.path.abspath(__file__))
# name: (source, start, seconds, width[, extra filter])
C = {
 "runlow": ("mk_32809.mp4", 5.2, 7.2, 1080), "caps": ("mk_20509.mp4", 0, 6, 1280), "runsil": ("mk_608.mp4", 2, 5, 1280),
 "fw_beach": ("mk_4155.mp4", 23.3, 8, 1920), "fw_sea": ("mk_4157.mp4", 5, 7, 1920), "fw_gold": ("mk_4064.mp4", .4, 8, 1920), "fw_palm": ("mk_4151.mp4", 3, 9, 1920), "fw_white": ("mk_28374.mp4", 3, 9, 1280), "fw_red": ("mk_29418.mp4", 11, 6, 1280), "fw_rise": ("mk_4244.mp4", 2, 8, 1280),
 "crowd_sil": ("mk_14084.mp4", 5, 5, 1280), "party": ("mk_51541.mp4", 20, 6, 960), "party2": ("mk_51539.mp4", 10, 6, 960), "cheers": ("mk_48636.mp4", 1, 5, 960), "glasses_c": ("mk_51554.mp4", 2, 4, 960),
 "tanker": ("mk_11937.mp4", 22, 12, 1280), "tanker_top": ("mk_35454.mp4", 2, 12, 1280), "tanker_far": ("mk_17210.mp4", 2, 8, 1280), "pump": ("mk_31961.mp4", 1.4, 5.5, 960), "strait": ("mk_11938.mp4", 2, 6, 960),
 "code": ("mk_50748.mp4", 5.5, 6, 1280), "code_eye": ("mk_46635.mp4", 2, 6, 1280), "server": ("mk_23219.mp4", 1, 9, 1280), "phone": ("mk_42133.mp4", .6, 6, 720), "paper": ("mk_41190.mp4", 0, 6, 960),
 "fans": ("mk_9585.mp4", 2, 6, 1280), "kick": ("mk_43494.mp4", 1, 4.6, 1920), "stadium": ("mk_17399.mp4", 1, 12, 1280), "dribble": ("mk_43484.mp4", 0, 3.3, 960),
 "ghat": ("mk_6799.mp4", 1, 7, 1280), "diya": ("mk_50772.mp4", 1, 5.4, 1280), "tiranga": ("mk_42085.mp4", 2, 7, 1280),
 "lab": ("mk_46748.mp4", 18, 8, 1280), "scope": ("mk_47783.mp4", 14, 6, 960), "fest": ("mk_14088.mp4", 9, 7, 1280), "stage": ("mk_48507.mp4", 13, 8, 1280), "gigphone": ("mk_32590.mp4", 14, 7, 960), "gig": ("mk_17630.mp4", 1, 6, 960),
 "city_hk": ("mk_20215.mp4", 1, 8, 1280), "city_top": ("mk_50998.mp4", 0, 6.3, 1280), "shibuya": ("mk_4401.mp4", 4, 8, 1280), "city_dusk": ("mk_42343.mp4", 14, 8, 1280), "bigben": ("mk_4079.mp4", 1, 5, 960),
 "a2_ignite": ("nasa_c4829.mp4", 26, 20, 1920), "a2_rise": ("nasa_launch_low.mp4", 33, 20, 1920), "a2_trail": ("nasa_c4829.mp4", 350, 12, 1280), "a2_pad": ("nasa_pad.mp4", 2, 10, 1600), "a2_pad2": ("nasa_pad.mp4", 28, 8, 1600), "a2_splash": ("nasa_splash.mp4", 126, 11, 1280), "a2_chutes": ("nasa_chutes.mp4", 1, 8, 1280), "a2_water": ("nasa_chutes.mp4", 9, 8, 1280), "a2_moon": ("nasa_flyby.mp4", 8, 36, 1920),
 "voy_light": ("voy_light.mp4", 0, 14, 1280),
 "fw_gruen": ("fire_gruenburg.webm", 150, 14, 1920), "marathon": ("marathon_vid.webm", 20, 14, 1280), "blockade": ("blockade.webm", 4, 12, 1280), "tripoli": ("tripoli.webm", 2, 10, 1280),
}
def one(n):
    s, a, d, w, *f = C[n]; p = f"{R}/raw/{s}"; o = f"{R}/work/{n}"
    if not os.path.exists(p): return f"{n}: no source yet"
    if os.path.isdir(o) and len(os.listdir(o)) >= d * 30 - 6: return f"{n}: done"
    os.makedirs(o, exist_ok=True); v = f"fps=30,scale={w}:-2:flags=lanczos" + ("," + f[0] if f else ""); r = subprocess.run(["nice", "-n", "15", "ffmpeg", "-v", "error", "-y", "-threads", "2", "-ss", str(a), "-t", str(d), "-i", p, "-an", "-vf", v, "-q:v", "3", "-start_number", "0", o + "/%04d.jpg"], capture_output=True, text=True); return f"{n}: {len(os.listdir(o))} frames {r.stderr[-120:]}"
if __name__ == "__main__":
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(2) as ex:
        for r in ex.map(one, sys.argv[1:] or list(C)): print(r, flush=True)
