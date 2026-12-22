"""One reading of dates and life events for every script (rodovid-agent).

Records, memoirs and people write one date in many ways: «25 февраля 1930 г.»,
«25/II 1930», «25.02.1930», «8 лютого 1930 року», «близько 1993», «між 1930 і
1933». parse() turns such a text into one value, so that the comparison of two
readings, the family report and the GEDCOM file do not each read dates their
own way. A text it does not understand gives None: nothing is made up.

Only the Python standard library is used.
"""
from __future__ import annotations

import calendar
import re
from typing import NamedTuple, Optional, Tuple

MONTH_FORMS = [
    # Russian nominative and genitive, Ukrainian nominative and genitive, old «генварь»
    ("январь", "января", "генварь", "генваря", "січень", "січня"),
    ("февраль", "февраля", "лютий", "лютого"),
    ("март", "марта", "березень", "березня"),
    ("апрель", "апреля", "квітень", "квітня"),
    ("май", "мая", "майя", "травень", "травня"),
    ("июнь", "июня", "червень", "червня"),
    ("июль", "июля", "липень", "липня"),
    ("август", "августа", "серпень", "серпня"),
    ("сентябрь", "сентября", "вересень", "вересня"),
    ("октябрь", "октября", "жовтень", "жовтня"),
    ("ноябрь", "ноября", "листопад", "листопада"),
    ("декабрь", "декабря", "грудень", "грудня"),
]
MONTH_ABBR = [("янв", "генв", "січ"), ("фев", "лют"), ("мар", "бер"), ("апр", "квіт"),
              ("мая", "трав"), ("июн", "черв"), ("июл", "лип"), ("авг", "серп"),
              ("сен", "сент", "вер"), ("окт", "жовт"), ("ноя", "нояб", "лис", "листоп"),
              ("дек", "груд")]

# what an event is called in a ledger row; «засуджений до розстрілу» is not a death
BIRTH = r"народж|народи(?:вс|вш|лас|лос|лис)|рожд|роди(?:лс|лас|вш)|хрещ|крещ|birth|born|bapt"
DEATH = (r"смерт|помер|похов|умер|(?<!до )(?<!вирок: )(?<!вирок — )розстріл|(?<!к )(?<!приговор: )расстрел|загину|загибел|"
         r"погиб|вбит|убит|страчен|death|died|burial|killed|executed")

_FOLD = str.maketrans({"ё": "е", "є": "е", "ѣ": "е", "і": "и", "ї": "и", "ѵ": "и", "ъ": "", "ь": "", "’": "'"})
_ROMAN = {r: n for n, r in enumerate("i ii iii iv v vi vii viii ix x xi xii".split(), start=1)}
# Cyrillic letters typed for the Roman figures: «ІІ», «Х»
_ROMAN_LETTERS = str.maketrans({"і": "i", "х": "x", "ⅰ": "i", "ⅴ": "v", "ⅹ": "x"})


def _fold(text) -> str:
    return " ".join(str(text or "").lower().translate(_FOLD).split())


_MONTH = {_fold(f): n for n, forms in enumerate(MONTH_FORMS, start=1) for f in forms}
_MONTH_SHORT = {_fold(f): n for n, forms in enumerate(MONTH_ABBR, start=1) for f in forms}


def _month(word) -> Optional[int]:
    """1–12 from «февраля», «лют.», «II», «02»."""
    w = str(word).lower().strip(". ")
    if w.isdigit():
        return int(w) if 1 <= int(w) <= 12 else None
    if w.translate(_ROMAN_LETTERS) in _ROMAN:
        return _ROMAN[w.translate(_ROMAN_LETTERS)]
    f = _fold(w)
    return _MONTH.get(f) or _MONTH_SHORT.get(f)


Day = Tuple[int, int, int]           # year, month or 0, day or 0


class RecordDate(NamedTuple):
    kind: str                        # "" exact, "ABT", "BEF", "AFT", "BET"
    first: Day
    last: Optional[Day] = None       # only for BET


_YEAR_WORD = r"(?:\s*(?:р|рр|року|рік|роках|роки|г|гг|год|года|годъ|году|годах|році)\.?)?"
_DAY = r"(\d{1,2})(?:\s*-?\s*(?:го|е|й|ого))?"
_SEP = r"[\s./\-–—]+"


