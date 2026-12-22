#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.0"]
# ///
"""Search log: what was searched, where, how, and what an empty answer means.

  searchlog.py add     рід-карта-джерел.xlsx --json '{"goal": "…", "source": "…", "query": "…", …}'
  searchlog.py add     рід-карта-джерел.xlsx --from пошуки.json     # one row or a list
  searchlog.py find    рід-карта-джерел.xlsx --text Вербов          # was this already searched?
  searchlog.py redo    рід-карта-джерел.xlsx --text Грушач --why "прізвище читається Грукач"
  searchlog.py update  рід-карта-джерел.xlsx --id 14 --json '{"result": "не бачили", …}' --why "села немає в джерелі"
  searchlog.py summary рід-карта-джерел.xlsx                        # exit 1 when a row is not in order

The log is the sheet «Журнал пошуків» of the source-map workbook (or of any
xlsx named; a missing file is created). One row per query.

Row keys (English or the Ukrainian column titles): date (default today; for a
search copied from an older note its own date, or «не записано»),
goal — whom or what was looked for, source — site, archive or file with its
reference, query — the exact words typed, filters — years, place, record type,
roles — whom the source indexes (дитина, батьки, поручителі…), reviewed — what
was really looked at («40 із 40 рядків», «зн. 121–140»), control — the search
for a record known to be there: «знайдено: …» or «не знайдено: …»; for pages
read one after another also «суцільне читання: …» with what shows that nothing
was skipped («номери 1–214 без пропусків»), result,
found — links or ledger IDs, limits — what this answer does not cover, retry —
when or on what ground to repeat, by, place_covered — does the source hold this
place at all: «так: 214 рядків із Котельви» (what shows it), «ні» or «не за
місцем» (a source that is not arranged by place).

Results: знайдено, зачіпка (something to check), не знайдено, не бачили, не
вдалося (the page did not load or could not be read, a limit, no access, the
control search failed). «Не знайдено» is written only with filters, roles,
reviewed, limits, a control that worked and place_covered: a source that does not
hold the village has not answered the question. «Не бачили» is for a search or a
reading that was done and showed nothing, but has no control — usually one
copied from an older note: it needs reviewed and limits, and may be repeated.

The same goal in the same source with the same query and filters is refused:
name the new ground in `retry`-style words with --again "…". `redo` marks the
searches that used a name or place read wrongly: they get the result «повторити».
`update` corrects one row; the old values and the reason stay in «Коли повторити».
"""
from __future__ import annotations

import argparse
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


try:
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
except ImportError:
    fail("Потрібен пакет openpyxl: встановіть його командою «pip install openpyxl» "
         "(або «python3 -m pip install openpyxl») і запустіть скрипт ще раз.")

SHEET = "Журнал пошуків"
COLUMNS = [
    ("id", "№", 6), ("date", "Дата", 11), ("goal", "Кого чи що шукали", 30), ("source", "Де", 30),
    ("query", "Запит дослівно", 26), ("filters", "Фільтри", 24), ("roles", "Які ролі охоплює джерело", 24),
    ("reviewed", "Що переглянуто", 22), ("control", "Контрольний пошук", 26), ("result", "Результат", 14),
    ("found", "Знайдене", 34), ("limits", "Чого це не охоплює", 36), ("retry", "Коли повторити", 28), ("by", "Хто", 16),
    ("place_covered", "Чи є в джерелі це місце", 26),
]
ADDED = {"place_covered"}            # columns that older logs do not have
KEYS = [k for k, _, _ in COLUMNS]
TITLE = {k: t for k, t, _ in COLUMNS}
BY_TITLE = {t.lower(): k for k, t, _ in COLUMNS}
RESULTS = ["знайдено", "зачіпка", "не знайдено", "не бачили", "не вдалося", "повторити"]
FOUND, LEAD, NOT_FOUND, UNSURE, FAILED, REDO = RESULTS
FILL = {FOUND: "E2EFDA", LEAD: "FFF2CC", NOT_FOUND: "D9D9D9", UNSURE: "EDEDED", FAILED: "F4CCCC", REDO: "F4CCCC"}
NO_DATE = "не записано"


def _text(v) -> str:
    if isinstance(v, (dt.datetime, dt.date)):
        return v.isoformat()[:10]
    if isinstance(v, (list, tuple)):
        return "; ".join(map(_text, v))
    return "" if v is None else str(v).strip()


def _fold(v) -> str:
    return " ".join(_text(v).lower().split())


