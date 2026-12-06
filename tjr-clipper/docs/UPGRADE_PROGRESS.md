# TJR Vault autonomous upgrade: progress

Checkpoint before the upgrade: git tag `checkpoint-before-vault-upgrade`.
The resume check-in (scheduled task "Resume TJR Vault upgrade", every 5 h) reads this file.

Rules: never publish/post/submit for real from the cloud session; default mode is DRY RUN;
no new pip dependencies without the user's approval (stdlib + existing packages only).

## Steps
- [x] 1. Inspect project, checkpoint tag
- [ ] 2. SQLite state (clips, queue, publications, submissions, metrics, payments, events, settings)
- [ ] 3. Category classifier + 100-point rubric (hook 30 / retention 25 / entertainment 20 / appeal 15 / payoff 10), 20-45 s target, category mix 30/25/20/15/10
- [ ] 4. Five headline alternatives per clip (fact-checked against transcript) + scoring
- [ ] 5. Editing director: category presets, green/red money subtitles, reaction punch-ins
- [ ] 6. Platform metadata (YouTube title/description/tags, Instagram caption), unique per clip
- [ ] 7. Secrets store (macOS Keychain / 0600 file) + account wizard (YouTube OAuth, Instagram) + binding
- [ ] 8. YouTube uploader (resumable, verify public status, duplicate guard, quota)
- [ ] 9. Instagram uploader (resumable Reels, permalink, duplicate guard, token refresh)
- [ ] 10. Content Rewards: assisted submission (deadline, notify, open page, confirm), automation gated on permission
- [ ] 11. Scheduler (IST slots, modes DRY_RUN/MANUAL_APPROVAL/AUTOMATIC, pause, emergency stop), queue replenishment, launchd
- [ ] 12. Analytics (24h/72h/7d) + learning (category mix) + revenue tracker
- [ ] 13. Storage manager
- [ ] 14. Dashboard (local, token-protected)
- [ ] 15. Tests: mismatch, duplicates, recovery, full dry run
- [ ] 16. Docs + Mac setup + report blockers to user
