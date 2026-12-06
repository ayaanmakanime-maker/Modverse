"""Credential storage. macOS: the login Keychain (via /usr/bin/security). Elsewhere: a 0600 JSON file
in ~/.tjr-vault/ (for tests and Linux). Tokens are never printed, logged, committed or sent anywhere
except to the platform that issued them."""
from __future__ import annotations

import json
import os
import platform
import subprocess
from pathlib import Path

SERVICE = "TJR Vault"
FILE = Path(os.environ.get("TJR_VAULT_HOME", Path.home() / ".tjr-vault")) / "secrets.json"


def _mac() -> bool:
    return platform.system() == "Darwin" and Path("/usr/bin/security").exists() and not os.environ.get("TJR_VAULT_FILE_SECRETS")


def put(name: str, value: dict | str) -> None:
    data = json.dumps(value) if not isinstance(value, str) else value
    if _mac():
        subprocess.run(["/usr/bin/security", "add-generic-password", "-U", "-s", SERVICE, "-a", name, "-w", data],
                       check=True, capture_output=True)
        return
    FILE.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(FILE.parent, 0o700)
    store = json.loads(FILE.read_text()) if FILE.exists() else {}
    store[name] = data
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(store))
    os.chmod(tmp, 0o600)
    tmp.replace(FILE)


def get(name: str, as_json: bool = True):
    if _mac():
        r = subprocess.run(["/usr/bin/security", "find-generic-password", "-s", SERVICE, "-a", name, "-w"],
                           capture_output=True, text=True)
        raw = r.stdout.strip() if r.returncode == 0 else None
    else:
        raw = json.loads(FILE.read_text()).get(name) if FILE.exists() else None
    if raw is None:
        return None
    if not as_json:
        return raw
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def delete(name: str) -> None:
    if _mac():
        subprocess.run(["/usr/bin/security", "delete-generic-password", "-s", SERVICE, "-a", name], capture_output=True)
        return
    if FILE.exists():
        store = json.loads(FILE.read_text())
        store.pop(name, None)
        FILE.write_text(json.dumps(store))
