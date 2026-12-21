#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.0"]
# ///
"""Open questions for relatives, kept as data.

  questions.py add    питання.xlsx --json '{"question": "…", "priority": 1, "topic": "…", "whom": "…", "why": "…"}'
  questions.py add    питання.xlsx --from нові.json                 # a list of rows
  questions.py list   питання.xlsx [--whom "тітка Олена"] [--all]
  questions.py sheet  питання.xlsx --whom "тітка Олена" --out для-тітки.md [--limit 5]
  questions.py answer питання.xlsx --id 3 --json '{"answer": "…", "knows": "чув від інших", "from_whom": "…"}'
  questions.py close  питання.xlsx --id 4 --why "відповів документ E012"

Row keys (English or the Ukrainian column titles): priority (1 — tells two
candidates apart or unblocks the search, 2 — another gap, 3 — memories and
customs), topic, question, whom (empty = anyone), why and hint (our own
notes: never shown to the relative), evidence (ledger IDs).

`sheet` writes the copy for the relative: questions only. A question that
gives our guess away is refused: one that ends in «так?», begins with «правда,
що», or repeats a word of «Підказка». An answer needs `knows`: бачив сам,
чув від інших (then also from_whom), здогад, невідомо. Answered and closed
rows stay in the file with their date.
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

SHEET = "Питання"
COLUMNS = [
    ("id", "№", 6), ("priority", "Важливість", 11), ("topic", "Тема", 20), ("question", "Питання", 56),
    ("whom", "Кому", 20), ("why", "Навіщо (лише для нас)", 36), ("hint", "Підказка (не показувати)", 26),
    ("state", "Стан", 12), ("answer", "Відповідь", 56), ("knows", "Звідки знає", 16),
    ("from_whom", "Від кого чув", 20), ("date", "Дата відповіді", 13), ("evidence", "Докази", 16),
]
TITLE = {k: t for k, t, _ in COLUMNS}
BY_TITLE = {t.lower(): k for k, t, _ in COLUMNS}
ASKED = ("priority", "topic", "question", "whom", "why", "hint", "evidence")
ANSWERED = ("answer", "knows", "from_whom", "date", "evidence")
OPEN, DONE, CLOSED = "відкрите", "відповіли", "закрито"
KNOWS = ["бачив сам", "чув від інших", "здогад", "невідомо"]
FILL = {DONE: "E2EFDA", CLOSED: "D9D9D9"}
_LEADING = re.compile(r"(,\s*(так|правда|чи не так|вірно)\s*\?\s*$)|(^\s*(правда|чи правда|адже)\b)", re.I)


def _text(v) -> str:
    if isinstance(v, (dt.datetime, dt.date)):
        return v.isoformat()[:10]
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return "" if v is None else str(v).strip()


def _fold(v) -> str:
    return " ".join(_text(v).lower().split())


def _words(v) -> list:
    return [w for w in re.findall(r"[^\W_]+", _fold(v)) if len(w) > 3]


def leading(r) -> str:
    """Why a question would put our guess into the relative's mouth, or ''."""
    if _LEADING.search(r["question"]):
        return "підказує відповідь самою побудовою"
    said = _words(r["question"])
    for h in _words(r.get("hint")):
        stem = h[:max(4, len(h) - 2)]
        if any(w.startswith(stem) for w in said):
            return f"містить слово з «Підказки»: {h}"
    return ""


def _open(path, create=False):
    if os.path.isdir(path):
        fail(f"{path} — це тека, а потрібен файл .xlsx.")
    if not os.path.exists(path):
        if not create:
            fail(f"Не знайдено: {path} — перевірте шлях до файлу.")
        wb = Workbook()
        ws = wb.active
        ws.title = SHEET
        for i, (_, title, width) in enumerate(COLUMNS, start=1):
            cell = ws.cell(row=1, column=i, value=title)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="44546A")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            ws.column_dimensions[cell.column_letter].width = width
        ws.freeze_panes = "A2"
    else:
        try:
            wb = load_workbook(path)
        except Exception as e:
            fail(f"Не вдалося відкрити {path} як книгу Excel (.xlsx): {type(e).__name__}.")
        if SHEET not in wb.sheetnames:
            fail(f"У файлі {path} немає аркуша «{SHEET}» — це не список питань.")
        ws = wb[SHEET]
    heads = {_fold(c.value): c.column for c in ws[1]}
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
    colour = FILL.get(r.get("state"))
    for key, col in cols.items():
        value = r.get(key) or None
        if key in ("id", "priority") and value and str(value).isdigit():
            value = int(value)
        cell = ws.cell(row=n, column=col, value=value)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.fill = PatternFill("solid", fgColor=colour) if colour else PatternFill()


