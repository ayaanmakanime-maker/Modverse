"""Disk housekeeping inside the clips folder only. Never touches anything outside it, never deletes
a clip that is queued, scheduled or still uploading, and keeps captions, reports and metadata."""
from __future__ import annotations

import shutil
import time
from pathlib import Path


def _size(p: Path) -> int:
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())


def usage(root: Path) -> dict:
    du = shutil.disk_usage(root)
    parts = {d: round(_size(root / d) / 1e9, 2) for d in ("finished_clips", "daily", "work", "tmp", "source", "thumbnails")
             if (root / d).exists()}
    return {"free_gb": round(du.free / 1e9, 1), "total_gb": round(du.total / 1e9, 1), "folders_gb": parts,
            "clips_gb": round(sum(parts.values()), 2)}


def protected(db) -> set[str]:
    rows = db.q("""SELECT DISTINCT c.file FROM clips c LEFT JOIN posts p ON p.clip_id=c.id
                   WHERE c.status IN ('pending_review','approved','scheduled')
                      OR p.state IN ('scheduled','uploading','processing','held')""")
    return {str(Path(r["file"]).resolve()) for r in rows}


def cleanup(root: Path, db, cfg: dict, dry: bool = False) -> dict:
    r = (cfg.get("vault") or {}).get("retention") or {}
    keep_days = float(r.get("keep_published_days", 30))
    temp_days = float(r.get("temp_days", 2))
    keep = protected(db)
    root = root.resolve()
    removed, freed = [], 0
    now = time.time()

    def rm(p: Path):
        nonlocal freed
        p = p.resolve()
        if root not in p.parents or str(p) in keep:
            return
        size = _size(p)
        if not dry:
            shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink(missing_ok=True)
        removed.append(str(p.relative_to(root))); freed += size

    for d in ("tmp", "work", "source"):
        for p in (root / d).glob("*") if (root / d).exists() else []:
            if now - p.stat().st_mtime > temp_days * 86400:
                rm(p)
    published = {str(Path(x["file"]).resolve()) for x in db.q("SELECT file FROM clips WHERE status IN ('published','rejected','archived')")}
    for d in ("finished_clips", "daily"):
        for p in (root / d).rglob("*.mp4") if (root / d).exists() else []:
            old = now - p.stat().st_mtime > keep_days * 86400
            if old and (str(p.resolve()) in published or d == "finished_clips"):
                rm(p)
    max_gb = r.get("max_clips_gb")
    if max_gb and usage(root)["clips_gb"] > max_gb:
        for p in sorted((root / "finished_clips").glob("*.mp4"), key=lambda p: p.stat().st_mtime):
            if usage(root)["clips_gb"] <= max_gb:
                break
            rm(p)
    if not dry and removed:
        db.event("storage", f"Freed {freed / 1e9:.2f} GB ({len(removed)} files)")
    return {"removed": removed, "freed_gb": round(freed / 1e9, 2), "dry_run": dry}
