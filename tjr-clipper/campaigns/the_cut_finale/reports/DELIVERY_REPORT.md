# The Cut FINALE PART 1: delivery report (2026-12-08)

Mode: **PREVIEW / MANUAL APPROVAL.** Nothing was posted, submitted or connected.

## 1. Asset identity

| Asset | Name on Frame.io | Length | Verdict |
|---|---|---|---|
| Link 1 | F1_Rough 03_261019.mp4 (1920×1080, 23.976 fps, 7.03 GB original) | 46:15.6 | **Finale Part 1.** Used. |
| Link 2 (f.io/q3CaHW3V) | F2 Rough 01 | 48:25 | Finals Pt. 2 (published 48:35). Not used. |
| Link 3 (f.io/CgdIbHwq) | F3 Rough 02 - YouTube 4K | 38:11 | Finals Pt. 3 (published 38:12). Not used. |

Evidence that F1 is Ep. 5 "Whoever Makes the Craziest Swing in 6 Hours Wins | The Cut: Ep. 5, The Finals Pt. 1":
- Audio 0:18: "three finalists competing for $14,000".
- Audio 0:33: "$400 and six hours … in the Home Depot parking lot".
- Audio 0:47: "a freestanding bench swing".
- The board at 0:30 reads "Budget $400 / 6 Hours".
- The full timeline is in `scene_analysis/timeline.json`.

F1 is a **rough cut**, 54 s longer than the published 45:21. It contains placeholders, all of which were avoided:
- "Temp VO" burned in at about 5:45 and 12:15.
- A wheel graphic flagged in a Frame.io comment for a fix.

SHA-256 of the original: `49090af94a6cb43b6215a710093c1e1dacc5b4946ddd5bc0feb1c9683538703f`. The signed download link is not stored anywhere in the repo.

## 2. Provided clips (Drive, 14 files, untouched)

- Hashes and probe data: `reports/provided_manifest.json`.
- Classification: `reports/provided_catalogue.json`.
- Checks: `reports/provided_compliance.json`.

None of the 14 clips is Finale Part 1 footage. They come from earlier episodes, series promos, and one finals on-set promo. Each one's caption points to Finale Part 1 without claiming the clip comes from it.

- **Queued (7):**
  - 001 Janet & Jay rental
  - 003 Jonathan dresser
  - 005 Justin & Jess $50 budget
  - 007 Justin & Jess fallen tree
  - 008 $50 question skit
  - 009 $50 sound diffuser
  - 010 How The Cut works (.mov)
