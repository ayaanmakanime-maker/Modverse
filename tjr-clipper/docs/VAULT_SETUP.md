# TJR Vault: one-time setup for automatic publishing

Everything below happens once, on your Mac, in Terminal inside the `tjr-clipper` folder. Nothing is
published until you finish it **and** switch the mode away from DRY RUN. Passwords and one-time codes
are only ever typed into Google's or Meta's own pages, never into Terminal or chat.

## 0. Get the code, then install the background jobs

First time on this Mac:
```bash
git clone https://github.com/ayaanmakanime-maker/Modverse.git
cd Modverse && git checkout claude/wonderful-gauss-a2bgoa && cd tjr-clipper
```
Already have it: `cd` into `Modverse/tjr-clipper`, then
`git fetch && git checkout claude/wonderful-gauss-a2bgoa && git pull`.

```bash
./setup_mac.sh                 # reuses what you have; asks before installing anything
./install_vault_mac.sh         # scheduler every 5 min, production daily 07:40, dashboard at login
./vault.sh dashboard           # prints your private dashboard link (http://127.0.0.1:8765/?t=...)
```

No new software is needed: the publishing system uses only Python's standard library, plus the ffmpeg
and Python you already have.

## 1. YouTube (official YouTube Data API v3)

Your Claude login and your YouTube Google account can differ. Use the account that **owns the
clipping channel**.

1. Go to https://console.cloud.google.com, sign in, and create a project (for example "TJR Vault").
2. **APIs & Services → Library**: enable **YouTube Data API v3** and **YouTube Analytics API**.
3. **APIs & Services → OAuth consent screen**: choose External and fill in the app name and your email.
   Add yourself under **Test users** (the Google account that owns the channel).
4. **APIs & Services → Credentials → Create credentials → OAuth client ID → Desktop app**. Download
   the JSON file.
5. Run:
   ```bash
   ./vault.sh connect youtube --client-secret ~/Downloads/client_secret_XXXX.json
   ```
   Your browser opens on Google's sign-in. Pick the channel owner's account and approve. Terminal then
   shows the channel name, handle, picture link and channel ID. Type the handle to confirm. From then
   on, uploads only ever go to that channel ID. If the live token ever points at another channel,
   everything pauses.
6. Test it:
   ```bash
   ./vault.sh test youtube
   ```
7. Once the test works, go back to the consent screen (**Google Auth Platform → Audience**) and click
   **Publish app** (status "In production"). While the app is in "Testing", Google expires the sign-in
   every 7 days. You don't need Google's verification for your own use: the next time you connect, Google
   shows "Google hasn't verified this app". Click **Advanced → Go to (app name)**. It's your own app.
   This uploads a 4-second **unlisted** test card (no TJR footage) and reads back its real status.

**The audit (important).** YouTube locks every upload from an API project that hasn't passed its
compliance audit to **private**. If the test reports "locked to PRIVATE", apply here:
https://support.google.com/youtube/contact/yt_api_form. YouTube publishing stays off until a test
passes. Instagram can run in the meantime. Delete the test video in YouTube Studio afterwards.
Personal projects also have a daily API quota; the system tracks it and waits for the reset rather
than failing.

## 2. Instagram (official Instagram API with Instagram Login)

Needs a **Professional** account (Business or Creator). Switch it in the Instagram app: Settings →
Account type and tools.

1. Go to https://developers.facebook.com → My Apps → Create app. Choose the **Business** type (or
   "Other → Business"). Add the **Instagram** product, then pick **API setup with Instagram login**.
2. Under **Roles → Instagram testers**, add your clipping account, then accept the invite in the
   Instagram app (Settings → Website permissions → Apps and websites → Tester invites). In
   Development mode, the app can publish to accounts with a role on it, without App Review.
3. Under **Business login settings**, add the redirect URL `https://localhost:8766/`. Note the
   **Instagram app ID** and **app secret**.
4. Run:
   ```bash
   ./vault.sh connect instagram
   ```
   Enter the app ID (the secret input is hidden) and log in as your **dedicated clipping account**
   (not an alt). After you approve, the browser goes to `https://localhost:8766/?code=...`. The page
   won't load; that's expected. Copy the whole address into Terminal. Then confirm the username it
   shows.
   Alternative: in the app dashboard, choose **Generate token** for the account and run
   `./vault.sh connect instagram --token`.
5. Test it:
   ```bash
   ./vault.sh test instagram
   ```
   This uploads the test card to an unpublished container and checks that Instagram processes it.
   Nothing is posted.

Tokens last 60 days and refresh automatically. Instagram's API doesn't give per-Reel audience
countries, so check the 50% US/UK/CA/AU/NZ rule in the app's Insights.

## 3. Content Rewards

```bash
./vault.sh connect contentrewards
```

The TJR campaign opens in your browser. Log in yourself, then answer the questions in Terminal: did
you join the campaign, and which Instagram and YouTube accounts are connected there. They must match
the ones bound above.

Content Rewards has no public API for clippers, so **submissions are assisted**. When a post goes
live:
- the Mac alerts you (with sound),
- the link is copied to your clipboard,
- the campaign page opens.

Then paste, submit, and click **I submitted it** in the dashboard's Publishing queue. A countdown
shows the 30-minute window. You get a 10-minute warning, and a missed window is recorded. For this
reason, posts are only scheduled inside your **assisted windows** (default 18:00–00:30 IST, setting
`vault.assisted_windows`). The 02:00 and 05:30 slots stay unused unless you add them, or unless
Content Rewards confirms in writing that automated submissions are allowed.

Optional phone alerts: set `vault.ntfy_topic` in config.json to a private random name. Install the
free ntfy app and subscribe to that name.

## 4. Choosing the mode (dashboard → System)

| Mode | What happens |
|---|---|
| **Dry run** (default) | Everything is simulated: schedules, uploads, submissions. Nothing is sent. |
| **Manual approval** | New clips wait in the Clip library. Each one you **Approve** is scheduled into the next IST slot and published to both platforms. You get the submit alert for each post. |
| **Automatic** | Clips scoring 75+ with clean QC are approved for you. Before it can be turned on, it requires: both accounts bound and tested, Content Rewards confirmed, a fresh campaign check, `organizer_confirmed_ai_assist: true` in config.json (after Reach/Content Rewards confirms AI-assisted editing is allowed), and your explicit approval. |

**Pause** stops publishing. **Emergency stop** freezes everything until you release it. Both are in
the dashboard and in Terminal (`./vault.sh pause`, `./vault.sh stop`).

## 5. Ask the organizers (once)

The campaign bans "AI-generated content". This system only edits real TJR footage, but it does use
software to transcribe, select and caption. Before Automatic mode, ask Reach (in their Discord or
support) and record the answer:
- Is AI-assisted clip selection, subtitling and editing of real footage allowed?
- Is cross-posting the same clip to Instagram and YouTube allowed, with each submitted separately?
  (The rules ban "reposts".)
- Are automated (browser) submissions allowed?

Set `organizer_confirmed_ai_assist` to `true` only after a yes.
