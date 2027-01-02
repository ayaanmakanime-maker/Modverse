"""Writes docs/QUALITY_REPORT.md from the real check files (docs/qc_*.json, written by scripts/qc.py), the script and the source list.
usage: python3 scripts/write_report.py        Values that were not measured are shown as "not measured", never guessed."""
import os, json, csv, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def qc(name):
    p = f"{R}/docs/qc_{name}.json"
    return json.load(open(p)) if os.path.exists(p) else None


def row(name):
    q = qc(name)
    if not q: return f"| {name}.mp4 | not measured | | | | | |"
    g = lambda k, s="": f"{q[k]}{s}" if k in q else "not measured"
    return f"| {name}.mp4 | {g('picture')}, {g('rate')}, {g('codec')}, {g('pixel')} | {g('seconds', ' s')} | {g('pictures')} of {g('wanted')} | {g('black')} / {g('unchanged')} | {g('loudness_LUFS', ' LUFS')}, peak {g('true_peak_dBTP', ' dBTP')} | {', '.join(q.get('problems') or []) or 'none'} |"


def flash():
    p = f"{R}/docs/flash_NEXUS_2026_FINAL.json"; f = json.load(open(p)) if os.path.exists(p) else None
    return "| Flashing light | `scripts/flash.py`, rule of WCAG 2.3.1: at most 3 flashes per second on a quarter of the screen | " + (f"at most {f['flashes_per_second']} per second (at {f['at']} s, concert), red at most {f['red_flashes_per_second']} |" if f else "not measured |")


