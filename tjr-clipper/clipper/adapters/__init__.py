"""Source adapters: discover new footage per campaign source and resolve authorised media."""
from __future__ import annotations

from . import direct, gdrive, kick, library, twitch, youtube
from .base import AdapterError, Ledger, Media, NeedsCredentials, SourceItem

DISCOVER = {"kick": kick.discover, "youtube": youtube.discover, "twitch": twitch.discover,
            "gdrive": gdrive.discover, "direct": direct.discover, "library": library.discover}


def discover(campaign: dict, source: dict, ledger: Ledger | None = None, limit: int = 20) -> list[SourceItem]:
    return DISCOVER[source["platform"]](campaign, source, ledger=ledger, limit=limit)


def resolve_media(campaign: dict, item: SourceItem, library_items: list[SourceItem]) -> tuple[Media | None, str]:
    """(media, explanation). None when no authorised media exists for this item."""
    p = item.platform
    if p == "kick":
        return kick.media(item), "existing Kick acquisition"
    if p == "gdrive":
        return gdrive.media(item), "campaign Drive folder"
    if p == "direct":
        return direct.media(item), "campaign-approved URL"
    if p == "library":
        return library.media(item), "campaign footage library"
    if p == "twitch" and item.kind == "clip":
        try:
            return twitch.clip_media(item), "Twitch Get Clips Download"
        except NeedsCredentials as e:
            return None, str(e)
    if p == "youtube" and item.extra.get("media") == "existing_downloader":
        return Media(kind="downloader", url=item.url, evidence="campaign lists this channel; your existing downloader"), \
            "existing downloader (enabled for this source in the campaign file)"
    if p in ("youtube", "twitch"):
        vid = item.item_id
        m = library.find_match(library_items, p, vid, item.title)
        if m:
            med, why = resolve_media(campaign, m, [])
            if med:
                med.evidence = f"authorised copy of {p} {vid}: {med.evidence}"
            return med, f"matched campaign footage for {p} {vid}"
        return None, (f"no authorised file for this {p} video: add it to the campaign's footage library or Drive "
                      f"folder (name it with the id {vid}, or list it in a manifest)")
    return None, "no media resolver for this source"


__all__ = ["AdapterError", "Ledger", "Media", "NeedsCredentials", "SourceItem", "discover", "resolve_media"]
