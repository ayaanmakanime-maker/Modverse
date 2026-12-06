# TJR Vault autonomous upgrade: progress

Checkpoint before the upgrade: git tag `checkpoint-before-vault-upgrade`.
The resume check-in (scheduled task "Resume TJR Vault upgrade", every 5 h) reads this file.

Rules: never publish/post/submit for real from the cloud session; default mode is DRY RUN;
no new pip dependencies without the user's approval (stdlib + existing packages only).

## Steps
- [x] 1. Inspect project, checkpoint tag
- [x] 2. SQLite state (clips, queue, publications, submissions, metrics, payments, events, settings)
- [x] 3. Category classifier + 100-point rubric (hook 30 / retention 25 / entertainment 20 / appeal 15 / payoff 10), 20-45 s target, category mix 30/25/20/15/10
- [x] 4. Five headline alternatives per clip (fact-checked against transcript) + scoring
- [x] 5. Editing director: category presets, green/red money subtitles, reaction punch-ins
- [x] 6. Platform metadata (YouTube title/description/tags, Instagram caption), unique per clip
- [x] 7. Secrets store (macOS Keychain / 0600 file) + account wizard (YouTube OAuth, Instagram) + binding
- [x] 8. YouTube uploader (resumable, verify public status, duplicate guard, quota)
- [x] 9. Instagram uploader (resumable Reels, permalink, duplicate guard, token refresh)
- [x] 10. Content Rewards: assisted submission (deadline, notify, open page, confirm), automation gated on permission
- [x] 11. Scheduler (IST slots, modes DRY_RUN/MANUAL_APPROVAL/AUTOMATIC, pause, emergency stop), queue replenishment, launchd
- [x] 12. Analytics (24h/72h/7d) + learning (category mix) + revenue tracker
- [x] 13. Storage manager
- [x] 14. Dashboard (local, token-protected)
- [x] 15. Tests: mismatch, duplicates, recovery, full dry run
- [x] 16. Docs + Mac setup + report blockers to user

## Status notes
- Steps 2-15 built; 20 unit tests pass (fake YouTube/Instagram servers); 30 h dry-run rehearsal OK;
  dashboard screenshots checked (no console errors).
- Step 16 (docs) written: docs/VAULT_SETUP.md, README "Publishing system".
- Remaining work is on the USER: run the setup on the Mac (accounts, Google audit, Meta app, Content
  Rewards confirmation, organizer permission). The cloud session never connects accounts.
- Verification render done (2026-12-06 reel4/reel5, 1080x1920 H.264/AAC, QC passed). Fixed from it:
  split numbers in subtitles ($64 ,000 -> $64,000), generic headline beating real quotes, headline
  line balance / overlap with the chart, multi-word reaction push-ins, caption repeating the headline.
  29 unit tests pass.
- ALL CLOUD-SIDE STEPS DONE. Everything left is on the user's Mac (docs/VAULT_SETUP.md).
