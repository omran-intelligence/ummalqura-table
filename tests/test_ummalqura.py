import datetime as dt
import math

import pytest

from ummalqura import from_gregorian, month_length, parse, to_gregorian
from ummalqura.__main__ import main


@pytest.mark.parametrize("text,iso", [
    ("1445-09-01", "2024-03-11"),
    ("1445/09/01 هـ", "2024-03-11"),
    ("١٤٤٥/٠٩/٠١ هـ", "2024-03-11"),
    ("1445/9/1 AH", "2024-03-11"),
    ("1356-01-01", "1937-03-14"),
])
def test_known_dates(text, iso):
    assert to_gregorian(text).gregorian == iso


@pytest.mark.parametrize("text", [None, "", "1445-13-01", "1445-09-00", "abc", "1355-12-01", "1501-01-01",
                                  "01/09/1445"])
def test_refused(text):
    r = to_gregorian(text)
    assert r.gregorian is None and r.reason


def test_day_30_in_29_day_month_refused_not_rolled():
    for y in range(1440, 1450):
        for m in range(1, 13):
            if month_length(y, m) == 29:
                r = to_gregorian(f"{y}-{m:02d}-30")
                assert r.gregorian is None and "29" in r.reason
                return
    pytest.fail("no 29-day month found")


def test_round_trip_every_day():
    d, end = dt.date(1937, 3, 14), dt.date(2077, 11, 16)
    while d <= end:
        y, m, day = from_gregorian(d)
        assert to_gregorian(f"{y}-{m:02d}-{day:02d}").gregorian == d.isoformat()
        d += dt.timedelta(days=1)


def test_outside_table():
    assert from_gregorian("1937-03-13") is None
    assert from_gregorian("2077-11-17") is None


def test_datetime_is_reduced_to_its_date():
    assert from_gregorian(dt.datetime(2024, 3, 11, 23, 59)) == (1445, 9, 1)


def test_parse():
    assert parse("1445/09/01 هـ") == (1445, 9, 1)


def test_cli(capsys):
    assert main(["1445/09/01"]) == 0
    assert "2024-03-11" in capsys.readouterr().out
    assert main(["1445-01-30"]) == 1
    assert main(["--to-hijri", "2024-03-11"]) == 0
    assert "1445-09-01" in capsys.readouterr().out


def test_cross_check_hijridate_every_day():
    hijridate = pytest.importorskip("hijridate")
    d, end, n = dt.date(1937, 3, 14), dt.date(2077, 11, 16), 0
    while d <= end:
        h = hijridate.Gregorian(d.year, d.month, d.day).to_hijri()
        assert from_gregorian(d) == (h.year, h.month, h.day)
        d += dt.timedelta(days=1)
        n += 1
    assert n == 51383


def _tabular(y, m, d, epoch_jdn):
    """Arithmetic (tabular) Islamic calendar, 30-year cycle with leap years
    2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29. epoch_jdn is 1948439 (15 July 622, Julian)
    or 1948440 (16 July 622, Julian): implementations differ on which one to use."""
    jdn = d + math.ceil(29.5 * (m - 1)) + (y - 1) * 354 + (3 + 11 * y) // 30 + epoch_jdn - 1
    return dt.date.fromordinal(jdn - 1721425)


def test_arithmetic_calendar_differs_from_umm_al_qura():
    # The figures quoted in the README "Why a table" section.
    assert to_gregorian("1446-02-01").gregorian == "2024-08-05"
    assert _tabular(1446, 2, 1, 1948439) == dt.date(2024, 8, 6)
    assert _tabular(1446, 2, 1, 1948440) == dt.date(2024, 8, 7)
    for epoch, expected in ((1948439, 20798), (1948440, 33741)):
        d, end, wrong, worst = dt.date(1937, 3, 14), dt.date(2077, 11, 16), 0, 0
        while d <= end:
            t = _tabular(*from_gregorian(d), epoch)
            if t != d:
                wrong += 1
                worst = max(worst, abs((t - d).days))
            d += dt.timedelta(days=1)
        assert wrong == expected
        assert worst == 2
