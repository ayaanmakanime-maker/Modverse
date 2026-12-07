# TJR Vault clipping pipeline

Kick streams in → vertical Reels, captions, a compliance report, a publishing queue and a dashboard out.
Everything runs free and locally on your Mac (FFmpeg, Python, Whisper, OpenCV, optional Ollama).
The publishing system starts in **DRY RUN**: nothing is posted until you connect your accounts, pass
the integration tests and choose a mode (see "Publishing system" below and `docs/VAULT_SETUP.md`).

## Setup (once)

```bash
cd tjr-clipper
./setup_mac.sh
```

The script checks what's already installed and reuses it. It asks before installing anything
(ffmpeg/deno via Homebrew, Python packages into a private `.venv`, the Whisper speech model).

## Three Reels a day, automatically

```bash
./daily.sh                 # today's 3 Reels from TJR's Kick streams -> ~/TJR_Clips/daily/<date>/
./install_daily_mac.sh     # run it every morning on this Mac (asks first; --remove to undo)
```

No URL needed. Each run:

1. re-checks the campaign rules, then lists **kick.com/tjr/videos**;
2. **skips casino and betting-app streams** (titles/categories like Stake, gambling, MOON 1000x).
   Gambling puts TJR in a negative light, and the betting app's branding breaks the no-logos rule;
3. for up to 2 new trading streams per run, fetches only the low-res copy and transcribes it. It also
   records what's on screen, so moments where another app fills the screen are never picked;
4. collects every **story moment** above the quality bar across *all* of his ended streams (old and
   new), skipping anything already delivered. It then **draws the day's mix at random**: better
   moments are a bit likelier, and the mix takes at most 2 per stream, with varied topics and music
   moods;
5. renders the draw plus 2 backups. It delivers 3 that pass QC into `daily/<date>/` (a backup only
   steps in when a drawn clip fails):
   the MP4, the caption and a `README.md` with the hook, music and QC per Reel. If fewer than 3
   pass, it delivers fewer and says so; it never pads with weak clips.

Memory lives in `state/` (compressed transcripts, screen timelines, delivered moments). Commit it if
you run the daily job in more than one place, so a moment is never delivered twice.

To review before rendering: `./daily.sh --shortlist` writes `shortlist.json` and today's random draw,
`suggested_picks.json`. Edit the draw, optionally adding a short factual `headline` to each, then run
`./daily.sh --picks suggested_picks.json`.

## Publishing system (TJR Vault)

```bash
./install_vault_mac.sh        # background jobs: scheduler (5 min), production (daily), dashboard
./vault.sh dashboard          # private local dashboard link
./vault.sh status             # queue, mode, accounts, next posts
```

- **Queue.** Every clip the daily runner makes lands in a SQLite queue (`TJR_Clips/vault.db`). The
  unique id is the hash of the video, so a file is never queued twice. Production tops the queue up
  toward 7 days of clips (`vault.buffer_days`), finding new Kick streams on its own, and alerts you
  when fewer than 2 days are left.
- **Scoring.** A 100-point editorial rubric: hook 30, retention 25, entertainment 20, general appeal
  15, payoff 10. Clips need 65 to be made for review and 75 to be auto-approved. Five categories
  (funny, financial drama, psychology, lifestyle & motivation, education) start at a 30/25/20/15/10
  mix. The mix shifts slowly toward what real analytics show works (shrunk toward the prior, never
  below 5% per category). Scores are heuristics, not predictions.
- **Hooks.** Five headline options per clip, built only from his own words: dollar figures with the
  verb he used ("up" stays "up", "sim" accounts are labelled), templates that fire only when he says
  the matching thing, and his own cleanly transcribed lines. Gossip and allegations about real
  people, drug talk and the MOON betting app are never clipped.
- **Edit styles.** Funny and money moments get push-ins on his reaction (only where he reacts) and
  punches on alternate cuts. Education keeps the frame steady. Real gains are green in the subtitles
  and losses red. The whole chart and his face (once) stay on screen in every style.
- **Metadata.** Each clip gets a separate YouTube title, description and tags, plus an Instagram
  caption. All include #TJR, @tjr credit and the paid disclosure. They are unique across the queue
  and checked again right before upload.
- **Publishing.** Uses the official YouTube Data API v3 and the Instagram API, with resumable uploads.
  Each step is saved before the next, so a crash resumes instead of re-uploading, and after an
  unclear error the platform is checked before any retry. The live account id must match the one
  you confirmed, or everything pauses. YouTube's real privacy status is read back: unaudited API
  projects get locked to private, and that is reported, never submitted.
- **Content Rewards** has no public clipper API, so submission is assisted. You get an alert with
  sound, the link is copied and the campaign page opens, then you click "I submitted it". The
  30-minute countdown, 10-minute warning and missed windows are tracked. Posts are only scheduled
  in hours when you can submit.
