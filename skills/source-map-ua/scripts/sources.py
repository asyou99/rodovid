#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""The catalogue of sources as a table: pick rows by place, year and record type.

  sources.py find --place Котельва --years 1880-1920 --type народження
  sources.py find --place "Полтавська область" --type репресії --class A
  sources.py find --place Лубни --place "Полтавська область" --years 1925 --to-map нові.json   # for sourcemap.py add --from
  sources.py types                                     # record types used in the catalogue
  sources.py check [--older-than 180]                  # errors in the table; pages to look at again

The table is references/sources.tsv (tab-separated, one source per line). Own
sources go to a file with the same header, given with --extra мої-джерела.tsv.

Columns: id; клас (A — an archive or another official holder, B — an index or
volunteer project, C — a community, leads only); назва; архів; шифр; url;
місця (separated by «;», «Україна» = the whole country); від, до (years);
види (record types); онлайн; перевірено (date the page was last opened);
стан; примітка. «Стан» says how much is known at first hand:
  прочитано    the page was opened and says what the row says
  частково     only a part was opened, or the row rests on someone's index
  не відкрито  taken from a reference book or another person's account

A row says where to look, not what is there: a reference still goes through
the three checks of the source map.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import signal
import sys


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


def fail(message: str, code: int = 2):
    """A user error: one line in Ukrainian, no traceback, exit code 2."""
    print(" ".join(str(message).split()), file=sys.stderr)
    raise SystemExit(code)


HERE = os.path.dirname(os.path.abspath(__file__))
CATALOGUE = os.path.join(HERE, "..", "references", "sources.tsv")
HEAD = ["id", "клас", "назва", "архів", "шифр", "url", "місця", "від", "до", "види", "онлайн",
        "перевірено", "стан", "примітка"]
CLASSES = {"A": "архів або офіційний власник", "B": "покажчик чи волонтерський проєкт",
           "C": "спільнота, лише зачіпки"}
STATES = ["прочитано", "частково", "не відкрито"]
TYPES = ["народження", "шлюби", "смерті", "сповідні", "ревізії", "козаки", "перепис", "репресії",
         "розкуркулення", "виборчі права", "голодомор", "остарбайтери", "військові", "збитки війни",
         "маєтності", "громади", "погосподарські книги", "списки виборців", "особові справи", "покажчик імен", "каталог справ", "довідник парафій", "видання"]
BIRTHS = ["народження", "шлюби", "смерті"]
ALIASES = {"метрики": BIRTHS, "метричні книги": BIRTHS, "загс": BIRTHS, "рацс": BIRTHS,
           "драцс": BIRTHS, "хрещення": ["народження"], "шлюб": ["шлюби"], "смерть": ["смерті"],
           "сповідні розписи": ["сповідні"], "сповідний розпис": ["сповідні"], "ревізія": ["ревізії"],
           "ревізькі казки": ["ревізії"], "репресований": ["репресії"], "куркулі": ["розкуркулення"],
           "лишенці": ["виборчі права"], "остарбайтер": ["остарбайтери"], "війна": ["військові", "збитки війни"],
           "ім'я": ["покажчик імен"], "парафії": ["довідник парафій"]}
WHOLE_COUNTRY = "україна"
# words that say what kind of place it is, not which one
GENERIC = {"область", "області", "губернія", "губернії", "повіт", "повіту", "район", "району", "округа",
           "округи", "полк", "полку", "сотня", "волость", "село", "місто", "хутір", "слобода"}


def read_table(path) -> list:
    if not os.path.exists(path):
        fail(f"Не знайдено: {path} — перевірте шлях до таблиці джерел.")
    try:
        with open(path, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))
    except (OSError, UnicodeDecodeError) as e:
        fail(f"Не вдалося прочитати {path} як таблицю UTF-8 з табуляціями: {type(e).__name__}.")
    if not rows or [h.strip() for h in rows[0]] != HEAD:
        fail(f"У {path} інша шапка. Потрібні стовпці через табуляцію: {', '.join(HEAD)}.")
    out = []
    for n, cells in enumerate(rows[1:], start=2):
        if not any(c.strip() for c in cells):
            continue
        if len(cells) != len(HEAD):
            fail(f"{path}, рядок {n}: стовпців {len(cells)}, а потрібно {len(HEAD)}.")
        row = {h: c.strip() for h, c in zip(HEAD, cells)}
        row["_where"] = f"{os.path.basename(path)}, рядок {n}"
        out.append(row)
    return out


def load(extra=()) -> list:
    rows = read_table(CATALOGUE)
    for path in extra or ():
        rows += read_table(path)
    return rows


REGION = re.compile(r"\b(?:область|області|обл|губернія|губернії|губ)\b", re.I)


def parts(text) -> list:
    return [p.strip().lower() for p in str(text or "").split(";") if p.strip()]


def _words(text) -> list:
    found = re.findall(r"[^\W\d_]+(?:['’ʼ-][^\W\d_]+)*", str(text).lower())
    return [w for w in found if w not in GENERIC] or found


