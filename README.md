# ummalqura-table

Convert dates between the Saudi Umm al-Qura Hijri calendar and the Gregorian calendar, by looking them up in the published month-start table. It reads dates as they are printed on Saudi licences, permits and registrations (`1445/09/01 هـ`, `١٤٤٥/٠٩/٠١`) and refuses a date it cannot convert instead of guessing. Pure Python, no dependencies, MIT.

```
pip install "git+https://github.com/omran-intelligence/ummalqura-table"
```

```python
from ummalqura import to_gregorian
to_gregorian("١٤٤٥/٠٩/٠١ هـ").gregorian
# '2024-03-11'
```

Range: 1 Muharram 1356 (14 March 1937) to the end of Dhu al-Hijja 1500 (16 November 2077).

## Why a table

Umm al-Qura is not an arithmetic calendar. Each month has 29 or 30 days depending on the moon (one printed month has 28, see Data and credits), and the official computation rules changed in 1392, 1420 and 1423 AH. The arithmetic (tabular) Islamic calendar is a fixed 30-year cycle of month lengths, and it differs from Umm al-Qura by up to two days, in either direction.

One example: 1 Safar 1446 is 5 August 2024 in Umm al-Qura. The tabular calendar gives 6 August or 7 August, depending on which epoch (15 or 16 July 622, Julian) the implementation uses. Over the 51,383 days in this table, with the most common leap-year scheme (year 16 of the cycle is leap), the tabular calendar returns a different Gregorian date for 20,798 of them with the first epoch and 33,741 with the second. Both counts are computed in `tests/test_ummalqura.py`.

A one-day error on a licence expiry date can put it on the wrong side of a deadline. This package ships the start date and length of every Umm al-Qura month and does nothing but look them up.

## Usage

```python
from ummalqura import to_gregorian, from_gregorian, month_length

to_gregorian("1445/09/01 هـ")
# Converted(hijri='1445/09/01 هـ', gregorian='2024-03-11', reason=None, basis='1423 rule (KACST)')

to_gregorian("1445-01-30")
# Converted(hijri='1445-01-30', gregorian=None, reason='day 30 in a month of 29 days', basis='1423 rule (KACST)')

to_gregorian("01/09/1445")
# Converted(hijri='01/09/1445', gregorian=None, reason='unreadable form (year-month-day expected)', basis=None)

from_gregorian("2024-03-11")
# (1445, 9, 1)

month_length(1445, 1)
# 29
```

`to_gregorian` never raises on bad input: it returns a `Converted` with `gregorian=None` and a `reason`, so you can run it over a column of messy records and filter afterwards. `basis` names the source that defines that month (see Data and credits).

Command line:

```
$ ummalqura 1445/09/01 "١٤٤٥/٠٩/٠١ هـ" 1445-01-30
1445/09/01	2024-03-11	[1423 rule (KACST)]
١٤٤٥/٠٩/٠١ هـ	2024-03-11	[1423 rule (KACST)]
1445-01-30	n/a (day 30 in a month of 29 days)

$ ummalqura --to-hijri 2024-03-11
2024-03-11	1445-09-01
```

Output is tab-separated. The exit code is 1 if any date was refused.

### What the parser accepts

- `YYYY-MM-DD`, `YYYY/MM/DD`, `YYYY.MM.DD`, with one or two digit month and day
- Arabic-Indic (`٠-٩`) and Extended Arabic-Indic (`۰-۹`) digits
- an era marker before or after the date: `هـ`, `ه`, `AH`, `H`

### What it refuses (with a reason, never guessed)

- text that is not year-month-day. Day-first forms such as `01/09/1445` are refused, not reinterpreted
- a month outside 1..12, or day 0
- day 30 in a 29-day month. Some documents print such a date; it is not rolled over into the next month
- a year outside 1356..1500

## Limits

- The table starts at 1356 AH. Earlier dates are refused.
- Months after the current year are projections of the published KACST rule and may differ from later official announcements.
- `from_gregorian` takes a `datetime.date`, a `datetime.datetime` or pandas `Timestamp` (the time is ignored), or an ISO date string. Strings go through Python's `date.fromisoformat`, so `YYYY-MM-DD` always works and Python 3.11+ also accepts forms such as `20240311`. It returns `None` outside the table and raises `ValueError` on a string it cannot read (the command line prints `n/a` instead).

## How this differs from hijridate

[hijridate](https://pypi.org/project/hijridate/) (formerly hijri-converter) is the established library and uses the same van Gent table. For every one of the 51,383 days in the range, both libraries return the same Hijri date; the test suite checks this when `hijridate` is installed. The differences are in scope:

- **Range**: hijridate covers 1343-1500 AH; this package starts at 1356 AH, where the van Gent data file starts.
- **Parsing**: hijridate takes integers. This package parses printed strings, Arabic-Indic digits and the `هـ` marker.
- **Invalid dates**: hijridate raises an exception; this package returns a result with the reason.
- **Provenance**: each result says which historical rule or printed table defines the month.
- **Features**: hijridate has month names, formatting, date arithmetic and localisation. If you need those, use hijridate.

## Data and credits

The month-start table (`src/ummalqura/data/ummalqura-month-starts.json`, 1,740 months) comes from the Umm al-Qura data published by **R. H. van Gent** (Utrecht University), <https://webspace.science.uu.nl/~gent0113/islam/ummalqura.htm>. His compilation draws on:

- 1356-1411 AH: the calendar conversion table published in the early 1990s by the Research Institute of **King Fahd University of Petroleum and Minerals (KFUPM)**, Dhahran;
- 1392-1419 AH: the rule then in force (new moon less than 3 hours after Saudi midnight);
- 1420 AH onward: the rules of **King Abdulaziz City for Science and Technology (KACST)**, which computes the official calendar.

One month of the printed KFUPM table (Sha'ban 1364) has 28 days; it is kept as printed.

To regenerate the table:

```
curl -o islamcalendar_dat.js https://webspace.science.uu.nl/~gent0113/islam/addfiles/islamcalendar_dat.js
python tools/build_table.py islamcalendar_dat.js
```

## Tests

```
git clone https://github.com/omran-intelligence/ummalqura-table
cd ummalqura-table
pip install -e ".[test]"
pytest
```

The suite converts every day of the range both ways and checks it against hijridate.

## Licence

MIT for the code. The calendar data remains credited to its authors above.

---

Maintained by [Omran Intelligence](https://omranintelligence.com), Saudi real-estate data. We wrote it to date licences and permits without inventing a day, the same rule we apply to the figures we publish: [how we source and date them](https://omranintelligence.com/insights/methodology/).
