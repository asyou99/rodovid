#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Dates as old records and memoirs give them: feasts, old style, letter numerals.

  old_dates.py feast Покрова 1893                  # 1 жовтня ст. ст. = 13 жовтня н. ст., weekday
  old_dates.py feast "третій день Великодня" 1907
  old_dates.py feast list                          # feasts and fasts it knows
  old_dates.py convert 14.09.1893                  # old style → new style, weekday
  old_dates.py convert 27.09.1893 --from new       # new style → old style
  old_dates.py number ҂аѱѯє                        # 1765

Feasts are of the Orthodox and Greek Catholic calendar, which kept the old
style (Julian) before and after 1918: a register before 1918 has the old-style
date, a letter or memoir of the Soviet years usually means the new-style day of
the same feast. The weekday checks a reading: the service books have «в неделю»,
«в понедельник» next to a date.

A feast in a memoir is a memory of a season, not a record: write the computed
date with «близько» and keep the words of the teller. A village's own feast
(храм) follows the name of its church. Old-style dates in the ledger stay as
written, marked «ст. ст.».
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import signal
import sys
import unicodedata


def setup_console():
    """UTF-8 output on any console (Windows cp1252/cp866 included) and quiet
    exit on a closed pipe where the platform has SIGPIPE (not on Windows)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)


setup_console()

from record_dates import MONTH_FORMS, one_day  # noqa: E402


def fail(message: str, code: int = 2):
    """A user error: one line in Ukrainian, no traceback, exit code 2."""
    print(" ".join(str(message).split()), file=sys.stderr)
    raise SystemExit(code)


WEEKDAYS = ["понеділок", "вівторок", "середа", "четвер", "п'ятниця", "субота", "неділя"]
GENITIVE = [forms[-1] for forms in MONTH_FORMS]
FIRST, LAST = 1000, 2099


# ---------------------------------------------------------------- calendars
def _jdn(y, m, d, julian) -> int:
    a = (14 - m) // 12
    yy, mm = y + 4800 - a, m + 12 * a - 3
    n = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4
    return n - 32083 if julian else n - yy // 100 + yy // 400 - 32045


def _from_jdn(n, julian):
    if julian:
        b, c = 0, n + 32082
    else:
        a = n + 32044
        b = (4 * a + 3) // 146097
        c = a - 146097 * b // 4
    d = (4 * c + 3) // 1461
    e = c - 1461 * d // 4
    m = (5 * e + 2) // 153
    return 100 * b + d - 4800 + m // 10, m + 3 - 12 * (m // 10), e - (153 * m + 2) // 5 + 1


def to_new(day):
    return _from_jdn(_jdn(*day, julian=True), julian=False)


def to_old(day):
    return _from_jdn(_jdn(*day, julian=False), julian=True)


def shift(day, days):
    """An old-style day that many days later."""
    return _from_jdn(_jdn(*day, julian=True) + days, julian=True)


def weekday(day) -> str:
    """Weekday of an old-style day."""
    return WEEKDAYS[_jdn(*day, julian=True) % 7]


def easter(year):
    """Old-style date of the Orthodox Easter (the Julian computus)."""
    moon = (19 * (year % 19) + 15) % 30
    sunday = (2 * (year % 4) + 4 * (year % 7) - moon + 34) % 7
    month, day = divmod(moon + sunday + 114, 31)
    return year, month, day + 1


# ---------------------------------------------------------------- feasts
# names that people write (Ukrainian, then Russian of the records); old-style month and day
FIXED = [
    ("Новий рік, Василя", (1, 1), "василя|василія|новий рік|новый год|обрезание"),
    ("Водохреща (Йордан, Богоявлення)", (1, 6), "водохреща|водохрестя|йордан|богоявлення|хрещення господнє|крещение|богоявление"),
    ("Стрітення", (2, 2), "стрітення|сретение"),
    ("Теплого Олекси", (3, 17), "теплого олекси|теплый алексей"),
    ("Благовіщення", (3, 25), "благовіщення|благовещение"),
    ("Юрія (весняний)", (4, 23), "юрія|георгія|юрия|егория|егорий вешний|юрьев день"),
    ("Миколи літнього (весняного)", (5, 9), "миколи літнього|миколи весняного|никола вешний|никола летний"),
    ("Івана Купала (Різдво Іоанна Предтечі)", (6, 24), "івана купала|купала|івана купайла|ивана купала|рождество иоанна предтечи"),
    ("Петра і Павла", (6, 29), "петра|петра і павла|петра й павла|петра та павла|петров день|петра и павла"),
    ("Казанської ікони (літня)", (7, 8), "казанська літня|казанская летняя"),
    ("Іллі", (7, 20), "іллі|ильин день|илии"),
    ("Маковія", (8, 1), "маковія|маковея|медовий спас|медовый спас|происхождение честных древ"),
    ("Спаса (Преображення)", (8, 6), "спаса|яблучний спас|преображення|преображение|яблочный спас"),
    ("Перша Пречиста (Успіння)", (8, 15), "перша пречиста|першої пречистої|успіння|успение"),
    ("Головосіка", (8, 29), "головосіка|головосіки|усікновення|усекновение"),
    ("Семена", (9, 1), "семена|семенов день"),
    ("Друга Пречиста (Різдво Богородиці)", (9, 8), "друга пречиста|другої пречистої|різдво богородиці|рождество богородицы"),
    ("Здвиження (Воздвиження)", (9, 14), "здвиження|воздвиження|воздвижение"),
    ("Покрова", (10, 1), "покрова|покрови|покров|покров пресвятой богородицы"),
    ("Казанської ікони (осіння)", (10, 22), "казанська|казанської|казанская"),
    ("Дмитра", (10, 26), "дмитра|дмитриев день|димитрия солунского"),
    ("Параскеви П'ятниці", (10, 28), "параскеви|параски п'ятниці|параскева пятница"),
    ("Кузьми й Дем'яна", (11, 1), "кузьми й дем'яна|кузьми і дем'яна|кузьми та дем'яна|кузьминки|косьмы и дамиана"),
    ("Михайла", (11, 8), "михайла|архангела михаїла|михайлов день|архангела михаила"),
    ("Введення (Третя Пречиста)", (11, 21), "введення|третя пречиста|третьої пречистої|введение"),
    ("Катерини", (11, 24), "катерини|екатеринин день|екатерины"),
    ("Юрія (осінній)", (11, 26), "юрія осіннього|юрія зимового|юрьев день осенний|егорий осенний"),
    ("Андрія", (11, 30), "андрія|андрея первозванного|андреев день"),
    ("Варвари", (12, 4), "варвари|варвары"),
    ("Сави", (12, 5), "сави|саввы"),
    ("Миколи (зимового)", (12, 6), "миколи|миколая|миколи зимового|святого миколая|никола зимний|николин день|николая"),
    ("Святвечір", (12, 24), "святвечір|свят вечір|свята вечеря|сочельник"),
    ("Різдво", (12, 25), "різдво|різдво христове|рождество|рождество христово"),
    ("Меланки (Щедрий вечір)", (12, 31), "меланки|щедрий вечір|маланки"),
]
# days counted from Easter
MOVABLE = [
    ("Прощена неділя (кінець Масниці)", -49, "масниця|масляна|прощена неділя|масленица|прощеное воскресенье"),
    ("Чистий понеділок (початок Великого посту)", -48, "чистий понеділок|початок великого посту|чистый понедельник"),
    ("Вербна неділя", -7, "вербна неділя|вербна|вербное воскресенье"),
    ("Чистий четвер", -3, "чистий четвер|чистый четверг"),
    ("Страсна п'ятниця", -2, "страсна п'ятниця|велика п'ятниця|страстная пятница"),
    ("Великдень", 0, "великдень|пасха|паска|воскресение христово|светлое воскресенье"),
    ("Провідна неділя (Проводи)", 7, "провідна неділя|проводи|фомина неделя|фомино воскресенье"),
    ("Вознесіння", 39, "вознесіння|вшестя|вознесение"),
    ("Трійця (Зелені свята)", 49, "трійця|зелені свята|п'ятидесятниця|троица|троицын день|пятидесятница"),
    ("Духів день", 50, "духів день|духов день"),
]
# fasts: first and last day, each fixed or counted from Easter
FASTS = [
    ("Великий піст", -48, -1, "великий піст|чотиридесятниця|великий пост"),
    ("Петрівка (Петрів піст)", 57, (6, 28), "петрівка|петрів піст|петров пост"),
    ("Спасівка (Успенський піст)", (8, 1), (8, 14), "спасівка|успенський піст|успенский пост"),
    ("Пилипівка (Різдвяний піст)", (11, 15), (12, 24), "пилипівка|різдвяний піст|филиппов пост|рождественский пост"),
]
CASES = {"великодня": "великдень", "різдва": "різдво", "трійці": "трійця", "троицы": "троица", "пасхи": "пасха",
         "паски": "паска", "рождества": "рождество", "масниці": "масниця", "петрівки": "петрівка",
         "пилипівки": "пилипівка", "спасівки": "спасівка", "водохрещ": "водохреща", "зелених свят": "зелені свята",
         "великого посту": "великий піст", "великого поста": "великий пост", "покрову": "покрова",
         "масницю": "масниця", "трійцю": "трійця", "пилипівку": "пилипівка", "петрівку": "петрівка",
         "спасівку": "спасівка", "провідну неділю": "провідна неділя", "вербну неділю": "вербна неділя",
         "першу пречисту": "перша пречиста", "другу пречисту": "друга пречиста", "третю пречисту": "третя пречиста"}
ORDINALS = {"перший": 1, "другий": 2, "третій": 3, "четвертий": 4, "первый": 1, "второй": 2, "третий": 3, "четвертый": 4}


def _name(text) -> str:
    t = " ".join(str(text).lower().replace("’", "'").replace("ʼ", "'").replace("ё", "е").split()).strip(" .«»\"")
    t = re.sub(r"^(?:на|у|в|во|під|перед|після|до|по|день|свято|святого|святої|святых|св\.)\s+", "", t)
    return CASES.get(t, t)


def _find(name):
    for table in (FIXED, MOVABLE, FASTS):
        for row in table:
            if name in row[-1].replace("ё", "е").split("|") or name == row[0].lower():
                return table, row
    return None, None


def _place(rule, year):
    return shift(easter(year), rule) if isinstance(rule, int) else (year, *rule)


def feast(text, year):
    """[(name, old-style day)] — one day, or the first and the last day of a fast."""
    m = re.fullmatch(r"(\w+)\s+(?:день|дня)\s+(.+)", " ".join(text.lower().split()))
    later = ORDINALS.get(m.group(1)) if m else None
    table, row = _find(_name(m.group(2) if later else text))
    if row is None:
        return []
    if table is FASTS:
        if later:
            return []
        return [(f"{row[0]}, початок", _place(row[1], year)), (f"{row[0]}, кінець", _place(row[2], year))]
    day = _place(row[1], year)
    if later:
        return [(f"{row[0]}, {m.group(1)} день", shift(day, later - 1))]
    return [(row[0], day)]


# ---------------------------------------------------------------- numerals
DIGITS = {**dict(zip("авгдеѕзиѳ", range(1, 10))), "є": 5, "ѥ": 5, "ѯ": 60, "ѻ": 70, "ѡ": 800, "ѿ": 800, "ѱ": 700, "ҁ": 90,
          **dict(zip("іклмн", range(10, 60, 10))), "ї": 10, "о": 70, "п": 80, "ч": 90,
          **dict(zip("рстуфх", range(100, 700, 100))), "ѹ": 400, "ꙋ": 400, "ц": 900}


def number(text) -> int:
    """The value of a Cyrillic numeral: «҂аѱѯє» = 1765. Titlo, dots and spaces do
    not count; a thousands sign stands before its letter."""
    letters = [c for c in unicodedata.normalize("NFC", str(text).lower())
               if not unicodedata.combining(c) and c not in " .·:~҃"]
    total, thousand, seen = 0, False, []
    for c in letters:
        if c == "҂":
            thousand = True
            continue
        if c not in DIGITS:
            fail(f"«{c}» у «{text}» — не буквене число. Тисячі позначає знак ҂ перед літерою.")
        value = DIGITS[c]
        size = len(str(value)) + (3 if thousand else 0)
        if size in seen:
            fail(f"«{text}»: дві літери одного розряду ({c} = {value}). Перевірте прочитання: и = 8, н = 50, і = 10.")
        # in 11–19 the units stand before the ten: «еі» = 15
        if seen and size > seen[-1] and not (value == 10 and seen[-1] == 1 and not thousand):
            fail(f"«{text}»: більший розряд після меншого ({c} = {value}). Перевірте прочитання.")
        seen.append(size)
        total += value * (1000 if thousand else 1)
        thousand = False
    if not seen or thousand:
        fail(f"«{text}» — тут немає буквеного числа.")
    return total


# ---------------------------------------------------------------- output
def say(day) -> str:
    return f"{day[2]} {GENITIVE[day[1] - 1]} {day[0]}"


def both(day) -> str:
    return f"{say(day)} ст. ст. = {say(to_new(day))} н. ст., {weekday(day)}"


def the_year(text) -> int:
    if not re.fullmatch(r"\d{4}", str(text)) or not FIRST <= int(text) <= LAST:
        fail(f"Рік «{text}»: напишіть чотири цифри, від {FIRST} до {LAST}.")
    return int(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("feast", help="the date of a feast or fast in a year; `feast list` names them")
    p.add_argument("name", help="Покрова, Великдень, Пилипівка, «третій день Різдва»; or list")
    p.add_argument("year", nargs="?")
    p = sub.add_parser("convert", help="old style to new style and back, with the weekday")
    p.add_argument("date", help="14.09.1893, «14 вересня 1893», 1893-09-14")
    p.add_argument("--from", dest="style", choices=["old", "new"], default="old", help="the style of the date given")
    p = sub.add_parser("number", help="a number written with Cyrillic letters")
    p.add_argument("letters")
    args = ap.parse_args(argv)
    if args.cmd == "number":
        print(number(args.letters))
        return 0
    if args.cmd == "convert":
        day = one_day(args.date)
        if not day or not day[2]:
            fail(f"«{args.date}» — потрібні день, місяць і рік, наприклад 14.09.1893.")
        the_year(day[0])
        if args.style == "new":
            if day[1:] == (2, 29) and _from_jdn(_jdn(*day, julian=False), julian=False) != day:
                fail(f"За новим стилем 29 лютого {day[0]} року немає.")
            day = to_old(day)
        print(both(day))
        return 0
    if args.name == "list":
        for title, table in (("Сталі свята (ст. ст.)", FIXED), ("Рухомі (днів від Великодня)", MOVABLE)):
            print(title + ":")
            for name, rule, _ in table:
                print(f"  {name}: " + (f"{rule:+d}" if isinstance(rule, int) else f"{rule[1]} {GENITIVE[rule[0] - 1]}"))
        print("Пости: " + ", ".join(row[0] for row in FASTS))
        return 0
    if args.year is None:
        fail("Додайте рік: old_dates.py feast Покрова 1893.")
    found = feast(args.name, the_year(args.year))
    if not found:
        fail(f"Свята «{args.name}» немає в переліку: `old_dates.py feast list`. Храмове свято рахуйте за назвою церкви.")
    for name, day in found:
        print(f"{name}: {both(day)}")
    if len(found) == 1 and to_new(found[0][1])[0] != found[0][1][0]:
        before = feast(args.name, int(args.year) - 1)[0][1]
        print(f"За новим стилем у {args.year} році це свято — {say(to_new(before))} ({say(before)} ст. ст.).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