def _same_word(a, b) -> bool:
    """«Полтава» ~ «Полтавська», «Лубни» ~ «Лубенська»: a shared beginning."""
    n = len(os.path.commonprefix([a, b]))
    return n >= max(3, min(len(a), len(b)) - 3)


def same_place(query, place) -> bool:
    q, p = _words(query), _words(place)
    return all(any(_same_word(a, b) for b in p) for a in q)


def parse_years(text):
    m = re.fullmatch(r"\s*(\d{4})\s*(?:[-–—]\s*(\d{4}))?\s*", str(text))
    if not m:
        fail(f"Роки «{text}»: напишіть рік або проміжок, наприклад 1925 чи 1880-1920.")
    a, b = int(m.group(1)), int(m.group(2) or m.group(1))
    if a > b:
        fail(f"Роки «{text}»: початок пізніший за кінець.")
    return a, b


def parse_types(values) -> set:
    out = set()
    for value in values or ():
        for t in re.split(r"[;,]", value):
            t = " ".join(t.lower().replace("’", "'").split())
            if not t:
                continue
            if t not in TYPES and t not in ALIASES:
                fail(f"Невідомий вид запису «{t}». Є: {', '.join(TYPES)}; також {', '.join(sorted(ALIASES))}.")
            out |= set(ALIASES.get(t, [t]))
    return out


def in_years(row, years) -> bool:
    a = int(row["від"]) if row["від"] else 0
    b = int(row["до"]) if row["до"] else 9999
    return a <= years[1] and b >= years[0]


def select(rows, places=(), years=None, types=(), classes=()):
    """(rows for any of the places, rows for the whole country)."""
    near, wide = [], []
    for row in rows:
        if classes and row["клас"] not in classes:
            continue
        if years and not in_years(row, years):
            continue
        if types and not types & set(parts(row["види"])):
            continue
        where = parts(row["місця"])
        if not places or any(same_place(q, p) for q in places for p in where if p != WHOLE_COUNTRY):
            near.append(row)
        elif WHOLE_COUNTRY in where:
            wide.append(row)
    order = lambda r: (r["клас"], STATES.index(r["стан"]) if r["стан"] in STATES else 9)   # noqa: E731
    return sorted(near, key=order), sorted(wide, key=order)


def span(row) -> str:
    a, b = row["від"], row["до"]
    if a and b:
        return a if a == b else f"{a}–{b}"
    return f"від {a}" if a else f"до {b}" if b else "роки не вказано"


def show(row, today) -> str:
    seen = row["стан"]
    if row["перевірено"] and row["стан"] != "не відкрито":
        days = (today - dt.date.fromisoformat(row["перевірено"])).days
        seen += f" {row['перевірено']}" + (f", {days} дн. тому" if days > 90 else "")
    ref = " ".join(x for x in (row["архів"], row["шифр"]) if x)
    lines = [f"[{row['клас']}] {row['назва']}" + (f" — {ref}" if ref else "") + f" — {span(row)}",
             f"    {row['види']}. Онлайн: {row['онлайн'] or 'невідомо'}. Сторінка: {seen}."]
    if row["url"]:
        lines.append(f"    {row['url']}")
    if row["примітка"]:
        lines.append(f"    {row['примітка']}")
    return "\n".join(lines)


def for_map(rows) -> list:
    """Rows for `sourcemap.py add --from`: only sources that hold records and
    have a reference code; nothing is marked as checked."""
    return [{"record": r["назва"], "years": "" if span(r) == "роки не вказано" else span(r), "archive": r["архів"],
             "ref": r["шифр"], "online": r["url"], "our_place": "", "status": "не відкривали",
             "note": f"з каталогу джерел ({r['id']}, {r['стан']}): {r['примітка']}"}
            for r in rows if r["шифр"] and set(parts(r["види"])) - {"каталог справ", "покажчик імен"}]