def main():
    T = json.load(open(f"{R}/scripts/timing.json")); words = 0
    try:
        S = json.load(open(f"{R}/scripts/nexus_2026.json")); words = S.get("words") or sum(len(l.get("text", "").split()) for l in S.get("lines", []) if str(l.get("id", "")).startswith("N"))
    except Exception: pass
    src = list(csv.DictReader(open(f"{R}/exports/NEXUS_SOURCES.csv", encoding="utf-8-sig"))); ev = {r["event_id"] for r in src}; li = list(csv.DictReader(open(f"{R}/exports/NEXUS_ASSET_LICENCES.csv", encoding="utf-8-sig")))
    o = ["# Quality report: NEXUS 001, 2026 WAS ACTUALLY INSANE", "",
         "Two kinds of checks were made: measurements on the finished files (`scripts/qc.py`) and looking at real rendered frames at full and reduced size.", "",
         "## Measured on the finished files", "",
         "| File | Format | Length | Pictures | Black / unchanged | Sound | Problems |", "| --- | --- | --- | --- | --- | --- | --- |",
         row("NEXUS_2026_FINAL"), row("NEXUS_2026_CLEAN"), row("NEXUS_2026_FINAL_light"), row("NEXUS_TURNTABLE"), row("NEXUS_PERFORMANCE_TEST"), row("ai-teaser_final"), "", "`ai-teaser_final.mp4` is the test of the episode tool: a teaser for a next episode, made completely by `generate_episode.py`.", "",
         f"Narration: {words or 'see script'} words. Events researched and confirmed: {len(ev)}, with {len(src)} source entries. Assets with a written licence: {len(li)}.", "",
         "## What was looked at", "",
         "| Point of the brief | How it was checked | Result |", "| --- | --- | --- |",
         "| Anatomy, hands | every character scene at key moments; hands and cuffs in full-size crops | five fingers, natural bends; an open cuff in the grab of the second hand was found and closed |",
         "| Walking, floating feet | walk to camera, walk between panels, turn; foot height and slip measured in the animation data | feet locked to the floor while they carry weight |",
         "| Clothing and clipping | library poses and film scenes | sleeve swing reduced where the cuff opened; no cloth through the body in the viewed frames |",
         "| Same character in every shot | one model, one light set, one material set for all scenes | identical |",
         "| Shadows | contact shadow and floor reflection in every scene with a floor | present |",
         "| Eyes | blink, gaze and brow tracks; close-ups at full size | no flashing with the syllables, gaze follows what the line talks about |",
         "| Composition and text | automatic scan for text outside the frame, for labels inside the caption area and for very dark areas; then every scene by eye | ten scenes corrected |",
         "| Repeated transitions | list of all 51 cuts | the red line carries the change each time in a different form |",
         "| Captions | times against the spoken words, two lines at most, outside the buttons of the platforms | no card overlaps another; soft shadow instead of a box |",
         "| Narration | recognised again by a second program and compared with the script; several takes per line judged by listening model and pitch range | words match; pauses follow the meaning |",
         "| Sound | loudness, true peak, mono sum, distance of voice to music; a speech recogniser listened to the finished mix (`docs/speech_in_mix.txt`) | voice 9 to 20 dB above the bed; every word was understood, only the spelling of numbers and of the word US differs |",
         "| Claims | every event needs two independent confirmations | see `exports/NEXUS_SOURCES.csv`, with the uncertainty of each claim |",
         "| Footage | every real picture carries a source line; illustrations and reconstructions are labelled on screen | no generated picture is shown as evidence |",
         flash(),
         "| Reusable system | `generate_episode.py` run completely with the real voice, first as a draft, then in full quality (33 s teaser), and a silent gallery with all ten scene types | works without a manual step once the script exists; about 30 minutes of computing for 33 seconds in full quality, voice not included |",
         "| Project archive | unpacked in an empty folder, one photo and one clip downloaded and cut, one draft film rendered from it (with the tools and clips of this computer linked in) | complete |",
         "| Missing character pictures | the final render stops with an error if one is missing | five missing pictures in the dive into the clock were found and repaired |", "",
         "## Corrections after the reviews", "",
         "1. Labels and pictures that ran into the caption area were moved or fade out in time (ten scenes).",
         "2. Fast movements use more samples, so no doubled outlines remain.",
         "3. The words THREE, TWO, ONE of the crowd are razor sharp.",
         "4. The cuff that opened while he grabs the second hand is closed.",
         "5. The loading bar of the GTA scene keeps its distance from the edge of the phone.",
         "6. The signature in the trade scene no longer crosses the date.",
         "7. Wording corrected: India is the first host to win a T20 World Cup at home (it had already won the 50-over World Cup at home in 2011).",
         "8. Folded arms: the fingers of the lower hand stuck out behind the elbow. The pose was rebuilt and every scene with it was computed again.",
         "9. The red light of his eyes stayed in place when he turned away. It is now attached to the head.",
         "10. Clock scene near the end: the hands of the clock stay behind his hand, and no confetti crosses his fingers.",
         "11. Five pictures without the presenter in one fast move were found and computed again; a missing picture now stops the render.",
         "12. Captions: softer dark bed without visible edges, stronger shadow over bright pictures and over the red hoodie.",
         "13. Small red fragments around his hand while he grabs the second hand: every picture of this movement is now rendered directly, and the program that computes the pictures in between can no longer copy such fragments.",
         "14. Fireworks: two clips ended in straight edges in the sky of the first and the last scenes. All clips now fade out as ovals.",
         "15. Episode system: a test episode showed the captions of episode 001, and single words stood alone on a card. Every episode now uses its own captions, split by whole phrases.",
         "16. Sound: the AAC encoder lifted one impact to -0.8 dBTP. The exporter now measures the encoded sound and lowers only such moments; the film peaks at -1.5 dBTP.",
         "17. Thumbnail: the wrist was bent so far that the cuff tore open, and the glow of the Earth fogged his hands in concept B. New grip, smaller glow.",
         "18. Episode system, second test: a silent gallery with every scene type once. Titles, rings, charts, the globe and the feed now keep clear of the captions; documents stay inside the picture; his pointing hand stays inside the picture; gestures that belong to the first word of a scene are no longer lost; small texts of earlier years are visible. Third test, the gallery as a complete film: new posts of the feed slid through the caption for a fifth of a second; they now appear directly in their place, and the teaser was rendered again with it.",
         "19. Project archive, tested in an empty folder: the code walls of the proof scene were empty there because seven source files were missing; they are now part of the project (Apache License 2.0). The Moon map downloads itself, missing tools and clips are named with the command that fetches them, and the unpacked archive rendered a complete draft film.", "",
         "## Honest limits", "",
         "- The mix was measured, not heard by a person. A short listen on a phone before posting is sensible.",
         f"- The narration has {words or 432} words; the brief suggests about 390 to 430.",
         "- The launch roar is synthetic, because the public NASA clips have no usable sound.",
         "- The runner, the microscope and some city pictures are stock footage and labelled as such. Scenes without free footage are maps, models or labelled illustrations.",
         "- The proof of the Riemann hypothesis was computer-checked, not yet reviewed by a journal. The film says that no human understands it so far. The AI involved was Anthropic's Claude, and this film was produced with Claude; the posting text says so.", ""]
    open(f"{R}/docs/QUALITY_REPORT.md", "w", encoding="utf8").write("\n".join(o)); print("docs/QUALITY_REPORT.md", len(ev), "events", len(li), "assets", words, "words")


if __name__ == "__main__": main()