def problems(r: dict, today=None, new=False) -> list:
    """What stops a row from having its result. `new`: a row written now; what
    was not asked in older versions is not demanded from the rows they left."""
    today = today or dt.date.today()
    out = []
    for key in ("goal", "source", "query"):
        if not r.get(key):
            out.append(f"порожньо «{TITLE[key]}»")
    try:
        if _fold(r.get("date")) != NO_DATE and dt.date.fromisoformat(r.get("date", "")) > today:
            out.append(f"дата {r['date']} ще не настала")
    except ValueError:
        out.append(f"дата має бути у вигляді РРРР-ММ-ДД (для пошуку зі старої нотатки також «{NO_DATE}»)")
    result = r.get("result", "")
    if result not in RESULTS:
        out.append(f"результат «{result}» — дозволено: {', '.join(RESULTS[:5])}")
    if result in (FOUND, LEAD) and not r.get("found"):
        out.append(f"«{result}» без посилання чи рядка реєстру в «{TITLE['found']}»")
    need = {NOT_FOUND: ("filters", "roles", "reviewed", "limits"), UNSURE: ("reviewed", "limits")}.get(result, ())
    lost = [TITLE[k] for k in need if not r.get(k)]
    if lost:
        out.append(f"«{result}» потребує: {', '.join(lost)}")
    control = r.get("control", "").lower()
    if result == NOT_FOUND and not re.match(r"знайдено\b|суцільне читання\s*:\s*\S", control):
        out.append(f"«{NOT_FOUND}» лише тоді, коли контрольний пошук відомого запису вдався («знайдено: …») або сторінки "
                   f"прочитано підряд («суцільне читання: …»); контроль не вдався — «{FAILED}», контролю не було — "
                   f"«{UNSURE}»")
    place = r.get("place_covered", "").lower()
    if result == NOT_FOUND and re.match(r"(?:ні|немає|нема|не охоплює|no)\b", place):
        out.append(f"у джерелі немає цього місця, тож відповіді воно не дало: результат «{UNSURE}»")
    elif result == NOT_FOUND and new and not re.match(r"(?:так|є)\s*[:,(—-]\s*\S|не за місцем\b", place):
        out.append(f"«{NOT_FOUND}» потребує «{TITLE['place_covered']}» (place_covered): «так: <з чого видно>» або "
                   f"«не за місцем»; якщо місця там немає чи це не перевірено — «{UNSURE}»")
    if result == UNSURE and re.match(r"не знайдено\b", control):
        out.append(f"контрольний пошук нічого не дав, тож помилка в самому пошуку: результат «{FAILED}»")
    return out


def _head(ws, col, title, width):
    cell = ws.cell(row=1, column=col, value=title)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="44546A")
    cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions[cell.column_letter].width = width


def _header(ws):
    for i, (_, title, width) in enumerate(COLUMNS, start=1):
        _head(ws, i, title, width)
    ws.freeze_panes = "C2"


def _open(path, create=False):
    if os.path.isdir(path):
        fail(f"{path} — це тека, а потрібен файл .xlsx.")
    if not os.path.exists(path):
        if not create:
            fail(f"Не знайдено: {path} — перевірте шлях до файлу.")
        wb = Workbook()
        wb.active.title = SHEET
        _header(wb.active)
    else:
        try:
            wb = load_workbook(path)
        except Exception as e:
            fail(f"Не вдалося відкрити {path} як книгу Excel (.xlsx): {type(e).__name__}.")
    if SHEET not in wb.sheetnames:
        if not create:
            fail(f"У файлі {path} немає аркуша «{SHEET}»: його створює команда add.")
        _header(wb.create_sheet(SHEET))
    ws = wb[SHEET]
    heads = {_fold(c.value): c.column for c in ws[1]}
    for i, (key, title, width) in enumerate(COLUMNS, start=1):
        if key in ADDED and title.lower() not in heads:
            col = max(heads.values()) + 1
            _head(ws, col, title, width)
            heads[title.lower()] = col
    lost = [t for _, t, _ in COLUMNS if t.lower() not in heads]
    if lost:
        fail(f"На аркуші «{SHEET}» немає стовпців: {', '.join(lost)}.")
    return wb, ws, {k: heads[t.lower()] for k, t, _ in COLUMNS}


def _rows(ws, cols) -> list:
    out = []
    for n in range(2, ws.max_row + 1):
        r = {k: _text(ws.cell(row=n, column=c).value) for k, c in cols.items()}
        if any(r.values()):
            r["_row"] = n
            out.append(r)
    return out


