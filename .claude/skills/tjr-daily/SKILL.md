---
name: tjr-daily
description: Make today's 3 randomised TJR Vault Reels automatically from TJR's ended Kick streams (kick.com/tjr), with storytelling hooks, the full trading screen, mood-matched CC0 music and captions. Use when the user (or a scheduled task) asks for today's/daily reels, "3 reels a day", or the daily TJR run.
---

# Daily TJR Reels

Everything lives in `tjr-clipper/` (see its README, section "Three Reels a day"). Output goes to
`tjr-clipper/TJR_Clips/daily/<date>/`, which the user can open from the app.

## Run

1. **Setup:** if `tjr-clipper/.venv` is missing (fresh cloud container), run `./setup_cloud.sh`. It
   installs the same free packages, font, face model and CC0 music as the original setup; tell the
   user in one line. On the user's Mac, use `./setup_mac.sh`, which asks first.
2. **Shortlist.** If it reports that today's Reels were already delivered, tell the user in one line and
   stop. Start it in the background (it transcribes new streams, about 10 min per hour of stream):
   ```bash
   cd tjr-clipper && ./daily.sh --shortlist --out "$PWD/TJR_Clips"
   ```
3. **Review** `TJR_Clips/daily/<date>/suggested_picks.json`: today's random draw (3 plus 2 backups),
   taken from every quality moment across all of TJR's ended streams. Keep the draw.
   - **Swap a pick only if it fails a check.** Replace it with a random quality moment from
     `shortlist.json` if it doesn't tell a clear story a non-trader can follow (hook, then tension,
     then payoff), or if it portrays TJR unfairly (mocking people, insulting viewers, gambling).
   - **Add a `headline` to each:** a compelling title written for viewers, max ~8 words, that makes
     people want to watch and is true to what happens (e.g. "TJR Begs the Nasdaq to Drop… Live",
     "Almost Every Trade Got Stopped Out… Except His"). Never a quote of his words and never one of
     his sentences cut midway (the user asked for this). Base it only on the transcript; no invented
     events, no money he didn't actually make or lose ("could have made $300K" is not a gain), no
     virality claims, no Japanese.
   - **Whole sentences only:** read the words at both cut points. Each Reel starts where one of his
     sentences starts and ends where one ends. If Whisper ran two sentences together at the end,
     set the exact `end` and `"exact": true` on that pick. Set `"cold_open": false` if the only
     teaser line would be part of a sentence.

   Save the list as `picks.json` (same fields), then render:
   ```bash
   ./daily.sh --picks picks.json --out "$PWD/TJR_Clips"
   ```
   Running `./daily.sh --out "$PWD/TJR_Clips"` alone does the whole thing unattended, with no headlines.
4. **Look at every delivered Reel:** take frames at 1 s and at 25/50/75% (ffmpeg into the
   scratchpad) and view them.
   - **Remove it** if a third-party logo or app is on screen (e.g. MOON, casino or sponsor
     branding), the face is covered, or the subtitles collide with anything. Replace it with a backup
     from `finished_clips/` (copy it and its caption into `daily/<date>/` and fix README.md there),
     or deliver fewer.
   - **Update the memory:** keep `state/used.json` matching what was finally delivered.
5. **Send** the Reels with SendUserFile, plus each caption and a one-line reason. Then commit
   `tjr-clipper/state/` and push to the session's branch, so tomorrow's run doesn't repeat moments.
   Delivered clips also land in the publishing queue (`TJR_Clips/vault.db`; `./vault.sh status`). In
   the cloud session the queue stays in DRY_RUN: real publishing only happens on the user's Mac
   (`docs/VAULT_SETUP.md`). Never connect accounts or change the mode from here.
6. **Remind** the user:
   - post manually;
   - submit on Content Rewards within 30 minutes of posting;
   - check Insights for 50%+ US/UK/CA/AU/NZ viewers;
   - the 5,000-view minimum applies.

## Rules that never change

- **No bypassing.** Never bypass DRM, logins, bot checks or other access controls. If Kick refuses,
  say so and stop.
- **Authorized sources only:** kick.com/tjr (and the other authorized TJR accounts). Casino and
  betting-app streams stay skipped.
- **Original content only.** No AI-generated footage, voices, faces, dialogue or music, and no added
  logos or watermarks. Every caption has #TJR. Words on screen come only from his audio, or from a
  title that is true to the clip.
- **Assistance stops if the campaign restricts it.** Software-assisted steps run only while
  reachclipping.com/TJR doesn't restrict them (the pipeline re-checks every run).
- **Never post or submit anything** for the user. Never say a clip will go viral or be approved.
