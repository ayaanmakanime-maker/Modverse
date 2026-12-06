"""Posting slots in Indian Standard Time (UTC+5:30, no daylight saving)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30), "IST")


def utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ist(ts: str) -> str:
    d = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(IST)
    return d.strftime("%a %d %b, %I:%M %p IST")


def upcoming(slots: list[str], start: datetime, days: int = 14) -> list[datetime]:
    """Slot datetimes (aware, IST) from `start` on, in order. Slots after midnight ("02:00") belong
    to the evening before, but sort naturally by real time."""
    out = []
    d0 = start.astimezone(IST).date()
    for k in range(-1, days + 1):
        day = d0 + timedelta(days=k)
        for s in slots:
            h, m = map(int, s.split(":"))
            t = datetime(day.year, day.month, day.day, h, m, tzinfo=IST)
            if t > start:
                out.append(t)
    return sorted(set(out))


def ist_day(ts: str) -> str:
    """The 'posting day' a UTC timestamp belongs to: slots before 06:00 IST count toward the previous
    evening's batch."""
    d = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).astimezone(IST)
    if d.hour < 6:
        d -= timedelta(days=1)
    return d.date().isoformat()


def assisted_ok(slot: datetime, windows: list[list[str]]) -> bool:
    """True when the slot falls inside a window when you can submit within 30 minutes."""
    t = slot.astimezone(IST)
    mins = t.hour * 60 + t.minute
    for a, b in windows:
        ah, am = map(int, a.split(":")); bh, bm = map(int, b.split(":"))
        s, e = ah * 60 + am, bh * 60 + bm
        if (s <= mins <= e) if s <= e else (mins >= s or mins <= e):
            return True
    return False
