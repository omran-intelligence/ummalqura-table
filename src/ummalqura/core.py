"""Umm al-Qura conversion by table lookup, never by arithmetic approximation.

The Saudi civil calendar (Umm al-Qura) follows no arithmetic rule: each month
has 29 or 30 days depending on the moon, and the computation rules changed in
1392, 1420 and 1423 AH. The table bundled with this package gives the
Gregorian start and length of every month from Muharram 1356 (14 March 1937)
to Dhu al-Hijja 1500 (ending 16 November 2077), as published by
R. H. van Gent (Utrecht University).
"""
from __future__ import annotations

import bisect
import datetime as dt
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources

FIRST_YEAR, LAST_YEAR = 1356, 1500

# Arabic-Indic and Extended Arabic-Indic (Persian) digits -> ASCII
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
# Era markers accepted before or after the date: "هـ", "ه", "AH", "H"
_ERA = re.compile(r"^\s*(?:هـ|ه|A\.?H\.?|H)\s*|\s*(?:هـ|ه|A\.?H\.?|H)\.?\s*$", re.I)
_DATE = re.compile(r"^\s*(\d{4})\s*[-/.]\s*(\d{1,2})\s*[-/.]\s*(\d{1,2})\s*$")


@lru_cache(maxsize=1)
def _table():
    raw = resources.files("ummalqura").joinpath("data/ummalqura-month-starts.json").read_text("utf-8")
    months = json.loads(raw)["months"]
    by_ym = {(y, m): (dt.date.fromisoformat(s), n) for y, m, s, n in months}
    starts = [dt.date.fromisoformat(s) for _, _, s, _ in months]
    keys = [(y, m) for y, m, _, _ in months]
    return by_ym, starts, keys


def basis_of(year: int) -> str:
    """Which source defines the month starts of a Hijri year."""
    if year <= 1391:
        return "KFUPM printed table"
    if year <= 1411:
        return "KFUPM printed table (1392 rule era)"
    if year <= 1419:
        return "1392 rule"
    if year <= 1422:
        return "1420 rule (KACST)"
    return "1423 rule (KACST)"


@dataclass(frozen=True)
class Converted:
    hijri: str | None
    gregorian: str | None   # ISO date, or None when refused
    reason: str | None      # why the date was refused, None when converted
    basis: str | None       # source of the month start


def parse(text) -> tuple[int, int, int]:
    """(year, month, day) of a printed Hijri date, or ValueError with the reason.

    Accepts 'YYYY-MM-DD', 'YYYY/MM/DD', 'YYYY.MM.DD', Arabic-Indic digits and
    an era marker such as 'هـ' or 'AH'.
    """
    if text is None:
        raise ValueError("missing date")
    s = str(text).translate(_DIGITS)
    s = _ERA.sub("", s)
    m = _DATE.match(s)
    if not m:
        raise ValueError("unreadable form (year-month-day expected)")
    y, mo, d = (int(g) for g in m.groups())
    if not 1 <= mo <= 12:
        raise ValueError("month outside 1..12")
    if d < 1:
        raise ValueError("day zero")
    return y, mo, d


def month_length(year: int, month: int) -> int | None:
    got = _table()[0].get((year, month))
    return got[1] if got else None


def to_gregorian(text) -> Converted:
    """Convert a Hijri date. Invalid dates are refused, never rolled over."""
    try:
        y, mo, d = parse(text)
    except ValueError as e:
        return Converted(None if text is None else str(text), None, str(e), None)
    got = _table()[0].get((y, mo))
    if got is None:
        return Converted(str(text), None, f"year outside the table ({FIRST_YEAR}-{LAST_YEAR})", None)
    start, days = got
    if d > days:
        return Converted(str(text), None, f"day {d} in a month of {days} days", basis_of(y))
    return Converted(str(text), (start + dt.timedelta(days=d - 1)).isoformat(), None, basis_of(y))


def from_gregorian(day: dt.date | str) -> tuple[int, int, int] | None:
    """Umm al-Qura (year, month, day) of a Gregorian date, None outside the table.

    A datetime (or a pandas Timestamp) is reduced to its date; the time is ignored."""
    if isinstance(day, str):
        day = dt.date.fromisoformat(day)
    elif isinstance(day, dt.datetime):
        day = day.date()
    by_ym, starts, keys = _table()
    i = bisect.bisect_right(starts, day) - 1
    if i < 0:
        return None
    start, n = by_ym[keys[i]]
    if day >= start + dt.timedelta(days=n):
        return None
    return keys[i][0], keys[i][1], (day - start).days + 1
