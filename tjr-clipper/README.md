# TJR Vault clipping pipeline

One URL in → vertical Reels, captions, a compliance report and a review dashboard out.
Everything runs free and locally on your Mac (FFmpeg, Python, Whisper, OpenCV, optional Ollama).
Nothing is posted or submitted for you.

## Setup (once)

```bash
cd tjr-clipper
./setup_mac.sh
```

The script checks what's already installed and reuses it. It asks before installing anything
(ffmpeg/deno via Homebrew, Python packages into a private `.venv`, the Whisper speech model).

## Make clips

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
7. **Finds moments**: about one clip per 6 minutes of source (`highlights.minutes_per_clip`), 1 to 15.
   It scores every 20–60 s window that starts and ends on sentence boundaries
   (hook 25%, retention 25%, entertainment 20%, standalone clarity 15%, shareability 15%), then drops
   overlapping and near-duplicate picks. If Ollama is running, a local model gives a second opinion.
8. **Edits**: trims only dead air between words (laughs and reactions are kept), then cuts on exact
   frame boundaries so audio stays in sync. Speech is never removed or reordered.
9. **Reframes to 9:16**. For a talking head, a smooth "camera operator" crop follows TJR's face, with
   subtle punch-ins on alternate jump cuts. For a stream (charts plus a facecam), the screen goes on top
   and the facecam below. Moments where TJR isn't on screen are dropped.
10. **Subtitles**: Montserrat Bold, white with a black outline, 1-3 word phrases, one muted-yellow
   emphasis word at most. They sit below the face and inside Instagram's safe area. Every word comes
   from the audio transcript.
11. **Mixes audio**: optional background music, ducked under TJR's voice, plus soft whooshes on punch-ins.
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

- **Music:** drop a licensed track into `assets/music/` (see the README there for free sources).
  It's level-matched, fades in and out, and dips automatically whenever TJR talks (about 17 dB under his
  voice), so he's always clear. With no track in the folder, clips are made without music.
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
