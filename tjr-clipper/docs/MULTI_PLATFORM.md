# Multi-platform, multi-campaign clipping

The Kick pipeline (`./daily.sh`, 3 Reels a day from kick.com/tjr) is unchanged. On top of it:

| Piece | Where | What it does |
|---|---|---|
| Campaigns | `campaigns/<id>.json` | One file per creator campaign: sources, permission evidence, creator-country eligibility, payout, audience, hashtags, watermark, clip length, budget, expiry. Add a creator by adding a file; no code. |
| Publishing accounts | `campaigns/accounts.json` | Which YouTube/Instagram account posts which campaigns, 3–5 a day each. |
| Source adapters | `clipper/adapters/` | Kick (existing path), YouTube Data API, Twitch Helix, Google Drive, approved direct URLs/feeds, campaign footage libraries. |
| Stream engine | `clipper/streams.py` | FFmpeg reads authorised media over HTTP through a local proxy that asks for bounded byte ranges. It makes a small chunked analysis copy. Every byte fetched is kept in a temporary copy, so the file crosses the network once, and the full-quality sections are cut from that copy. That copy needs disk space equal to the file. Above `stream.cache_max_gb` (6 GB) it is skipped, and the sections are fetched again by range. Temp files are deleted after each run. |
| Hub | `./hub.sh` | discover → link authorised media → clip → review queue. |
| Vault | `./vault.sh`, dashboard | Review, schedule (US/UK hours, daylight-saving aware), publish (only in the mode you choose), submissions, earnings. |

Nothing in this layer publishes, submits or connects accounts by itself. The vault starts in DRY_RUN and stays there until you change the mode.

## Daily use

```bash
./hub.sh discover            # new uploads/VODs/files on every eligible campaign's sources
./hub.sh process --limit 2   # clip up to 2 queued items; clips land in the dashboard's review queue
./hub.sh status              # queued / needs media / failed, API quota used today
./hub.sh run --dry-run       # what discover + process would do, without fetching media or changing anything
./vault.sh dashboard         # review, approve, schedule; Campaigns / Creators / Discovery / Earnings tabs
python -m clipper.campaigns  # every campaign with ELIGIBLE/BLOCKED and the reasons
```

To run discovery and clipping by itself on your Mac every 6 hours, re-run the background installer with the
opt-in flag (it asks first): `./install_vault_mac.sh --with-hub`. Clips still only reach your review queue.

## Adding a creator or campaign

1. Copy `campaigns/_example.json` to `campaigns/<id>.json` (the file name must equal `id`).
2. Fill in, from the campaign's own page:
   - `permission.confirmed: true` and `permission.evidence`: quote the sentence that allows clipping these sources.
   - `creator_eligibility`: which creator countries may join. Set `confirmed: true` only after you have read the rule.
   - `payout`: rate per 1,000 views, minimum views, minimum payout and maximum payout. `budget`: the remaining budget, when the page shows it. `expires`: the end date.
   - `caption.required_hashtags`, `credit` and `disclosure`.
   - `watermark`: only if the campaign requires one, using the file the campaign gave you.
   - `sources` and the matching `approved_sources` entries. An adapter refuses any channel, folder or host that is not listed there.
3. Add the campaign id to an account's `campaigns` list in `campaigns/accounts.json`.
4. Run `./vault.sh connect contentrewards --campaign <id>` after joining it on Content Rewards.

A campaign is never processed or published while any of these is true:
- it is disabled;
- permission or creator-country eligibility is unconfirmed;
- creators from India are not eligible;
- it has expired;
- its budget is 0;
- its rules page says it is closed, or that AI-assisted editing is restricted.

The dashboard and `python -m clipper.campaigns` show the reason. Eligible campaigns are ordered by priority:
1. open to Indian creators;
2. worldwide audience;
3. low minimums;
4. the engagement your own posts actually got.

Gameplay creators who are rarely on camera can set `"edit": {"no_face_layout": "motion_crop"}` and `"highlights": {"min_face_presence": 0}`. With those, the crop follows the on-screen action, and clips aren't dropped for having no face.

## Where footage comes from (and where it doesn't)

| Source | Discovery | Media that gets processed |
|---|---|---|
| Kick | public VOD list (existing) | existing Kick acquisition. TJR's stays with `./daily.sh`. |
| YouTube | Data API v3: uploads playlist, video stats, comment timestamps (≈3 quota units per channel check, 1 per video for comments; `search.list` is never used) | **Not downloaded by default.** A discovered video is processed only when its file is in the campaign's footage library or Drive folder (name the file with the video id, e.g. `dQw4w9WgXcQ.mp4`, or list it in a manifest). Setting `"media": "existing_downloader"` on a source uses your existing downloader instead. YouTube's Terms restrict downloading, so that is your decision per source. |
| Twitch | Helix: users, archived videos, clips (clip offsets and view counts rank moments inside a VOD) | Helix has no VOD download. VODs need campaign-provided footage, the same as YouTube. Clip files download through *Get Clips Download* only with an editor or broadcaster token (below). |
| Google Drive | Drive API v3 folder listing | the file itself, streamed with your key or token. The token goes through a localhost proxy and never appears in a command line, log or report. |
| Direct | listed URLs or a JSON/RSS feed on an approved host | the URL |
| Library | a local folder or a manifest | the file |

