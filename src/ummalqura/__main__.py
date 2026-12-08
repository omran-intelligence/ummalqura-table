"""Command line: python -m ummalqura 1445/09/01  |  python -m ummalqura --to-hijri 2024-03-11"""
from __future__ import annotations

import argparse
import sys

from .core import from_gregorian, to_gregorian


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ummalqura", description="Umm al-Qura Hijri <-> Gregorian conversion")
    ap.add_argument("dates", nargs="+", help="Hijri dates (or Gregorian ISO dates with --to-hijri)")
    ap.add_argument("--to-hijri", action="store_true", help="convert Gregorian ISO dates to Hijri")
    a = ap.parse_args(argv)
    status = 0
    for x in a.dates:
        if a.to_hijri:
            try:
                r = from_gregorian(x)
            except ValueError:
                r = None
            if r is None:
                print(f"{x}\tn/a (invalid or outside the table)")
                status = 1
            else:
                print(f"{x}\t{r[0]:04d}-{r[1]:02d}-{r[2]:02d}")
        else:
            r = to_gregorian(x)
            if r.gregorian is None:
                print(f"{x}\tn/a ({r.reason})")
                status = 1
            else:
                print(f"{x}\t{r.gregorian}\t[{r.basis}]")
    return status


if __name__ == "__main__":
    sys.exit(main())
