# The Cut FINALE PART 1 (Measure Twice, presented by The Home Depot)

A separate campaign runner. It never posts, submits or connects anything, and it doesn't touch the TJR pipeline.

| | |
|---|---|
| Campaign file | `campaigns/the_cut_finale.json` (Instagram Reels only, CPM $2, Tier 1 ≥ 30% (target 40%), posts stay up 28 days) |
| Account | `campaigns/accounts.json` → `thecut` (a separate DIY/woodworking Instagram account, **not connected**) |
| Code | `clipper/thecut.py`, tests in `tests/test_thecut.py` |
| Working folder | `campaigns/the_cut_finale/` (media is git-ignored) |

## Folder

```
campaigns/the_cut_finale/
  assets/original/     F1_Rough_03_261019_original.mp4   (Frame.io asset 1, 7.03 GB, not in git)
  assets/provided/     the 14 Drive clips, unchanged      (not in git)
  transcripts/         Whisper transcripts (.json/.srt/.txt) of the episode and every provided clip
  scene_analysis/      timeline.json (stages, speakers, tools, spoiler zone); frames/ contact sheets (not in git)
  candidates/          candidates.json: 23 scored moments, rubric marks, evidence, risks, picks
  output/original/     the_cut_finale_part1_00N_<slug>.mp4  (not in git)
  output/provided/     the_cut_finale_provided_0NN_<slug>.* hard links to the untouched originals (not in git)
  output/covers/       cover frames (not in git)
  captions/            one unique caption per post
  reports/             per-clip compliance (PASS/FAIL/UNVERIFIED), provided catalogue + manifest, duplicate index, hashes
  publishing_queue/    queue.json: alternating original/provided slots in US/UK times (DST-aware), all awaiting approval
  submission_queue/    submissions.json: manual Content Rewards submissions (after each Reel is live)
  analytics/           performance.json: empty until real numbers come in (earnings = eligible views × $0.002)
```

## Commands (from `tjr-clipper/`)

```bash
# 1. Re-download the sources if this folder is fresh (signed links are never stored in git)
#    Frame.io asset 1: open the share link, download the original, save as assets/original/F1_Rough_03_261019_original.mp4
#    Drive clips: download the folder into assets/provided/ with their original names

# 2. Transcripts (local Whisper, cached; already committed, so this is instant unless a file changed)
.venv/bin/python -m clipper.thecut transcribe

# 3. Render the top picks (or chosen ids) with The Cut preset
.venv/bin/python -m clipper.thecut render                 # picks from candidates.json
.venv/bin/python -m clipper.thecut render --ids c01,c20   # specific candidates

# 4. Stage the provided clips unmodified, caption and duplicate-check them
.venv/bin/python -m clipper.thecut provided

# 5. Build the approval queue, submission queue and analytics sheet
.venv/bin/python -m clipper.thecut queue --start 2026-12-09 --per-day 3

# Tests
PYTHONPATH=.:tests .venv/bin/python -m unittest test_thecut
```

## Rules the runner enforces

- Original edits use only the verified Finale Part 1 file (F1). Since 2026-12-08 you allow any part of it, judging and results included. Only the next-episode tease (45:29 to the end) stays out. Captions and titles never give the result away; the clip does.
- Rough-cut placeholders ('Temp VO' at ~5:45 and ~12:15, the wheel graphic with a pending fix at ~1:30 and ~17:45) are never used.
- Captions must have the Finale Part 1 reference, the Measure Twice YouTube CTA, @measuretwicechannel, #measuretwice, #thecut and the disclosure. They must say "The Home Depot" and name no competitor, give no spoilers or predictions, and not be near-copies of another caption.
- Subtitles come from the episode audio only. Words Whisper is unsure of are dropped. A few are kept only when other evidence confirms them, and they're listed in the clip's report for you to check by ear.
- Provided clips are hard-linked, never re-encoded; the hash is checked. Second edits of the same story, and clips with out-of-date calls to action, are held for your decision.
- Duplicate index (`reports/dedupe_index.json`): exact hash, 8-frame perceptual hash, source overlap and transcript similarity.

## Edits for first-time viewers

Most people who see a Reel have never watched The Cut, so each original edit tells a whole story by itself:

- **Hook first.** A title written for viewers, held about 4 s. It's a question or a curiosity gap that the clip itself answers, never a result. Where it helps, the edit cold-opens on the moment's key line, which plays again later in context.
- **Stakes.** A chip under the label stays up the whole clip: `3 FINALISTS · $400 · 6 HOURS · BUILD A SWING`. The host's challenge line or prize line is cut in early.
- **Who's who.** Short cards appear in the title slot, for example `ZACH · BUILDING SOLO`, `JORDAN & BRITTANY · HUSBAND & WIFE` or `LAST HOUR · ADVICE FROM THE HOST`. Each card is backed by the episode audio, recorded in `hook_evidence`.
- **Set-up → tension → payoff → verdict.** Segments run in story order, and each starts and ends on a whole sentence. Subtitles never run across a cut. Each story ends on what the judges told that builder (card: THE JUDGES' VERDICT), never on the placings.

Candidate fields:
- `context`: the chip.
- `cards`: a list of `{at: source seconds, text, for}`.
- `hook_seconds`: how long the title is held.
- `supersedes`: an older cut of the same story. That cut moves to `*/superseded/`, drops out of the queue and the duplicate check, and is recorded in `reports/superseded.json`.

The queue posts the current picks first.

## Daily Reels (11 AM IST)

A scheduled task runs at 10:41 IST. It hands out the next 3 unsent stories scoring **90/100 or more**:

```bash
.venv/bin/python -m clipper.thecut daily --n 3        # JSON: id, score, title, file, caption
.venv/bin/python -m clipper.thecut daily --mark c28,c29   # after sending
```

- **Nothing below 90 is padded in.** If the bank runs short, fewer Reels come and the run says why.
- **What's sent** is recorded in `reports/daily_deliveries.json`.
- **Full screen by default.** Close shots follow the face. Wide shots frame the people: the middle of every detected face, else where the movement is. A full-width graphic such as the scoreboard can use `segment_layouts: {"<segment index>": "fit"}`. A candidate with `layout: "auto"` brings back the old fitted panel.
- **One episode is a limited supply.** Finale Part 1 holds only a handful of 90+ stories.