def _given(obj, allowed) -> dict:
    if not isinstance(obj, dict):
        fail("Кожен рядок — це об'єкт JSON з полями.")
    r = {BY_TITLE.get(_fold(k), _fold(k)): _text(v) for k, v in obj.items()}
    bad = [k for k in r if k not in allowed]
    if bad:
        fail(f"Невідомі поля {', '.join(bad)} — нічого не записано. Дозволено: {', '.join(allowed)}.")
    return r


def _by_id(rows, i):
    r = next((r for r in rows if r["id"] == str(i)), None)
    if not r:
        fail(f"Питання № {i} у файлі немає.")
    return r


def add(path, given):
    rows = [_given(o, ASKED) for o in (given if isinstance(given, list) else [given])]
    errors = []
    for r in rows:
        r["priority"] = r.get("priority") or "2"
        if not r.get("question"):
            errors.append("питання порожнє")
            continue
        if r["priority"] not in ("1", "2", "3"):
            errors.append(f"«{r['question']}»: важливість — 1, 2 або 3")
        why = leading(r)
        if why:
            errors.append(f"«{r['question']}» {why}; поставте його відкрито, а здогад лишіть у «Підказці»")
    if errors:
        fail("Нічого не записано: " + "; ".join(errors) + ".")
    wb, ws, cols = _open(path, create=True)
    old = _rows(ws, cols)
    seen = {(_fold(r["question"]), _fold(r["whom"])): r for r in old}
    n = max([int(r["id"]) for r in old if r["id"].isdigit()] or [0]) + 1
    for r in rows:
        twin = seen.get((_fold(r["question"]), _fold(r.get("whom"))))
        if twin:
            fail(f"Нічого не записано: таке питання вже є, № {twin['id']} ({twin.get('state')}).")
        r.update(id=str(n), state=OPEN)
        seen[(_fold(r["question"]), _fold(r.get("whom")))] = r
        _write(ws, ws.max_row + 1, r, cols)
        n += 1
    wb.save(path)
    print(f"Питання: записано {len(rows)} (№ {', '.join(r['id'] for r in rows)}), усього {len(old) + len(rows)}.")


def _for(rows, whom) -> list:
    """Open questions this relative may be asked, the most important first."""
    want = _fold(whom)
    some = [r for r in rows if r["state"] == OPEN and (not want or not r["whom"] or want in _fold(r["whom"])
                                                       or _fold(r["whom"]) in want)]
    return sorted(some, key=lambda r: (r["priority"] or "9", int(r["id"]) if r["id"].isdigit() else 0))


def show(path, whom, everything):
    _, ws, cols = _open(path)
    rows = _rows(ws, cols)
    some = _for(rows, whom)
    counts = {s: sum(r["state"] == s for r in rows) for s in (OPEN, DONE, CLOSED)}
    print(f"Питань: {len(rows)} — " + ", ".join(f"{k}: {v}" for k, v in counts.items()))
    for r in some:
        print(f"  № {r['id']} [{r['priority']}] {r['question']}" + (f" — {r['whom']}" if r["whom"] else "")
              + (f"\n      навіщо: {r['why']}" if r["why"] else ""))
    if everything:
        for r in rows:
            if r["state"] != OPEN:
                print(f"  № {r['id']} {r['state']} {r['date']}: {r['question']} → {r['answer'] or r['why']}"
                      + (f" ({r['knows']}{': ' + r['from_whom'] if r['from_whom'] else ''})" if r["knows"] else ""))


