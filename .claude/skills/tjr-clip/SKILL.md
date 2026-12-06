---
name: tjr-clip
description: Turn a TJR video URL (YouTube @TJRTrades/@TRichesTrades, kick.com/tjr, instagram.com/tjr, tiktok.com/@tylerjrichez) into edited 9:16 Instagram Reels with captions for the TJR Vault account and the TJR Content Rewards campaign. Use whenever the user gives a TJR video/stream URL, says "clip this", or asks to run the TJR clipping workflow.
---

# TJR clipping workflow

The user only needs to give a URL. Everything else is in `tjr-clipper/` (see its README).

## Run

1. If `tjr-clipper/.venv` is missing, set up first. On the user's Mac, run `./setup_mac.sh`: it asks
   before installing anything. In a cloud session, create the venv and `pip install -r requirements.txt`
   into it, after telling the user. Get the font and face model the way `setup_mac.sh` does.
2. Run the workflow (runs a long time, so start it in the background):
   ```bash
   cd tjr-clipper && ./clip.sh "<URL>" --out "$PWD/TJR_Clips"
   ```
   It does all of the following itself, with no flags needed:
   - re-checks the campaign rules page
   - verifies the account and that the platform serves the video publicly (no DRM, not private, not live)
   - fetches the audio first and transcribes it locally
   - picks about one clip per 6 source minutes (1-15, fewer if moments are weak)
   - downloads only those sections at full quality, then renders, captions (#TJR) and QCs them
   - deletes the temp downloads once the exports are verified
3. Report back: clips made and each one's status, the dashboard path (`TJR_Clips/dashboard.html`),
   anything flagged NEEDS ATTENTION, and the posting reminders (manual upload; submit on Content
   Rewards within 30 min; check Insights for 50%+ US/UK/CA/AU/NZ audience; 5,000-view minimum). Send
   the best clip or two with SendUserFile.

## Rules that never change

- Never bypass DRM, logins, bot checks ("Sign in to confirm you're not a bot") or other access
  controls: no impersonation add-ons, alternate player clients or cookie tricks the user didn't
  set up. If a platform refuses, say so and offer: run on the user's own connection, their own
  browser cookies via `download.cookies_from_browser`, or `--source-file` with a file they saved.
- Only authorized TJR accounts. Never clip other creators, even if asked to "just test" (use
  `--test-footage` on public-domain footage for tests; it stamps everything DO NOT POST).
- No AI-generated footage, voices, faces, dialogue or music, and no logos or watermarks. Every
  caption has #TJR. Never post or submit anything for the user.
- Software-assisted steps (transcription, ranking, tracking, subtitles) run only while the campaign
  page doesn't restrict them. The pipeline checks this every run and switches to manual mode
  (`--clips picks.csv`) if it does.
- Never say a clip will go viral or be approved.
