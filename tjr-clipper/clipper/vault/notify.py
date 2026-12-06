"""Notifications: macOS banner (with sound for deadlines), optional free ntfy push to your phone
(set vault.ntfy_topic in config.json; off by default), and the dashboard's event log."""
from __future__ import annotations

import platform
import shutil
import subprocess
import urllib.request

from ..util import log


def send(db, title: str, message: str, *, urgent: bool = False, cfg: dict | None = None, open_url: str | None = None,
         copy: str | None = None) -> None:
    db.event("notify", f"{title}: {message}", level="warn" if urgent else "info")
    log(f"NOTICE {title}: {message}")
    if platform.system() == "Darwin" and shutil.which("osascript"):
        t = title.replace('"', "'"); m = message.replace('"', "'")[:220]
        snd = ' sound name "Glass"' if urgent else ""
        subprocess.run(["osascript", "-e", f'display notification "{m}" with title "TJR Vault" subtitle "{t}"{snd}'],
                       capture_output=True)
        if copy and shutil.which("pbcopy"):
            subprocess.run(["pbcopy"], input=copy.encode(), capture_output=True)
        if open_url and shutil.which("open"):
            subprocess.run(["open", open_url], capture_output=True)
    topic = ((cfg or {}).get("vault") or {}).get("ntfy_topic")
    if topic:
        try:
            req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=message.encode()[:3000],
                                         headers={"Title": f"TJR Vault: {title}"[:200],
                                                  "Priority": "high" if urgent else "default",
                                                  **({"Click": open_url} if open_url else {})})
            urllib.request.urlopen(req, timeout=10)
        except Exception as e:  # a push failure must never stop publishing bookkeeping
            db.event("notify", f"phone push failed: {str(e)[:80]}", level="warn")