def sheet(path, whom, out, limit):
    _, ws, cols = _open(path)
    some = _for(_rows(ws, cols), whom)
    if not some:
        fail(f"Відкритих питань{' для «' + whom + '»' if whom else ''} немає.")
    bad = [f"№ {r['id']} {leading(r)}" for r in some if leading(r)]
    if bad:
        fail("Аркуш не створено, бо питання підказують відповідь: " + "; ".join(bad) + ".")
    left = some[limit:]
    some = some[:limit]
    topics = {}
    for r in some:
        topics.setdefault(r["topic"] or "Про родину", []).append(r)
    lines = ["# Питання про нашу родину", "",
             "Розкажіть, будь ласка, як пам'ятаєте, своїми словами. Якщо чогось не знаєте, так і скажіть. "
             "Добре, коли згадаєте, звідки ви це знаєте: бачили самі чи хтось розповідав.", ""]
    for topic, rows in topics.items():
        lines += [f"## {topic}", ""] + [f"- {r['question']}" for r in rows] + [""]
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines).rstrip() + "\n")
    print(f"Аркуш для розмови: {out}, питань {len(some)}"
          + (f"; на інший раз лишилося {len(left)} (№ {', '.join(r['id'] for r in left)})" if left else "") + ".")


def answer(path, i, given, today=None):
    today = today or dt.date.today()
    new = _given(given, ANSWERED)
    if not new.get("answer"):
        fail("Немає відповіді (answer) — нічого не записано.")
    new["knows"] = _fold(new.get("knows"))
    if new["knows"] not in KNOWS:
        fail(f"Звідки знає (knows): одне з «{'», «'.join(KNOWS)}» — нічого не записано.")
    if new["knows"] == "чув від інших" and not new.get("from_whom"):
        fail("Чув від інших — від кого саме (from_whom)? Якщо не пам'ятає, так і напишіть. Нічого не записано.")
    new["date"] = new.get("date") or today.isoformat()
    try:
        if dt.date.fromisoformat(new["date"]) > today:
            fail(f"Дата {new['date']} ще не настала — нічого не записано.")
    except ValueError:
        fail(f"Дата «{new['date']}» має бути у вигляді РРРР-ММ-ДД — нічого не записано.")
    wb, ws, cols = _open(path)
    r = _by_id(_rows(ws, cols), i)
    if r["answer"]:
        new["answer"] = f"{r['answer']}\n— {new['date']}: {new['answer']}"
        new["knows"] = r["knows"] if r["knows"] == new["knows"] else f"{r['knows']}; {new['knows']}"
        new["from_whom"] = "; ".join(x for x in dict.fromkeys((r["from_whom"], new.get("from_whom"))) if x)
    r.update({k: v for k, v in new.items() if v}, state=DONE)
    _write(ws, r["_row"], r, cols)
    wb.save(path)
    level = {"бачив сам": "спогад: бачив сам", "чув від інших": "спогад: переповідає"}.get(_fold(given.get("knows")),
                                                                                         "спогад: невідомо")
    print(f"№ {i}: відповідь записано. У реєстрі доказів походження — «{level}», рівень не вищий за «ймовірно».")


def close(path, i, why):
    wb, ws, cols = _open(path)
    r = _by_id(_rows(ws, cols), i)
    r["state"] = CLOSED
    r["why"] = "; ".join(x for x in (r["why"], f"закрито: {why}") if x)
    _write(ws, r["_row"], r, cols)
    wb.save(path)
    print(f"№ {i}: закрито — {why}")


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
    p = sub.add_parser("add", help="new questions"); p.add_argument("file")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--json"); g.add_argument("--from", dest="src")
    p = sub.add_parser("list", help="open questions, the most important first"); p.add_argument("file")
    p.add_argument("--whom", default=""); p.add_argument("--all", action="store_true", help="answered and closed too")
    p = sub.add_parser("sheet", help="the copy for the relative"); p.add_argument("file")
    p.add_argument("--whom", default=""); p.add_argument("--out", required=True)
    p.add_argument("--limit", type=int, default=5)
    p = sub.add_parser("answer", help="what was told"); p.add_argument("file")
    p.add_argument("--id", required=True); p.add_argument("--json", required=True)
    p = sub.add_parser("close", help="a question that is no longer needed"); p.add_argument("file")
    p.add_argument("--id", required=True); p.add_argument("--why", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "add":
        add(args.file, read_json(args.json, args.src))
    elif args.cmd == "list":
        show(args.file, args.whom, args.all)
    elif args.cmd == "sheet":
        if args.limit < 1:
            fail("--limit має бути не менше 1.")
        sheet(args.file, args.whom, args.out, args.limit)
    elif args.cmd == "answer":
        answer(args.file, args.id, read_json(args.json, None))
    else:
        close(args.file, args.id, args.why)
    return 0


if __name__ == "__main__":
    sys.exit(main())