def find(args, today=None) -> int:
    today = today or dt.date.today()
    rows = load(args.extra)
    years = parse_years(args.years) if args.years else None
    types = parse_types(args.type)
    places = args.place or []
    near, wide = select(rows, places, years, types, set(args.classes or ()))
    # a source for a whole oblast or governorate does not name its villages
    hint = "" if not places or any(REGION.search(q) for q in places) else (
        "Джерела на всю область чи губернію тут не показано: додайте ту, до якої місце належало тоді, "
        "наприклад --place \"Полтавська область\" чи --place \"Харківська губернія\".")
    if args.to_map:
        out = for_map(near)
        with open(args.to_map, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print(f"Рядків для карти джерел: {len(out)} → {args.to_map} (далі `sourcemap.py add <карта> --from`).")
        if hint:
            print(hint)
        return 0
    named = ", ".join(places)
    unknown = [q for q in places if not any(same_place(q, p) for r in rows for p in parts(r["місця"])
                                            if p != WHOLE_COUNTRY)]
    if unknown:
        print(f"У каталозі немає місця: {', '.join(unknown)}. З'ясуйте губернію, повіт, округу й область на потрібний "
              "рік і додайте їх через --place.\n")
    if near:
        print((f"Для місця: {named}" if places else "Джерела") + f" ({len(near)}):\n")
        print("\n".join(show(r, today) for r in near))
    elif places and len(unknown) < len(places):
        print(f"Для {named} на ці роки й види записів у каталозі нічого немає — це межа каталогу, "
              "а не доказ, що джерел немає.")
    if hint and not unknown:
        print("\n" + hint)
    if wide:
        print(f"\nПо всій Україні ({len(wide)}):\n")
        print("\n".join(show(r, today) for r in wide))
    if not near and not wide and not places:
        print("За цими умовами в каталозі нічого немає — це межа каталогу, а не доказ, що джерел немає.")
    return 0


def problems(rows, today) -> list:
    out, ids = [], {}
    for r in rows:
        where = f"{r['_where']} ({r['id'] or 'без id'})"
        if not re.fullmatch(r"[a-z0-9-]+", r["id"]):
            out.append(f"{where}: id — малі латинські літери, цифри й дефіс.")
        elif r["id"] in ids:
            out.append(f"{where}: id уже є, {ids[r['id']]}.")
        ids.setdefault(r["id"], r["_where"])
        if r["клас"] not in CLASSES:
            out.append(f"{where}: клас «{r['клас']}» — дозволено {', '.join(CLASSES)}.")
        if not r["назва"] or not r["місця"]:
            out.append(f"{where}: потрібні назва й місця.")
        if r["url"] and not re.match(r"https?://\S+$", r["url"]):
            out.append(f"{where}: адреса має починатися з http(s):// і бути без пробілів.")
        bad = [t for t in parts(r["види"]) if t not in TYPES]
        if bad or not parts(r["види"]):
            out.append(f"{where}: види {', '.join(bad) or '(порожньо)'} — дозволено {', '.join(TYPES)}.")
        for key in ("від", "до"):
            if r[key] and not re.fullmatch(r"\d{4}", r[key]):
                out.append(f"{where}: «{key}» — рік із чотирьох цифр або порожньо.")
        if re.fullmatch(r"\d{4}", r["від"]) and re.fullmatch(r"\d{4}", r["до"]) and r["від"] > r["до"]:
            out.append(f"{where}: роки навпаки ({r['від']}–{r['до']}).")
        if r["стан"] not in STATES:
            out.append(f"{where}: стан «{r['стан']}» — дозволено {', '.join(STATES)}.")
        try:
            day = dt.date.fromisoformat(r["перевірено"]) if r["перевірено"] else None
        except ValueError:
            out.append(f"{where}: перевірено — дата РРРР-ММ-ДД.")
            continue
        if day and day > today:
            out.append(f"{where}: дата перевірки {day} ще не настала.")
        if not day and r["стан"] in ("прочитано", "частково"):
            out.append(f"{where}: стан «{r['стан']}» потребує дати перевірки.")
    return out


def check(args, today=None) -> int:
    today = today or dt.date.today()
    rows = load(args.extra)
    bad = problems(rows, today)
    if bad:
        print(f"Треба виправити ({len(bad)}):")
        for line in bad:
            print("  - " + line)
        return 1
    counts = {s: sum(r["стан"] == s for r in rows) for s in STATES}
    print(f"Джерел у каталозі: {len(rows)} (" + ", ".join(f"{k}: {v}" for k, v in counts.items()) + ")")
    old = [r for r in rows if r["перевірено"]
           and (today - dt.date.fromisoformat(r["перевірено"])).days > args.older_than]
    if old:
        print(f"Сторінки, які відкривали понад {args.older_than} дн. тому:")
        for r in old:
            print(f"  {r['id']} — {r['перевірено']} — {r['url']}")
    unread = [r for r in rows if r["стан"] == "не відкрито"]
    if unread:
        print("Ще не відкривали: " + ", ".join(r["id"] for r in unread))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("find", help="sources for a place, years and record types")
    p.add_argument("--place", action="append",
                   help="village, povit, okruha, governorate or oblast; repeat for each jurisdiction of the period")
    p.add_argument("--years", help="1925 or 1880-1920")
    p.add_argument("--type", action="append", help="record type (repeat or separate with commas): see `types`")
    p.add_argument("--class", dest="classes", action="append", choices=sorted(CLASSES))
    p.add_argument("--extra", action="append", help="own table with the same header")
    p.add_argument("--to-map", metavar="JSON", help="write the rows of the place for sourcemap.py add --from")
    sub.add_parser("types", help="record types used in the catalogue")
    p = sub.add_parser("check", help="errors in the table and pages to open again")
    p.add_argument("--extra", action="append", help="own table with the same header")
    p.add_argument("--older-than", type=int, default=180, metavar="DAYS")
    args = ap.parse_args(argv)
    if args.cmd == "find":
        return find(args)
    if args.cmd == "types":
        print("Види записів: " + ", ".join(TYPES))
        print("Також приймає: " + ", ".join(f"{k} = {', '.join(v)}" for k, v in sorted(ALIASES.items())))
        return 0
    return check(args)


if __name__ == "__main__":
    sys.exit(main())