Never: DRM-protected media (detected and skipped), anything behind a login you haven't been given, CAPTCHA or bot-check workarounds, or a source not listed in the campaign file.

## Credentials you need to set up (manual steps)

Put them in `~/.tjr-vault/env`. That file is outside the repository and must be readable only by you. Variables you `export` yourself take precedence.

```bash
mkdir -p ~/.tjr-vault && touch ~/.tjr-vault/env && chmod 600 ~/.tjr-vault/env
open -e ~/.tjr-vault/env     # add KEY=value lines, one per line
```

The hub refuses to start if the file is readable by others. The dashboard shows only *set* / *not set*, never the values.

### YouTube Data API key (discovery)
1. Go to <https://console.cloud.google.com/>, then open your existing TJR Vault project or create one.
2. Go to **APIs & Services → Library → YouTube Data API v3 → Enable**.
3. Go to **Credentials → Create credentials → API key**, then **Edit API key → API restrictions → YouTube Data API v3**.
4. Add `YOUTUBE_API_KEY=...` to the env file.

This key only reads public data. It is separate from the OAuth client you use for uploading, and it doesn't care which Google account owns your channel. The default quota is 10,000 units a day, and the hub caps itself at `hub.youtube_units_per_day` (2,000).

### Twitch app (discovery)
1. Go to <https://dev.twitch.tv/console/apps> and choose **Register Your Application**.
   - Name: anything.
   - OAuth Redirect URL: `http://localhost`.
   - Category: Application Integration.
   - Client type: Confidential.
2. Open the app, copy the **Client ID**, and click **New Secret**.
3. Add `TWITCH_CLIENT_ID=...` and `TWITCH_CLIENT_SECRET=...`.

The hub gets an app token from these by itself (client-credentials grant).

**Optional, for clip files:** this works only if you are the broadcaster or one of their editors.
1. Create a *user* access token with the scope `editor:manage:clips` (or `channel:manage:clips`) through Twitch's authorization-code flow. Use that same app, signed in as the editor account.
2. Set `TWITCH_USER_TOKEN=...` and `TWITCH_EDITOR_ID=<that account's numeric user id>`.

User tokens expire. The hub does not refresh them, so when clip downloads start failing with 401, create a new one. Without these two values, clips still rank moments inside VODs; they just aren't downloaded.

### Google Drive (campaign footage folders)
- **Folder shared as "anyone with the link":**
  1. In the same Google Cloud project, enable **Google Drive API**.
  2. Create an API key restricted to it.
  3. Set `GOOGLE_DRIVE_API_KEY=...`.
- **Private folder shared with your Google account:** set `GOOGLE_DRIVE_TOKEN=` to an OAuth access token with `drive.readonly`. Such tokens last about an hour, and the hub does not refresh them. For regular use, ask the campaign for a link-shared folder and use the API key.

Then add the folder id (the part after `/folders/` in its link) to the campaign's `sources` as `{"platform": "gdrive", "folder_id": "..."}`. Also add it to `approved_sources.drive_folders`.

### Publishing accounts
The existing connection is the `default` account. Nothing changes for it.

For another channel or account:
1. Add it to `campaigns/accounts.json`, for example `{"key": "gaming", "platform": "youtube", "campaigns": ["gamer"], "per_day": [3, 5], "expected_id": null}`.
2. Run:

```bash
./vault.sh connect youtube --client-secret ~/Downloads/client_secret.json --account gaming
./vault.sh test youtube --account gaming
```

Sign in on Google's or Meta's own page with the account that owns *that* channel. It does not need to be your Claude login. Each account's token and confirmed id are stored separately. Optionally set `expected_id` to the channel or account id: then a token for any other account is refused, and publishing pauses.

### Content Rewards
There is no public clipper API, so submissions stay assisted. When a post goes live you get an alert with the link copied and the campaign page open. You submit it yourself, then click *I submitted it*, and later *Approved* or *Rejected*, on the Queue tab. You can also run `./vault.sh submitted POST` and `./vault.sh reviewed POST approved|rejected`. Confirmed earnings are entered by you, and withdrawals are never started.

## Posting times

`vault.slot_mode: "audience"` (the default now) sets times in US Eastern and UK local time: New York 08:30, 10:00, 12:00 and 13:30; London 13:00, 17:00 and 18:00. They are converted to IST for each date, so they move when the US or the UK changes clocks; those changes happen on different weekends, and both are handled. Only times inside your IST submission window are used (`assisted_windows`, 18:00–00:30). That gives about four slots a day, each at least 40 minutes apart. Each account then posts up to its own cap. Set `slot_mode` to `"ist"` to use the old fixed `slots` list.

## Tests

```bash
.venv/bin/python -m unittest discover -s tests -q          # unit suite: local fakes only, ~10 s
.venv/bin/python tests/integration_hub.py --footage FILE    # real pipeline end to end on real footage (few minutes)
```

The unit tests imitate the YouTube, Twitch, Drive and Instagram APIs locally, using the response shapes their documentation gives. The integration run streams real footage through a token-protected fake Drive folder and runs the actual clipping pipeline. It then exercises the review queue, scheduling and a simulated day of publishing. Neither one proves the real YouTube, Twitch or Drive services accept your credentials. That is checked the first time you run `./hub.sh discover` with your keys.