def _write(ws, n, r, cols):
    colour = FILL.get(r.get("result"))
    for key, col in cols.items():
        cell = ws.cell(row=n, column=col, value=r.get(key) or None)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.fill = PatternFill("solid", fgColor=colour) if colour else PatternFill()


def _key(r) -> tuple:
    return tuple(_fold(r.get(k)) for k in ("goal", "source", "query", "filters"))


def _named(obj) -> dict:
    """One JSON object with English keys, whatever keys it came with."""
    if not isinstance(obj, dict):
        fail("Кожен рядок — це об'єкт JSON з полями.")
    bad = [k for k in obj if _fold(k) not in KEYS and _fold(k) not in BY_TITLE]
    if bad:
        fail(f"Невідомі поля {', '.join(bad)} — нічого не записано. Дозволено: {', '.join(KEYS[1:])}.")
    return {BY_TITLE.get(_fold(k), _fold(k)): _text(v) for k, v in obj.items()}


def add(path, given, again=None, today=None):
    today = today or dt.date.today()
    given = given if isinstance(given, list) else [given]
    rows, errors = [], []
    for obj in given:
        r = _named(obj)
        r["date"] = r.get("date") or today.isoformat()
        r["result"] = _fold(r.get("result"))
        wrong = problems(r, today, new=True)
        if r["result"] == REDO:
            wrong.append("результат «повторити» ставить лише команда redo")
        if wrong:
            errors.append(f"{r.get('goal') or '?'} / {r.get('source') or '?'}: " + "; ".join(wrong))
        rows.append(r)
    if errors:
        fail("Нічого не записано. " + " | ".join(errors) + ".")
    wb, ws, cols = _open(path, create=True)
    old = _rows(ws, cols)
    seen = {_key(r): r for r in old if r["result"] not in (REDO, FAILED)}
    for r in rows:
        twin = seen.get(_key(r))
        if twin and not again and not (twin["result"] == UNSURE != r["result"]):
            fail(f"Нічого не записано. Такий пошук уже є: № {twin.get('id') or '?'} від {twin['date']}, результат "
                 f"«{twin['result']}» ({r['goal']} / {r['source']}). Повторювати варто лише з новою підставою: "
                 "--again \"…\".")
        if again:
            r["limits"] = "; ".join(x for x in (r.get("limits"), f"повторно: {again}") if x)
        seen[_key(r)] = r
    nums = [int(r["id"]) for r in old if r["id"].isdigit()]
    n = max(nums or [0]) + 1
    for r in rows:
        r["id"] = n
        _write(ws, ws.max_row + 1, r, cols)
        n += 1
    wb.save(path)
    print(f"Журнал пошуків: записано {len(rows)} (№ {', '.join(str(r['id']) for r in rows)}), усього {len(old) + len(rows)}.")


def _line(r) -> str:
    return (f"  № {r['id']} {r['date']} [{r['result']}] {r['goal']} — {r['source']} — «{r['query']}»"
            + (f" ({r['filters']})" if r["filters"] else "") + (f" → {r['found']}" if r["found"] else ""))


def _matching(rows, text) -> list:
    want = _fold(text)
    return [r for r in rows if any(want in _fold(r[k]) for k in ("goal", "source", "query", "filters", "found"))]


def find(path, text):
    _, ws, cols = _open(path)
    hits = _matching(_rows(ws, cols), text)
    print(f"Пошуків, де згадано «{text}»: {len(hits)}" + (":" if hits else "."))
    for r in hits:
        print(_line(r))
        if r["limits"]:
            print(f"      не охоплює: {r['limits']}")


def redo(path, text, why):
    wb, ws, cols = _open(path)
    want = _fold(text)
    hits = [r for r in _rows(ws, cols) if r["result"] != REDO
            and any(want in _fold(r[k]) for k in ("goal", "query", "filters"))]
    if not hits:
        print(f"Пошуків із «{text}» у журналі немає — повторювати нічого.")
        return
    for r in hits:
        was = r["result"]
        r["result"] = REDO
        r["retry"] = "; ".join(x for x in (r["retry"], f"{why} (було: {was})") if x)
        _write(ws, r["_row"], r, cols)
    wb.save(path)
    print(f"Позначено «{REDO}» ({len(hits)}), підстава: {why}")
    for r in hits:
        print(_line(r))