- **Held, duplicate (3):** 002, 004 and 006. Each is a second edit (Paul's) of the same story as 001, 003 and 005. The duplicate index confirms it: picture about 62% alike and transcript about 60% alike.
- **Held, needs your OK (4):** the spoken call to action is out of date in each.
  - 011 finals on-set promo: "goes live next week".
  - 012: "Episode 1 just dropped".
  - 013: "Episode 2 goes live Sunday".
  - 014: "Episode 2 is live".

Every staged copy in `output/provided/` is a hard link to the original, and its SHA-256 was re-checked: all PASS.

## 3. Analysis and selection

- 23 candidates with marks, evidence and risks are in `candidates/candidates.json`.
- Rubric weights: hook 20, curiosity 15, visual 15, story 15, retention 15, US/UK DIY 10, authenticity 5, shareability 5. Compliance is a separate pass/fail gate.
- The spoiler zone covers the placings, winner and points (44:28 to the end) and is never used. Since 2026-12-08, at your request, the judges' feedback to each builder (40:26-44:28) may close a story.
- Two candidates fail compliance:
  - c17: the host says the solo builder is "ahead", which reads as a prediction.
  - c02: the wheel graphic with a pending fix.

| # | Output | Source (F1) | Score | Hook (evidence) |
|---|---|---|---|---|
| 001 | `the_cut_finale_part1_001_chain_kit_discovery.mp4` 51.8 s | 12:45-14:18 | 84 | "He had the chain custom cut… then found this" (13:53 "did you find this kit after you had her custom cut all those pieces?") |
| 002 | `the_cut_finale_part1_002_rope_weave_idea.mp4` 55.1 s | 27:42-28:05, 32:09-32:47 | 82 | "Learning to weave… with 3 hours left" (28:01 "I have to learn how to weave in three hours") |
| 003 | `the_cut_finale_part1_003_time_money_or_advice.mp4` 67.7 s | 34:23-35:36 | 82 | "Last hour: time, money or advice?" (34:44, 35:08) |

Next best, both below the 82 bar and left as spares:
- c01, the $400 / 6 hours reveal: 80.
- c20, "it has to swing" vs "not gonna swing at all": 80. It's spoiler-adjacent.

## 4. Edits ("The Cut" preset)

- Format: 1080×1920, H.264 High / AAC 48 kHz, 23.976 fps.
- Loudness: −14.1, −14.3 and −14.0 LUFS (measured).
- Framing: a tracked 9:16 crop while a clear face is in frame. Otherwise a fitted square panel on a charcoal ground, so the build stays visible.
- On-screen text:
  - A persistent "■ THE CUT — FINALE PART 1" label, in white on charcoal with an orange mark.
  - The hook for the first 3.6 s.
  - Captions of at most 2 lines with one orange keyword, kept out of Instagram's top, bottom and right UI zones.
- Audio: original episode sound only. No music, SFX, logos, AI or added words.
- Words in the captions:
  - Words Whisper was unsure of were dropped, never replaced.
  - Kept low-confidence words, listed in each report for you to check by ear: 001 "Zach," and "I"; 003 "going".
- QA: frame sheets of all three were inspected. Faces stay inside the crop, there are no placeholders, and the text sits in the safe zones.

## 5. Compliance (per clip: `reports/<clip>_compliance.json`)

All three originals: **PASS_WITH_UNVERIFIED**.

- **PASS:**
  - Finale Part 1 footage only, no spoilers, no rough-cut marks.
  - Caption rules: #measuretwice, #thecut, @measuretwicechannel, the Finale Part 1 reference, the Measure Twice YouTube CTA, the disclosure, "The Home Depot" wording, no competitors, no predictions.
  - Truthful hook, format, duration, no logos or AI, duplicate check.
- **UNVERIFIED:**
  - Subtitle accuracy: needs your listen-through.
  - Tier 1 ≥ 30%: depends on the account.
  - Account mapping: not connected.

## 6. Queue, submissions, analytics

- `publishing_queue/queue.json`: 10 posts, 3 a day from Wed 9 Dec, alternating original and provided.
  - Slots: 12:30 London (18:00 IST), 12:30 New York (23:00 IST) and 19:30 New York (06:00 IST next day).
  - DST is handled by zoneinfo, and the US switch is tested.
  - All posts are `awaiting_approval`, and each must stay up 28 days.
  - **Flag:** originals run out after slot 5, leaving 5 provided clips back to back. Render more originals, for example c01 and c20, to keep the alternation.
  - **Flag:** all 7 queued provided clips are used by Sat 12 Dec.
- `submission_queue/submissions.json`: manual Content Rewards submissions, each made after its Reel is live.
- `analytics/performance.json`: empty, never estimated. Earnings = eligible views × $0.002.

## 7. Commands (run in `tjr-clipper/`)

```bash
.venv/bin/python -m clipper.thecut transcribe          # cached Whisper transcripts
.venv/bin/python -m clipper.thecut render              # the 3 picks  (--ids c01,c20 for spares)
.venv/bin/python -m clipper.thecut provided            # stage provided clips untouched + captions + dup index
.venv/bin/python -m clipper.thecut queue --start 2026-12-09 --per-day 3
PYTHONPATH=.:tests .venv/bin/python -m unittest discover -s tests     # 100 tests, all passing
```

## 8. Blockers and open items

1. The "attached campaign guidelines and screenshot" did not arrive. Every term comes from your message, and none was checked against the live Content Rewards page.
2. The Tier 1 definition is unverified. The runner assumes US, UK, CA, AU and NZ.
3. No The Cut Instagram account is connected. `accounts.json` has `thecut` with `expected_id: null`; connect it on your Mac. It never posts to the TJR, gaming or Lauren accounts.
4. F1 is a rough cut. YouTube blocked fetching the published episode's captions from this cloud machine (bot check, not bypassed), so the three moments are not confirmed to survive in the final 45:21 edit. Please spot-check them against the published episode before posting.
5. Prize amount: $14,000 is stated in the episode audio and in the provided finals promo, which matches measuretwice.media. No caption uses an amount except the $50 and $400 heard in the clips.
6. Four provided clips and three duplicate edits are held for your decision (section 2).
7. Media files are on this cloud machine only. Git holds code, transcripts, captions and reports, never video or signed links.
