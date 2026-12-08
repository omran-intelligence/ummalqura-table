"""Regenerate the bundled month-start table from R. H. van Gent's public data file.

    curl -o islamcalendar_dat.js https://webspace.science.uu.nl/~gent0113/islam/addfiles/islamcalendar_dat.js
    python tools/build_table.py islamcalendar_dat.js
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

URL = "https://webspace.science.uu.nl/~gent0113/islam/addfiles/islamcalendar_dat.js"
OUT = Path(__file__).resolve().parent.parent / "src/ummalqura/data/ummalqura-month-starts.json"
FIRST_YEAR, LAST_YEAR = 1356, 1500


def months_from_vangent(js_text: str) -> list[list]:
    """The array `ummalqura_dat` holds the modified chronological Julian day
    number of each month start; index k is lunation k + 16261."""
    m = re.search(r"ummalqura_dat\s*=\s*new Array\(([^)]*)\)", js_text, re.S)
    if not m:
        raise ValueError("array ummalqura_dat not found")
    mcjdn = [int(x) for x in re.findall(r"\d+", m.group(1))]
    out = []
    for k in range(len(mcjdn) - 1):
        iln = k + 16261
        ii = (iln - 1) // 12
        year, month = ii + 1, iln - 12 * ii
        start = dt.date.fromordinal(mcjdn[k] + 2400000 - 1721425)
        out.append([year, month, start.isoformat(), mcjdn[k + 1] - mcjdn[k]])
    if out[0][:2] != [FIRST_YEAR, 1] or out[-1][:2] != [LAST_YEAR, 12]:
        raise ValueError(f"unexpected bounds: {out[0]} .. {out[-1]}")
    for a, b in zip(out, out[1:]):
        if dt.date.fromisoformat(a[2]) + dt.timedelta(days=a[3]) != dt.date.fromisoformat(b[2]):
            raise ValueError(f"gap between {a} and {b}")
        # Sha'ban 1364 has 28 days in the printed KFUPM table; kept as printed.
        if a[3] not in (29, 30) and not (a[0] < 1392 and a[3] == 28):
            raise ValueError(f"month of {a[3]} days: {a}")
    return out


def main(src: str) -> int:
    raw = Path(src).read_bytes()
    months = months_from_vangent(raw.decode("utf-8", errors="replace"))
    doc = {
        "title": "Umm al-Qura calendar: start and length of each month, 1356-1500 AH",
        "source": {
            "author": "R. H. van Gent, Utrecht University",
            "url": URL,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "segments": {
                "1356-1411": "calendar conversion table, KFUPM Research Institute (Dhahran), early 1990s",
                "1392-1419": "rule: new moon less than 3 h after Saudi midnight",
                "1420-1422": "rule: moonset after sunset at Mecca (KACST)",
                "1423-1500": "conjunction before sunset and moonset after sunset at Mecca (KACST)",
            },
        },
        "columns": ["hijri_year", "hijri_month", "gregorian_start", "days"],
        "months": months,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")).replace("],[", "],\n[") + "\n",
                   encoding="utf-8")
    print(f"{len(months)} months written")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
