# ummalqura-table

Exact conversion between the Saudi Umm al-Qura Hijri calendar and the Gregorian calendar, by table lookup. Pure Python standard library, no dependencies.

It is built for one practical job: reading dates printed on Saudi administrative documents (licences, permits, registrations) such as `1445/09/01 هـ` or `١٤٤٥/٠٩/٠١`, and turning them into Gregorian dates without ever inventing a day.

## Why a table

Umm al-Qura is not an arithmetic calendar. Each month has 29 or 30 days depending on the moon, and the official computation rules changed in 1392, 1420 and 1423 AH. An "average year" formula is off by a day or two in many months. This package ships the start date and length of every month from Muharram 1356 (14 March 1937) to Dhu al-Hijja 1500 (ending 16 November 2077) and does nothing but look them up.

## Install and use

```
pip install .
```

```python
from ummalqura import to_gregorian, from_gregorian

to_gregorian("1445/09/01 هـ")
# Converted(hijri='1445/09/01 هـ', gregorian='2024-03-11', reason=None, basis='1423 rule (KACST)')

to_gregorian("1445-01-30")      # Muharram 1445 has 29 days
# Converted(..., gregorian=None, reason='day 30 in a month of 29 days', ...)

from_gregorian("2024-03-11")    # (1445, 9, 1)
```

Command line:

```
ummalqura 1445/09/01 "١٤٤٥/٠٩/٠١ هـ"
ummalqura --to-hijri 2024-03-11
```

The exit code is 1 if any date was refused.

### What the parser accepts

- `YYYY-MM-DD`, `YYYY/MM/DD`, `YYYY.MM.DD`, one or two digit month and day
- Arabic-Indic (`٠-٩`) and Extended Arabic-Indic (`۰-۹`) digits
- an era marker before or after the date: `هـ`, `ه`, `AH`, `H`

### What is refused (returned with a reason, never guessed)

- text that is not year-month-day (day-first forms such as `01/09/1445` are refused, not reinterpreted)
- a month outside 1..12, or day 0
- day 30 in a 29-day month. Some documents print such a date; it is not rolled over into the next month
- a year outside 1356..1500

Every successful conversion also reports which source defines that month (`basis`).

## How this differs from hijridate

[hijridate](https://pypi.org/project/hijridate/) (formerly hijri-converter) is the established library and uses the same underlying van Gent table. On a random sample of days across the whole range, both libraries give identical results (this is checked in the test suite when `hijridate` is installed). Differences are in scope, not in the calendar:

- **Range**: hijridate covers 1343-1500 AH; this package starts at 1356 AH, where the van Gent data file starts.
- **Parsing**: hijridate takes integers. This package parses printed strings, Arabic-Indic digits and the `هـ` marker.
- **Invalid dates**: hijridate raises an exception; this package returns a result object with the reason, which suits batch processing of messy records.
- **Provenance**: each result says which historical rule or printed table defines the month.
- **Features**: hijridate has much more (month names, formatting, date arithmetic, localisation). If you need those, use hijridate.

## Data and credits

The month-start table comes from the Umm al-Qura data published by **R. H. van Gent** (Utrecht University), <https://webspace.science.uu.nl/~gent0113/islam/ummalqura.htm>. His compilation draws on:

- 1356-1411 AH: the calendar conversion table published in the early 1990s by the Research Institute of **King Fahd University of Petroleum and Minerals (KFUPM)**, Dhahran;
- 1392-1419 AH: the rule then in force (new moon less than 3 hours after Saudi midnight);
- 1420 AH onward: the rules of **King Abdulaziz City for Science and Technology (KACST)**, which computes the official calendar.

One month of the printed KFUPM table (Sha'ban 1364) has 28 days; it is kept as printed. Dates after the current year are projections of the published rules and may differ from later official announcements.

To regenerate the table:

```
curl -o islamcalendar_dat.js https://webspace.science.uu.nl/~gent0113/islam/addfiles/islamcalendar_dat.js
python tools/build_table.py islamcalendar_dat.js
```

## Tests

```
pip install -e ".[test]"
pytest
```

## Licence

MIT for the code. The calendar data remains credited to its authors above.

---

Built by Omran Intelligence (https://omranintelligence.com), Saudi real-estate data.
