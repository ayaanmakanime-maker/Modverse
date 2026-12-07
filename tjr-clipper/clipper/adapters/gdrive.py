"""Google Drive: footage folders a campaign or creator shared with clippers (Drive API v3).

Discovery: files.list on the folder (videos only, newest first). Media: files.get?alt=media, read by
FFmpeg through the local auth proxy (byte ranges, so only the parts needed are fetched). Works with
GOOGLE_DRIVE_API_KEY for folders shared "anyone with the link", or GOOGLE_DRIVE_TOKEN (OAuth access
token) for folders shared with your Google account. Nothing is bypassed: files Drive won't serve
to you are reported and skipped.
"""
from __future__ import annotations

from .. import env
from .base import AdapterError, Media, NeedsCredentials, SourceItem, http_json

API = "https://www.googleapis.com/drive/v3"


def _auth() -> tuple[dict, dict]:
    tok, key = env.get("GOOGLE_DRIVE_TOKEN"), env.get("GOOGLE_DRIVE_API_KEY")
    if tok:
        return {}, {"Authorization": f"Bearer {tok}"}
    if key:
        return {"key": key}, {}
    raise NeedsCredentials("GOOGLE_DRIVE_API_KEY (or GOOGLE_DRIVE_TOKEN) is not set; see docs/MULTI_PLATFORM.md")


def list_folder(folder_id: str, opener=None, limit: int = 200) -> list[dict]:
    params, headers = _auth()
    out, page = [], None
    while len(out) < limit:
        p = {**params, "q": f"'{folder_id}' in parents and trashed=false and mimeType contains 'video/'",
             "fields": "nextPageToken,files(id,name,mimeType,size,createdTime,modifiedTime,"
                       "videoMediaMetadata(durationMillis,width,height),webViewLink)",
             "orderBy": "createdTime desc", "pageSize": 100, "supportsAllDrives": "true",
             "includeItemsFromAllDrives": "true"}
        if page:
            p["pageToken"] = page
        j, _ = http_json(f"{API}/files", p, headers, opener=opener)
        out += j.get("files") or []
        page = j.get("nextPageToken")
        if not page:
            break
    return out


def discover(campaign: dict, source: dict, ledger=None, limit: int = 50, opener=None) -> list[SourceItem]:
    folder = source["folder_id"]
    if folder not in (campaign["approved_sources"].get("drive_folders") or []):
        raise AdapterError(f"Drive folder {folder} is not in approved_sources.drive_folders for {campaign['id']}")
    items = []
    for f in list_folder(folder, opener, limit):
        meta = f.get("videoMediaMetadata") or {}
        items.append(SourceItem(
            campaign_id=campaign["id"], platform="gdrive", source_key=f"gdrive:{folder}", item_id=f["id"],
            title=f.get("name") or f["id"], url=f.get("webViewLink") or f"https://drive.google.com/file/d/{f['id']}/view",
            published_at=f.get("createdTime"),
            duration=(int(meta["durationMillis"]) / 1000) if meta.get("durationMillis") else None, kind="file",
            media_status="ready", extra={"size": int(f["size"]) if f.get("size") else None, "name": f.get("name")}))
    return items


def media(item: SourceItem) -> Media:
    params, headers = _auth()
    url = f"{API}/files/{item.item_id}?alt=media&supportsAllDrives=true"
    if params.get("key"):
        url += f"&key={params['key']}"
    return Media(kind="stream", url=url, headers=headers,
                 evidence=f"campaign-shared Drive folder {item.source_key.split(':', 1)[1]}")


def probe_access(file_id: str, opener=None) -> dict:
    """Metadata check that Drive will serve this file to these credentials."""
    params, headers = _auth()
    try:
        j, _ = http_json(f"{API}/files/{file_id}", {**params, "fields": "id,name,mimeType,size",
                                                     "supportsAllDrives": "true"}, headers, opener=opener)
    except AdapterError as e:
        raise AdapterError(f"Drive won't serve file {file_id} with these credentials ({e})") from None
    return j