- **Schedule.** IST slots: 6:30 PM, 9:00 PM and 11:30 PM by default (2:00 AM and 5:30 AM are
  available). YouTube and Instagram are staggered by 10 minutes, and each platform gets up to
  `vault.clips_per_day` clips a day.
- **Analytics and revenue.** Views, retention, likes, shares and countries (YouTube) are collected
  at 24 h, 72 h and 7 d. Estimates use the rate, minimum and cap read from the campaign page; they
  are kept apart from confirmed earnings and payments you enter. No withdrawals are ever started.
- **Modes.** Dry run (default), Manual approval, Automatic (gated). Pause and emergency stop are
  available.

Tests: `.venv/bin/python -m unittest discover -s tests`. They run against fake YouTube and
Instagram servers and cover duplicates, account mismatch, crash recovery, the private-lock check,
gates, scheduling, deadlines and learning.

## Other creators, platforms and campaigns

Campaigns are JSON files in `campaigns/` (TJR's is `campaigns/tjr.json`); add a creator by copying
`campaigns/_example.json`. `./hub.sh discover` / `./hub.sh process` find new content on YouTube (Data API),
Twitch (Helix), campaign Google Drive folders, approved URLs and footage libraries, stream only the parts
they need through FFmpeg, and put the clips in the dashboard's review queue. Extra YouTube/Instagram
accounts go in `campaigns/accounts.json`. Setup, credentials and limits: [docs/MULTI_PLATFORM.md](docs/MULTI_PLATFORM.md).

## Make clips from one video

```bash
./clip.sh "https://youtu.be/Vulini8xbB0"
```

That's it. The dashboard opens when it's done. Other options:

| Command | When |
|---|---|
| `./clip.sh URL --max-clips 5` | override the duration-based clip count (about 1 per 6 min, cap 15) |
| `./clip.sh URL` again | adds *new* clips from the same video, never repeats moments already clipped |
| `./clip.sh URL --redo` | throw away this video's clips and pick again |
| `./clip.sh URL --clips picks.csv` | use your own timestamps (`start,end` per line, e.g. `12:30,13:15`) |
| `./clip.sh URL --source-file ~/Downloads/vod.mp4` | the platform blocked the download, so you saved the file yourself |
| `./setup_mac.sh --update` | YouTube downloads started failing: refresh yt-dlp |

Settings live in `config.json` (clip count, length, subtitle style, output folder `~/TJR_Clips`).

## What it does

1. **Re-reads the campaign rules** (reachclipping.com/TJR) on every run. It warns you if the page changed.
   If the page ever restricts AI tools or editing, it switches itself to manual mode.
2. **Checks dependencies**: FFmpeg and yt-dlp. If either is missing, it asks before installing.
3. **Checks authorization** before downloading anything. The account must be one of the campaign's TJR
   sources (@TJRTrades, @TRichesTrades, kick.com/tjr, instagram.com/tjr, tiktok.com/@tylerjrichez), and
   the platform must serve the video publicly: no DRM, not private or members-only, not live right now.
4. **Fetches audio first** into a temporary folder: audio-only where the platform offers it, otherwise
   its smallest variant. Short videos (under 4 minutes) are downloaded once in full instead.
   It never bypasses DRM, logins or bot checks. If a platform refuses, the run stops and tells you
   your options.
5. **Transcribes** locally with Whisper (word-level timestamps, trading-term spelling hints).
6. **Picks moments** (step 7 below), then **downloads only those sections** at full quality (≤1080p).
   Each section is aligned to the audio by cross-correlation, so the cuts land on the right words.
   It never downloads the whole 1080p video unless section downloads fail.
7. **Finds story moments**: about one clip per 6 minutes of source (`highlights.minutes_per_clip`), 1 to 15.
   It scores every 25–90 s window that starts and ends on sentence boundaries (35–75 s preferred,
   always well under the 3-minute Reels/Shorts limit). Weights: hook 25%, story 20%, retention 15%,
   entertainment 15%, clarity 15%, shareability 10%. *Story* rewards three things:
   - a setup → tension → payoff arc;
   - an ending that lands (a punchline, a conclusion or a pause, not a cut mid-thought);
   - sentences that stay on one subject.

   *Clarity* also penalises dense jargon so non-traders can follow. Overlapping and near-duplicate
   picks are dropped. If Ollama is running, a local model gives a second opinion.
   **Cold open:** if a later line in the moment hooks harder than its first line (e.g. "I can't believe I
   fat fingered that"), that line plays first as a 2–5 s teaser. A whoosh follows, then the full moment,
   where the line is heard again in context. Only his own words are used, and nothing inside the story
   is reordered or cut.
8. **Edits**: trims only dead air between words (laughs and reactions are kept), then cuts on exact
   frame boundaries so audio stays in sync. Speech is never removed or reordered.
9. **Reframes to 9:16**.
   - **Stream with a webcam overlay:** the whole trading screen goes on top, uncropped, so the chart
     context is always readable. His webcam is detected automatically from its straight borders and
     enlarged below the screen, cropped to the webcam only (no chart bleeding in) and lightly sharpened.
     The small webcam inside the screen is filled with the chart's background colour, so his face
     appears once, not twice.
     A blurred copy of the stream fills the background, and an optional headline sits above the screen.
   - **Talking head:** a smooth "camera operator" crop follows TJR's face, with subtle punch-ins on
     alternate jump cuts.
   - Moments where TJR isn't on screen are dropped.
10. **Subtitles**: Montserrat Bold, white with a black outline, 1-3 word phrases, one muted-yellow
   emphasis word at most. In stream layouts they sit on the wall above his head, so they cover
   neither the chart nor his face. They stay inside Instagram's safe area, and every word comes from
   the audio transcript.
11. **Mixes audio**: mood-matched CC0 background music (tense / hype / inspiring / chill, picked from what
   he says). It enters after the cold open and is ducked under TJR's voice. Soft whooshes mark the
   teaser cut and punch-ins.
   Then it **exports** 1080×1920, 30 fps, H.264 High + AAC 192k, −14 LUFS, faststart. No watermark, no logos.
12. **Writes** an Instagram caption per clip: a quote from the clip, a description, a CTA, the credit
   @tjr, a #ad disclosure, #TJR and 4 topic hashtags. It's checked for profit claims and Japanese text.
13. **QC** on every clip: spec, A/V sync, black bars/frames, face on screen and inside the crop,
    subtitle/transcript match, low-confidence words, edit integrity, standalone sense, duplicates, and
    caption compliance. The best possible status is **READY FOR HUMAN REVIEW**. Anything uncertain is
    marked **NEEDS ATTENTION**.
14. **Cleans up**: once every export is verified, the temporary downloads are deleted. Finished
    clips, captions, cover images, transcripts and reports stay. Pass `--keep-temp` to keep the downloads.

## Background music and sound effects

- **Music:** 15 CC0 tracks from OpenGameArt.org (public domain: no fee, no credit needed), sorted
  into mood folders: `python assets/music/fetch_music.py` (setup does this). Each clip gets a track
  matching its mood, rotated so consecutive Reels differ. It's level-matched, skips the track's
  intro, and dips automatically whenever TJR talks (about 17 dB under his voice). Add your own
  licensed tracks to a mood folder if you like.
  Don't use AI-generated music: the campaign bans AI content.
- **Sound effects:** a soft whoosh lands on the punch-in cuts (at most 3 per clip, 8 s apart), with no
  dings, booms or meme sounds. The whoosh is synthesized by FFmpeg, so it needs no license. Use your own
  by dropping `whoosh*.wav` files into `assets/sfx/`.
- Tune everything in `config.json` → `audio` (`music_level_lufs`, `sfx_level_db`, `music_enabled`,
  `sfx_enabled`, `music_credit` for tracks that require attribution).

## Output

```
~/TJR_Clips/
  dashboard.html       review page: watch, copy caption, 30-minute submission timer
  tmp/                 temporary downloads (deleted after verified exports)
  transcripts/         .json (word timings), .srt, .txt
  finished_clips/      the Reels
  thumbnails/          cover frame taken from each clip itself
  captions/            one .txt caption per clip
  reports/             <video>.json and <video>_compliance.md
```

## Manual mode

The campaign bans "AI-generated content". This pipeline generates none: no synthetic footage, voices,
faces or dialogue. It uses software only to transcribe, rank and crop. The campaign rules don't say
whether those assisted steps are allowed. If the organizer tells you they aren't, set the switches
in `config.json` → `assisted_features` to `false`:

- `transcription: false` makes it manual. You pass `--clips picks.csv` with rows `start,end,quote,topic`,
  where you type the quote from what TJR says. There are no auto-subtitles, and the crop is a static
  center crop (or set `edit.layout`).
- `subject_tracking: false` gives a static crop, with no face tracking.
- `burned_subtitles: false` exports clips without subtitles.

If the organizer confirms in writing that the assisted steps are allowed, set
`organizer_confirmed_ai_assist: true` so the compliance reports record it.

## Before and after posting (campaign rules, reachclipping.com/TJR)

- Post manually as a Reel from your account. Don't use collab posts, logos or engagement tricks.
- Submit the link on Content Rewards **within 30 minutes** of posting. The dashboard has a timer.
- Check **Instagram Insights**: at least 50% of the audience must be in the US, UK, CA, AU or NZ.
- Payouts start at **5,000 views** after approval. Nothing here guarantees views or approval.
- Re-check the campaign page before each batch; rules can change.

## Testing on non-TJR footage

`--test-footage --source-file FILE` runs the whole pipeline on any file. Every output is stamped
**TEST ONLY - DO NOT POST**.
