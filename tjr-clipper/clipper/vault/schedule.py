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


# ------------------------------------------------------------------ audience-time slots (DST-aware)

def audience_slots(spec: list[dict], start: datetime, days: int = 14, windows: list[list[str]] | None = None,
                   min_gap_minutes: int = 40) -> list[datetime]:
    """Posting times chosen in the audience's own clock, e.g.
        [{"zone": "America/New_York", "times": ["08:30", "12:00", "13:30"]},
         {"zone": "Europe/London",    "times": ["13:00", "18:00"]}]
    Each local time is converted for its own date, so the IST slot moves by an hour when the US or UK
    changes clocks (US and UK switch on different weekends; both are handled). Slots outside your
    `windows` (IST, when you can submit within the deadline) are dropped, and slots closer than
    `min_gap_minutes` to an earlier one are merged. Returned as aware IST datetimes after `start`."""
    from zoneinfo import ZoneInfo
    out = []
    d0 = start.astimezone(IST).date()
    for k in range(-1, days + 1):
        day = d0 + timedelta(days=k)
        for entry in spec:
            z = ZoneInfo(entry["zone"])
            for s in entry["times"]:
                h, m = map(int, s.split(":"))
                t = datetime(day.year, day.month, day.day, h, m, tzinfo=z).astimezone(IST)
                if t > start and (not windows or assisted_ok(t, windows)):
                    out.append(t)
    keep: list[datetime] = []
    for t in sorted(set(out)):
        if not keep or (t - keep[-1]).total_seconds() >= min_gap_minutes * 60:
            keep.append(t)
    return keep


def slots_for(v: dict, start: datetime, windows: list[list[str]] | None, days: int = 14) -> list[datetime]:
    """The vault's posting slots: audience mode (US/UK local hours, DST-aware) or fixed IST slots."""
    if v.get("slot_mode", "ist") == "audience" and v.get("audience_slots"):
        return audience_slots(v["audience_slots"], start, days, windows, int(v.get("min_gap_minutes", 40)))
    fixed = upcoming(v.get("slots", ["18:30", "21:00", "23:30", "02:00", "05:30"]), start, days)
    return [s for s in fixed if not windows or assisted_ok(s, windows)]
