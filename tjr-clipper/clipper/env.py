"""Credentials come from environment variables only.

Set them in your shell or launchd job, or put KEY=VALUE lines in ~/.tjr-vault/env (outside the repo,
readable only by you: chmod 600). That file never overrides a variable you already exported. Values
are never printed or logged; `describe()` reports only whether each one is set.

    YOUTUBE_API_KEY          YouTube Data API v3 key (discovery: uploads, stats, comment timestamps)
    TWITCH_CLIENT_ID         Twitch app client id (Helix discovery with an app access token)
    TWITCH_CLIENT_SECRET     Twitch app client secret
    TWITCH_USER_TOKEN        optional: user token with editor:manage:clips (only if you are an editor
                             of the channel; needed to download clip files through Get Clips Download)
    TWITCH_EDITOR_ID         optional: the Twitch user id that token belongs to
    GOOGLE_DRIVE_API_KEY     Google Drive API key (folders/files shared "anyone with the link")
    GOOGLE_DRIVE_TOKEN       optional instead: OAuth access token for private folders shared with you
"""
from __future__ import annotations

import os
import stat
from pathlib import Path

HOME = Path(os.environ.get("TJR_VAULT_HOME", Path.home() / ".tjr-vault"))
ENV_FILE = HOME / "env"
KNOWN = {
    "YOUTUBE_API_KEY": "YouTube Data API key (discovery)",
    "TWITCH_CLIENT_ID": "Twitch app client id",
    "TWITCH_CLIENT_SECRET": "Twitch app client secret",
    "TWITCH_USER_TOKEN": "Twitch editor token (clip downloads; optional)",
    "TWITCH_EDITOR_ID": "Twitch editor user id (optional)",
    "GOOGLE_DRIVE_API_KEY": "Google Drive API key",
    "GOOGLE_DRIVE_TOKEN": "Google Drive OAuth token (optional)",
}
_loaded = False


class InsecureEnvFile(Exception):
    pass


def load(path: Path | None = None) -> list[str]:
    """Read KEY=VALUE lines into os.environ (existing variables win). Returns the names loaded."""
    global _loaded
    p = Path(path) if path else ENV_FILE
    if not p.exists():
        _loaded = True
        return []
    mode = p.stat().st_mode
    if mode & (stat.S_IRWXG | stat.S_IRWXO):
        raise InsecureEnvFile(f"{p} is readable by other users. Run: chmod 600 {p}")
    names = []
    for line in p.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip().removeprefix("export ").strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v
            names.append(k)
    _loaded = True
    return names


def get(name: str) -> str | None:
    if not _loaded:
        try:
            load()
        except InsecureEnvFile:
            raise
    v = os.environ.get(name)
    return v if v else None


def describe() -> dict:
    """Which credentials are present (never their values)."""
    return {k: {"set": bool(get(k)), "what": what} for k, what in KNOWN.items()}
