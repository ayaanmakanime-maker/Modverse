"""One-time account connection wizard (run in Terminal on your Mac).

    ./vault.sh connect youtube --client-secret ~/Downloads/client_secret_XXXX.json
    ./vault.sh connect instagram
    ./vault.sh connect contentrewards

Each step opens the platform's own sign-in page in your browser. You choose the account there (your
Claude login is irrelevant), the wizard shows which channel/account it got (name, handle, picture,
id), and you confirm by typing its handle. The confirmed id is saved; every later upload first
re-reads the live account and stops if it differs. Passwords and one-time codes are only ever typed
into Google/Meta pages, never here.
"""
from __future__ import annotations

import getpass
import http.server
import secrets as pysecrets
import threading
import time
import urllib.parse
import webbrowser
from pathlib import Path

from . import acct, instagram, youtube
from .db import now


def _check_expected(db, platform: str, account: str, live_id) -> None:
    """accounts.json may pin an account to one id; a different login is refused and its token deleted."""
    a = acct.get(platform, account)
    if a is None:
        from . import secrets
        secrets.delete(acct.secret(platform))
        raise SystemExit(f"No {platform} account '{account}' in campaigns/accounts.json. Add it there first; nothing was saved.")
    if a.get("expected_id") and str(a["expected_id"]) != str(live_id):
        from . import secrets
        secrets.delete(acct.secret(platform))
        raise SystemExit(f"accounts.json expects {platform} id {a['expected_id']} for '{account}', but you signed in as "
                         f"{live_id}. The token was deleted; nothing is bound.")


def _confirm(expected: str, what: str) -> bool:
    typed = input(f"\nIs this your clipping {what}? Type its handle/username to confirm (anything else cancels): ").strip()
    norm = lambda s: (s or "").lower().lstrip("@").strip()
    return bool(expected) and norm(typed) == norm(expected)


class _Catcher(http.server.BaseHTTPRequestHandler):
    result: dict = {}

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        _Catcher.result = {k: v[0] for k, v in q.items()}
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"<h3>TJR Vault: you can close this tab and return to Terminal.</h3>")

    def log_message(self, *a):
        pass


def connect_youtube(db, client_secret: str, account: str = acct.DEFAULT) -> dict:
    with acct.use(account):
        return _connect_youtube(db, client_secret, account)


def _connect_youtube(db, client_secret: str, account: str) -> dict:
    client = youtube.save_client(Path(client_secret).expanduser())
    srv = http.server.HTTPServer(("127.0.0.1", 0), _Catcher)
    redirect = f"http://127.0.0.1:{srv.server_port}/"
    verifier, challenge = youtube.pkce()
    state = pysecrets.token_urlsafe(16)
    url = youtube.auth_url(client["client_id"], redirect, challenge, state)
    print("\nOpening Google sign-in. Choose the Google account that OWNS your clipping channel")
    print("(not necessarily the account you use for Claude). If no browser opens, visit:\n" + url)
    webbrowser.open(url)
    _Catcher.result = {}
    t = threading.Thread(target=srv.handle_request, daemon=True)
    t.start(); t.join(timeout=600)
    srv.server_close()
    res = _Catcher.result
    if res.get("state") != state or "code" not in res:
        raise SystemExit(f"Sign-in did not complete ({res.get('error') or 'no answer'}). Nothing was saved.")
    youtube.exchange(client, res["code"], redirect, verifier)
    ch = youtube.channel()
    print(f"\nConnected channel:\n  Name:    {ch['title']}\n  Handle:  {ch['handle']}\n  ID:      {ch['id']}\n"
          f"  Picture: {ch['thumbnail']}")
    if not _confirm(ch["handle"] or ch["title"], "YouTube channel"):
        from . import secrets
        secrets.delete(acct.secret("youtube"))
        raise SystemExit("Not confirmed. The token was deleted; nothing is bound.")
    rec = {"id": ch["id"], "name": ch["title"], "handle": ch["handle"], "picture": ch["thumbnail"],
           "uploads": ch["uploads"], "confirmed_at": now()}
    _check_expected(db, "youtube", account, ch["id"])
    db.set(acct.bound("youtube"), rec)
    db.set(acct.tested("youtube"), None)
    db.event("account", f"YouTube account '{account}' bound to {ch['title']} ({ch['handle']}, {ch['id']})")
    print("\nSaved. Uploads will only ever go to this channel id.")
    return rec


def connect_instagram(db, token_mode: bool = False, account: str = acct.DEFAULT) -> dict:
    with acct.use(account):
        return _connect_instagram(db, token_mode, account)