def _valid(y, m=0, d=0) -> Optional[Day]:
    if not 1000 <= y <= 2100 or not 0 <= m <= 12 or (d and not m):
        return None
    if d and not (1 <= d <= calendar.monthrange(y, m)[1] or ((m, d) == (2, 29) and y % 4 == 0)):   # 29.02.1900, old style
        return None
    return y, m, d


def one_day(text) -> Optional[Day]:
    """(year, month, day) of one plain date; month and day are 0 when not written."""
    t = " ".join(str(text or "").lower().replace(",", " ").split()).strip()
    t = re.sub(r"^(?:у|в)\s+(?=\S+\s+\d{4}|\d{4})", "", t)
    t = re.sub(rf"(?<=\d{{4}}){_YEAR_WORD}$", "", t).strip(" .")
    m = re.fullmatch(r"(\d{4})(?:-(\d\d)(?:-(\d\d))?)?", t)
    if m:
        return _valid(*(int(x or 0) for x in m.groups()))
    # «25/II февраля 1930»: the month twice, both must say the same
    m = re.fullmatch(rf"{_DAY}{_SEP}(\w+)\.?(?:{_SEP}([^\W\d]+)\.?)?{_SEP}(\d{{4}})", t)
    if m:
        months = [_month(x) for x in m.group(2, 3) if x]
        return _valid(int(m.group(4)), months[0], int(m.group(1))) if None not in months and len(set(months)) == 1 else None
    m = re.fullmatch(rf"([^\W\d]+)\.?\s+{_DAY}{_SEP}(\d{{4}})", t)             # «Марта 14, 1888»
    if m and _month(m.group(1)):
        return _valid(int(m.group(3)), _month(m.group(1)), int(m.group(2)))
    m = re.fullmatch(rf"(\w+)\.?{_SEP}(\d{{4}})", t)
    if m and _month(m.group(1)):
        return _valid(int(m.group(2)), _month(m.group(1)))
    return None


# longer words first: «близько» must not be read as «бл» + «изько»
_KINDS = ((r"приблизно|приблизительно|прибл\.?|близько|бл\.|бл|біля|около|ок\.|≈|~|abt\.?|about", "ABT"),
          (r"не пізніше|раніше|перед|до|раньше|before", "BEF"),
          (r"не раніше|пізніше|після|по|после|позже|after", "AFT"))
_JOIN = r"\s*(?:-|–|—|/|\s(?:або|чи|или|і|й|та|и|по|до)\s)\s*"


def parse(text) -> Optional[RecordDate]:
    """The date a text says, or None when it is not (only) a date."""
    t = " ".join(str(text or "").replace("\u00a0", " ").split())
    low = t.lower()
    day = one_day(low)
    if day:
        return RecordDate("", day)
    for words, kind in _KINDS:
        m = re.fullmatch(rf"(?:{words})\s*(.+)", low)
        if m and (day := one_day(m.group(1))):
            return RecordDate(kind, day)
    low = re.sub(r"^(?:між|межу|между|з|від|с|от)\s+", "", low)
    m = re.fullmatch(rf"(\d{{1,2}}){_JOIN}(\d{{1,2}}\D.*)", low)            # 3–4.05.1938
    if m and (last := one_day(m.group(2))) and last[2] > int(m.group(1)) > 0:
        return RecordDate("BET", (last[0], last[1], int(m.group(1))), last)
    m = re.fullmatch(rf"(.*?\d{{4}}{_YEAR_WORD}){_JOIN}(\D*?\d.*)", low)
    if m:
        first, last = one_day(m.group(1)), one_day(m.group(2))
        if first and last and first < last:
            return RecordDate("BET", first, last)
    return None


def same_date(a, b) -> bool:
    """Do two texts name one date, however each is written? A day and a month
    without the year count too, when the month is a word or a Roman figure."""
    def value(text):
        got = parse(text)
        if got or re.search(r"\d{4}", str(text)) or not re.search(r"[^\W\d_]", str(text)):
            return got
        got = parse(f"{text} 1904")
        return got and ("no year", got)
    first = value(a)
    return first is not None and first == value(b)


def is_birth(text) -> bool:
    return bool(re.search(BIRTH, str(text or ""), re.I))


def is_death(text) -> bool:
    return bool(re.search(DEATH, str(text or ""), re.I))
