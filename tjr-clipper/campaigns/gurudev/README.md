# ClipFarm x Gurudev (Art of Living)

Clips from the three episodes in the campaign Dropbox, and nothing else:
- Finding Mastery (Dr. Michael Gervais), Psychology of Stress
- Mayim Bialik's Breakdown
- The Human Upgrade with Dave Asprey #1020

| Clip | Hook | Episode | Length | Music (CC0) |
|---|---|---|---|---|
| `g01_proud_of_failure` | Why You Should Be Proud of Every Failure | Finding Mastery | 29 s | elevate-soft-piano.m4a |
| `g02_pinch_of_salt` | How Much Stress Is Actually Healthy? | Finding Mastery | 27 s | vaporware-calm-piano.m4a |
| `g03_no_time_to_meditate` | "I Don't Have Time to Meditate" | Finding Mastery | 29 s | lifewave-2k.m4a |
| `m01_mental_hygiene` | Your Mind Needs Daily Hygiene Too | Mayim Bialik's Breakdown | 44 s | lifewave-2k.m4a |
| `m02_ten_percent_physical` | Only One Tenth of Reality Is Physical? | Mayim Bialik's Breakdown | 35 s | vaporware-calm-piano.m4a |
| `m03_intuition` | Why Your Intuition Stays Quiet | Mayim Bialik's Breakdown | 41 s | elevate-soft-piano.m4a |
| `d01_curiosity_vs_fear` | The Antidote to Fear of the Unknown | The Human Upgrade with Dave Asprey #1020 | 17 s | elevate-soft-piano.m4a |
| `d02_head_is_a_computer` | You Don't Need a Chip in Your Head | The Human Upgrade with Dave Asprey #1020 | 24 s | lifewave-2k.m4a |
| `d03_bored_or_in_love` | Bored… or in Love? | The Human Upgrade with Dave Asprey #1020 | 25 s | vaporware-calm-piano.m4a |

## How each clip is made

- **One complete answer per clip.** Gurudev's own sentences, cut at sentence boundaries. A short host
  question is kept only where the answer needs it.
- **Gurudev on screen for at least 50% of each clip.** `gurudev_share` classifies the source shots
  (his white robe vs the hosts' dark clothes) and prints the share at render time. Every clip here
  is between 75% and 100%.
- **Words on screen are his own.** Low-confidence words were re-checked with two Whisper models. A word
  is shown only if both models agree; otherwise it is left out of the subtitles. The few corrections
  are listed in each transcript's `notes`.
- **Content left out:** healing and medicine claims, the AG1 and Athena ad reads, and the psychedelics
  and reincarnation segments.
- **Music:** calm CC0 piano at about -27 LUFS under his voice, ducked while he speaks; the clip is
  mastered at -14 LUFS. Track credits are in `assets/music/tracks.json`.
- **Title:** a persistent title (the `title` field; *stars* mark the orange word) sits in a dark band
  above the picture for the whole clip, with his name and the podcast under it, so no text ever covers
  his face (asked for on 2026-12-15).
- **Layout:** close shots follow his face, and the captions sit on his robe.
  Wide shots use a fitted or full-width frame. For the medium shots the face tracker misses, use
  `layout_spans` with a fixed crop.

## Posting (manual, by you)

- **Captions:** `captions/<clip>_<platform>.txt` for Instagram, YouTube and X.
  - Every caption includes his name (Sri Sri on X), @gurudev (@Gurudev on X), the exact line
    "Gurudev Sri Sri Gurudev Sri Sri Ravi Shankar", #artofliving #Gurudev #SriSri and the episode's
    host hashtag.
  - Check a caption with `python -m clipper.gurudev check FILE --platform x --host dave`.
- **Where to post:** a podcast, interview or advice page, never the TJR, The Cut, gaming or Lauren
  pages. One edit per clip. No reposts, no paid boosting, and no comments or DMs to the Gurudev or
  Art of Living pages.
- **Submitting:** submit through Whop after posting. Approval and views are up to the campaign.

Re-render with `python -m clipper.gurudev render [ids]`. The sources live outside the repo. The share
links are not stored.