def update(path, number, given, why, today=None):
    """Correct one row; it goes through the same checks as a new one."""
    today = today or dt.date.today()
    given = _named(given)
    wb, ws, cols = _open(path)
    row = next((r for r in _rows(ws, cols) if r["id"] == str(number).lstrip("№ ")), None)
    if not row:
        fail(f"У журналі немає рядка № {number}.")
    if not why.strip():
        fail("Нічого не змінено: у --why напишіть, чому рядок виправлено.")
    given.pop("id", None)
    if "result" in given:
        given["result"] = _fold(given["result"])
        if given["result"] == REDO:
            fail("Нічого не змінено: результат «повторити» ставить лише команда redo.")
    changed = {k: v for k, v in given.items() if v != row.get(k, "")}
    if not changed:
        print(f"№ {row['id']}: усе вже так, нічого не змінено.")
        return
    new = dict(row, **changed)
    wrong = problems(new, today, new="result" in changed)
    if wrong:
        fail(f"№ {row['id']}: нічого не змінено. " + "; ".join(wrong) + ".")
    was = "; ".join(f"{TITLE[k]}: «{row[k]}»" for k in changed if row.get(k) and k != "retry")
    note = f"виправлено {today.isoformat()}: {why.strip()}" + (f" (було: {was})" if was else "")
    new["retry"] = "; ".join(x for x in (new["retry"], note) if x)
    _write(ws, row["_row"], new, cols)
    wb.save(path)
    print(f"Виправлено № {row['id']}: " + ", ".join(TITLE[k] for k in changed) + ".")
    print(_line(new))


def summary(path, today=None) -> int:
    _, ws, cols = _open(path)
    rows = _rows(ws, cols)
    counts = {x: sum(r["result"] == x for r in rows) for x in RESULTS}
    print(f"Пошуків у журналі: {len(rows)} — " + ", ".join(f"{k}: {v}" for k, v in counts.items() if v))
    for title, result in (("Повторити, бо змінилася підстава", REDO), ("Не вдалося, відповіді немає", FAILED),
                          ("Зачіпки, які треба перевірити", LEAD)):
        some = [r for r in rows if r["result"] == result]
        if some:
            print(f"\n{title}:")
            for r in some:
                print(_line(r) + (f"\n      коли: {r['retry']}" if r["retry"] else ""))
    for title, result in (("Не знайдено, з межами", NOT_FOUND), ("Не бачили, але контролю немає", UNSURE)):
        empty = [r for r in rows if r["result"] == result]
        if empty:
            print(f"\n{title}:")
            for r in empty:
                print(_line(r) + f"\n      не охоплює: {r['limits'] or '(не вказано)'}")
    bad = [(r, problems(r, today)) for r in rows]
    bad = [(r, p) for r, p in bad if p]
    if bad:
        print("\n⚠ Рядки, що не проходять перевірку (правлено вручну?):")
        for r, p in bad:
            print(f"  № {r['id']}: " + "; ".join(p))
    return 1 if bad else 0


def read_json(text, path):
    try:
        if path:
            with open(path, encoding="utf-8-sig") as fh:
                return json.load(fh)
        return json.loads(text)
    except OSError:
        fail(f"Не знайдено: {path} — перевірте шлях до файлу.")
    except ValueError as e:
        fail(f"Не вдалося прочитати JSON: {e}.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add", help="write searches to the log"); p.add_argument("file")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--json"); g.add_argument("--from", dest="src")
    p.add_argument("--again", metavar="WHY", help="new ground for repeating a search that is already in the log")
    p = sub.add_parser("find", help="was this already searched?"); p.add_argument("file")
    p.add_argument("--text", required=True)
    p = sub.add_parser("redo", help="mark searches made with a wrong name, place or date"); p.add_argument("file")
    p.add_argument("--text", required=True, help="the old spelling or date used in goal, query or filters")
    p.add_argument("--why", required=True)
    p = sub.add_parser("update", help="correct one row; the old values stay in the row"); p.add_argument("file")
    p.add_argument("--id", required=True, help="number of the row, column «№»")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--json", help="only the fields that change"); g.add_argument("--from", dest="src")
    p.add_argument("--why", required=True)
    p = sub.add_parser("summary", help="what is open, what was not found and within which limits")
    p.add_argument("file")
    args = ap.parse_args(argv)
    if args.cmd == "add":
        add(args.file, read_json(args.json, args.src), args.again)
    elif args.cmd == "find":
        find(args.file, args.text)
    elif args.cmd == "redo":
        redo(args.file, args.text, args.why)
    elif args.cmd == "update":
        update(args.file, args.id, read_json(args.json, args.src), args.why)
    else:
        return summary(args.file)
    return 0


if __name__ == "__main__":
    sys.exit(main())
