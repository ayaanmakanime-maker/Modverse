"""Optional local LLM (Ollama) for a second opinion on highlight ranking.

Free and offline. If Ollama isn't running, the pipeline silently uses the
heuristic scores only. The model only scores TJR's existing words; it never
writes dialogue, and its caption line is rejected unless it passes checks.
"""
from __future__ import annotations

import json
import re
import urllib.request

PROMPT = """You rate short-form clip candidates from a trading educator's video for Instagram Reels.
Score the transcript excerpt below from 0 to 10 on each criterion. Be strict and honest; most excerpts are average.
- hook: would the first sentence stop a scrolling viewer?
- retention: will viewers keep watching to the end?
- entertainment: funny, surprising, emotional or energetic?
- clarity: does it make sense with no other context (no reliance on a chart on screen)?
- shareability: would someone send it to a friend?
Also give "standalone" (true/false) and "summary": one plain factual sentence (max 15 words) starting with "TJR" that describes what he says, with no hype, no profit claims, no quotes.
Reply with JSON only: {{"hook":n,"retention":n,"entertainment":n,"clarity":n,"shareability":n,"standalone":bool,"summary":"..."}}

Excerpt:
\"\"\"{text}\"\"\""""


def available(lcfg: dict) -> bool:
    if not lcfg.get("enabled"):
        return False
    try:
        with urllib.request.urlopen(lcfg["host"] + "/api/tags", timeout=2) as r:
            tags = json.load(r)
        return any(m.get("name", "").startswith(lcfg["model"].split(":")[0]) for m in tags.get("models", []))
    except Exception:
        return False


def rate(text: str, lcfg: dict) -> dict | None:
    body = json.dumps({"model": lcfg["model"], "prompt": PROMPT.format(text=text[:3000]), "stream": False,
                       "format": "json", "options": {"temperature": 0.1}}).encode()
    req = urllib.request.Request(lcfg["host"] + "/api/generate", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            out = json.loads(json.load(r)["response"])
        keys = ["hook", "retention", "entertainment", "clarity", "shareability"]
        if not all(isinstance(out.get(k), (int, float)) for k in keys):
            return None
        s = str(out.get("summary", "")).strip()
        if not s.startswith("TJR") or len(s.split()) > 20 or re.search(r"guarantee|profit|rich|\$|\d+%", s, re.I):
            s = None
        return {**{k: max(0.0, min(10.0, float(out[k]))) for k in keys},
                "standalone": bool(out.get("standalone")), "summary": s}
    except Exception:
        return None


def complete(prompt: str, lcfg: dict) -> str | None:
    """Plain text completion from the local model (used for headline suggestions, which are then
    fact-checked against the transcript before they can be used). None if Ollama isn't available."""
    if not available(lcfg):
        return None
    body = json.dumps({"model": lcfg["model"], "prompt": prompt, "stream": False,
                       "options": {"temperature": 0.4}}).encode()
    req = urllib.request.Request(lcfg["host"] + "/api/generate", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r).get("response")
    except Exception:
        return None