def _connect_instagram(db, token_mode: bool, account: str) -> dict:
    app = None
    if token_mode:
        print("Paste a long-lived Instagram User access token generated for your clipping account in your Meta app "
              "dashboard (Instagram > API setup with Instagram login > Generate token). Input is hidden.")
        tok = getpass.getpass("Token: ").strip()
        instagram.store(None, tok)
    else:
        app_id = input("Instagram app ID (Meta app dashboard > Instagram > API setup with Instagram login): ").strip()
        app_secret = getpass.getpass("Instagram app secret (hidden): ").strip()
        redirect = input("Redirect URL you registered for the app [https://localhost:8766/]: ").strip() or "https://localhost:8766/"
        state = pysecrets.token_urlsafe(16)
        url = instagram.auth_url(app_id, redirect, state)
        print("\nOpening Instagram sign-in. Log in as your dedicated clipping account (not an alt or personal one).")
        print("After you approve, your browser goes to the redirect URL (the page may not load: that's fine).")
        print("Copy the FULL address from the address bar and paste it here (it contains a one-time code).\n" + url)
        webbrowser.open(url)
        back = input("\nAddress after approving: ").strip()
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(back).query)
        if q.get("state", [""])[0] != state or "code" not in q:
            raise SystemExit("That address has no valid code (or the state didn't match). Nothing was saved.")
        app = {"app_id": app_id, "app_secret": app_secret}
        instagram.exchange(app, q["code"][0], redirect)
    acc = instagram.account()
    print(f"\nConnected Instagram account:\n  Username: @{acc['username']}\n  Name:     {acc.get('name')}\n"
          f"  Type:     {acc['account_type']}\n  ID:       {acc['id']}\n  Picture:  {acc.get('picture')}")
    if acc.get("account_type") not in ("BUSINESS", "MEDIA_CREATOR", "CREATOR"):
        print("  Note: publishing through the API needs a Professional (Business or Creator) account.")
    try:
        lim = instagram.publishing_limit(acc["id"])
        print(f"  Publishing permission: OK ({lim.get('used')}/{lim.get('total')} API posts used in the last 24 h)")
    except Exception as e:
        print(f"  Publishing permission: NOT confirmed ({str(e)[:120]})")
    if not _confirm(acc["username"], "Instagram account"):
        from . import secrets
        secrets.delete(acct.secret("instagram"))
        raise SystemExit("Not confirmed. The token was deleted; nothing is bound.")
    rec = {"id": acc["id"], "name": acc["username"], "handle": "@" + acc["username"], "picture": acc.get("picture"),
           "account_type": acc["account_type"], "confirmed_at": now()}
    _check_expected(db, "instagram", account, acc["id"])
    db.set(acct.bound("instagram"), rec)
    db.set(acct.tested("instagram"), None)
    db.event("account", f"Instagram account '{account}' bound to @{acc['username']} ({acc['id']})")
    print("\nSaved. Reels will only ever go to this account id.")
    return rec


def connect_contentrewards(db, campaign_url: str, campaign_id: str = "tjr", name: str = "TJR") -> dict:
    """Content Rewards has no public API for clippers, so this is a guided check: you log in
    yourself and confirm what you see; the answers are stored and shown on the dashboard.
    Run it once per campaign (--campaign ID); it checks every account that campaign posts to."""
    routed = [(a, db.get(acct.bound(a["platform"], a["key"])) or {})
              for pf in acct.PLATFORMS for a in acct.for_campaign(pf, campaign_id)]
    print(f"Opening the {name} campaign on Content Rewards. Log in with your own account in the browser.\n" + campaign_url)
    webbrowser.open(campaign_url)
    time.sleep(1)
    print("\nAnswer from what you see on Content Rewards:")
    joined = input(f"  Have you joined the {name} campaign? [y/N] ").strip().lower() == "y"
    seen, problems = {}, []
    norm = lambda s: (s or "").lower().lstrip("@").strip()
    for a, b in routed:
        label = f"{a['platform']} account '{a['key']}'"
        got = input(f"  {label} connected there (bound here: {b.get('handle') or 'none'}): ").strip()
        seen[f"{a['platform']}:{a['key']}"] = got
        if b and norm(got) != norm(b.get("handle")):
            problems.append(f"{label} on Content Rewards differs from the bound one")
    status = input("  Campaign status shown (e.g. active / budget left): ").strip()
    if not joined:
        problems.insert(0, "not joined to the campaign")
    rec = {"campaign_url": campaign_url, "campaign_id": campaign_url.rstrip("/").split("/")[-1], "joined": joined,
           "accounts": seen, "instagram": seen.get("instagram:default"), "youtube": seen.get("youtube:default"),
           "status_seen": status, "confirmed_at": now(), "problems": problems, "campaign": campaign_id}
    key = acct.cr_setting(campaign_id)
    if problems:
        db.set(key, None)
        db.event("account", f"Content Rewards check failed for {campaign_id}: " + "; ".join(problems), level="warn")
        raise SystemExit("Not saved: " + "; ".join(problems))
    db.set(key, rec)
    db.event("account", f"Content Rewards confirmed for campaign {campaign_id} ({rec['campaign_id']})")
    print("Saved. Submissions are assisted: when a post goes live you get an alert, the link is copied and the "
          "campaign page opens; you paste and submit, then mark it submitted on the dashboard.")
    return rec
