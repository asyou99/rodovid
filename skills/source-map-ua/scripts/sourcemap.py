#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.0"]
# ///
"""Source map as data: one row per record series, with its status.

  sourcemap.py init           <case>-карта-джерел.xlsx
  sourcemap.py add            <file> --from series.json      # list of rows
  sourcemap.py add            <file> --json '{"record": "…", "ref": "…", "status": "…"}'
  sourcemap.py update         <file> --ref "ДАЧО 679-1-10" --status "прочитано"
  sourcemap.py summary        <file> [--older-than 30]
  sourcemap.py archive-request <file> [--older-than 30]  # cases to order, with their checks
  sourcemap.py export-md      <file>                     # table for the case note
  sourcemap.py reconcile      <fs-list.txt> <archive-list.txt> [--archive-name ДАПО] [--json-out new.json]
                              # cases of the archive's own list that the FamilySearch list lacks

Row keys (English or Ukrainian): record / джерело, years / роки,
archive / архів, ref / шифр (ф.-оп.-спр.), online / онлайн (DGS / URL),
our_place / наше місце, status / статус, fs_checked / каталог familysearch,
duck_checked / duck inspector, archive_checked / скани архіву (dates of the
three checks, YYYY-MM-DD), note / примітка.

Statuses are only those of the source-map-ua skill: прочитано, переглянуто
опис, частково (зн. a–b), не відкривали, онлайн, потрібен вхід чи оплата,
онлайн немає → запит, не збереглося. «онлайн, потрібен вхід чи оплата» is for
a case whose exact address is known (in `online`) and which only the person can
open. «онлайн немає → запит» is accepted only with all three check
dates — the FamilySearch catalog, Duck Inspector and the archive's own
scans — none of them in the future. Unknown keys are rejected; a second
row for the same archive + reference is refused (change it with `update`).
`summary` shows checks older than N days; `archive-request` lists the cases
for the request and marks every check older than N days: re-run those
checks before the request is sent.

`reconcile` compares two plain-text lists, one case per line: the cases of
an archive found in the FamilySearch catalog, and the cases of the same
fonds in the archive's own описи or e-resource. A line starts with or
contains the reference («1011-1-123», «ф. 1011, оп. 1, спр. 123», «Р-2020-1-5»,
a range «спр. 63–65»); the rest of the line is kept as its description
(title, years, DGS or URL). It prints the cases on both lists, those only
in the archive's list, those only on FamilySearch, and pairs that match
only without the fond letter (Р, П, Н). `--json-out` writes the cases only
in the archive's list as rows «не відкривали» for `add --from`.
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

SHEET = "Карта джерел"
COLUMNS = [
    ("record", "Джерело", 30), ("years", "Роки", 12), ("archive", "Архів", 12),
    ("ref", "Шифр (ф.-оп.-спр.)", 18), ("online", "Онлайн (DGS / URL)", 30),
    ("our_place", "Наше місце?", 14), ("status", "Статус", 22),
    ("fs_checked", "Перевірено: каталог FamilySearch", 16),
    ("duck_checked", "Перевірено: Duck Inspector", 16),
    ("archive_checked", "Перевірено: скани архіву", 16), ("note", "Примітка", 40),
]
KEYS = [k for k, _, _ in COLUMNS]
TITLE = {k: t for k, t, _ in COLUMNS}
TITLE_TO_KEY = {t: k for k, t, _ in COLUMNS}
UA_KEYS = {"джерело": "record", "роки": "years", "архів": "archive", "шифр": "ref",
           "шифр (ф.-оп.-спр.)": "ref", "онлайн": "online", "наше місце": "our_place",
           "наше місце?": "our_place", "статус": "status", "каталог familysearch": "fs_checked",
           "duck inspector": "duck_checked", "скани архіву": "archive_checked", "примітка": "note"}
ALLOWED = set(KEYS) | set(UA_KEYS)
CHECKS = [("fs_checked", "каталог FamilySearch"), ("duck_checked", "Duck Inspector"),
          ("archive_checked", "власні скани архіву")]
REQUEST = "онлайн немає → запит"
LOCKED = "онлайн, потрібен вхід чи оплата"
STATUSES = ["прочитано", "переглянуто опис", "частково (зн. a–b)", "не відкривали", LOCKED, REQUEST,
            "не збереглося"]
FILL = {"прочитано": "E2EFDA", "частково": "FFF2CC", LOCKED: "DDEBF7", REQUEST: "F4CCCC", "не збереглося": "D9D9D9"}


class MapError(SystemExit):
    pass


def canon_status(raw) -> str:
    t = " ".join(str(raw or "").strip().split())
    low = t.lower().replace("->", "→").replace("—>", "→")
    low = re.sub(r"\s*→\s*", " → ", low)
    if low in ("прочитано", "переглянуто опис", "не відкривали", LOCKED, "не збереглося"):
        return low
    if low == REQUEST:
        return REQUEST
    if re.fullmatch(r"частково(\s*\(.*\))?", low):
        return t[0].lower() + t[1:] if t else t
    raise MapError(f"Статус «{raw}» не з переліку карти джерел: {', '.join(STATUSES)}.")


def _date(value, what):
    if value in (None, ""):
        return None
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value).strip()[:10])
    except ValueError:
        raise MapError(f"{what}: «{value}» — дата має бути у вигляді РРРР-ММ-ДД.")


def gate(r: dict, today=None):
    """Raise if a row may not carry its status; normalises status and dates."""
    today = today or dt.date.today()
    if not (r.get("record") or r.get("ref")):
        raise MapError(f"Рядок без назви джерела і шифру: {r}")
    r["status"] = canon_status(r.get("status"))
    for key, what in CHECKS:
        d = _date(r.get(key), what)
        if d and d > today:
            raise MapError(f"{what}: дата {d} ще не настала ({r.get('ref') or r.get('record')}).")
        if d:
            r[key] = d.isoformat()
    if r["status"] == LOCKED and not r.get("online"):
        raise MapError(f"«{LOCKED}»: впишіть в online точну адресу (сторінку справи чи DGS зі знімками).")
    if r["status"] == REQUEST:
        missing = [what for key, what in CHECKS if not r.get(key)]
        if missing:
            raise MapError(f"«{REQUEST}» лише після трьох перевірок; бракує дати: {', '.join(missing)} — "
                           f"{r.get('archive') or ''} {r.get('ref') or r.get('record')}".strip())


def _style_header(cell, width=None):
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="44546A")
    cell.alignment = Alignment(wrap_text=True, vertical="top")
    if width:
        cell.parent.column_dimensions[cell.column_letter].width = width


def init(path):
    wb = Workbook()
    ws = wb.active
    ws.title = SHEET
    for i, (_, title, width) in enumerate(COLUMNS, start=1):
        _style_header(ws.cell(row=1, column=i, value=title), width)
    ws.freeze_panes = "B2"
    legend = wb.create_sheet("Статуси")
    legend.append(["Статус", "Коли ставити"])
    for name, rule in [
        ("прочитано", "Справу прочитано на потрібні роки й місце."),
        ("переглянуто опис", "Відкрито опис/каталог: що є в справі, відомо; саму справу не читали."),
        ("частково (зн. a–b)", "Прочитано лише частину знімків; у дужках — які."),
        ("не відкривали", "Відомо, що справа є; ще не відкривали."),
        (LOCKED, "Точну адресу справи й знімків знайдено, але відкрити її може лише людина: свій обліковий "
                 "запис, передплата, читальний зал чи центр FamilySearch."),
        (REQUEST, "Онлайн немає за трьома перевірками (каталог FamilySearch, Duck Inspector, власні "
                  "скани архіву), з датою кожної. Перед запитом перевірити ще раз."),
        ("не збереглося", "Опис чи каталог прямо каже, що не збереглося."),
    ]:
        legend.append([name, rule])
    legend.column_dimensions["A"].width = 22
    legend.column_dimensions["B"].width = 100
    wb.save(path)


def require_file(path):
    if not os.path.exists(path):
        fail(f"Не знайдено: {path} — перевірте шлях або створіть карту командою init.")
    if os.path.isdir(path):
        fail(f"{path} — це тека, а потрібен файл .xlsx.")


def _open(path, create=False):
    if create and not os.path.exists(path):
        init(path)
    require_file(path)
    try:
        wb = load_workbook(path)
    except Exception as e:
        fail(f"Не вдалося відкрити {path} як книгу Excel (.xlsx): {type(e).__name__}.")
    if SHEET not in wb.sheetnames:
        fail(f"У файлі {path} немає аркуша «{SHEET}» — це не карта джерел.")
    ws = wb[SHEET]
    cmap = {}
    for col in range(1, ws.max_column + 1):
        key = TITLE_TO_KEY.get(str(ws.cell(row=1, column=col).value or "").strip())
        if key and key not in cmap:
            cmap[key] = col
    for key in KEYS:
        if key not in cmap:
            col = ws.max_column + 1
            _style_header(ws.cell(row=1, column=col, value=TITLE[key]), 16)
            cmap[key] = col
    return wb, ws, cmap


def _rows(ws, cmap):
    out = []
    for row in range(2, ws.max_row + 1):
        r = {k: ws.cell(row=row, column=c).value for k, c in cmap.items()}
        if any(v not in (None, "") for v in r.values()):
            out.append((row, r))
    return out


def _key(r) -> tuple:
    return tuple(" ".join(str(r.get(k) or "").lower().split()) for k in ("archive", "ref", "record"))


def _write(ws, row, r, cmap):
    for key, col in cmap.items():
        if key in r:
            ws.cell(row=row, column=col).value = r[key] if r[key] != "" else None
    status = str(r.get("status") or "")
    colour = next((c for s, c in FILL.items() if status.startswith(s)), None)
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.fill = PatternFill("solid", fgColor=colour) if colour else PatternFill()


def _norm_row(obj):
    if not isinstance(obj, dict):
        raise MapError(f"Кожен рядок — об'єкт JSON, а не {type(obj).__name__}: {obj}")
    bad = sorted(k for k in obj if str(k).strip().lower() not in ALLOWED)
    if bad:
        raise MapError(f"Невідомі поля {bad} — нічого не додано. Дозволено: {', '.join(KEYS)} "
                       f"(або українські назви: {', '.join(sorted(UA_KEYS))}).")
    return {UA_KEYS.get(str(k).strip().lower(), str(k).strip().lower()): v for k, v in obj.items()}


def add(path, rows, allow_duplicates=False):
    rows = [_norm_row(r) for r in rows]
    errors = []
    for r in rows:
        try:
            gate(r)
        except MapError as e:
            errors.append(str(e))
    if errors:
        raise MapError("Нічого не додано. Виправте:\n- " + "\n- ".join(errors))
    wb, ws, cmap = _open(path, create=True)
    existing = {_key(r): row for row, r in _rows(ws, cmap)}
    seen = set()
    for r in rows:
        k = _key(r)
        if not allow_duplicates and (k in existing or k in seen):
            errors.append(f"Ця справа вже є в карті: {r.get('archive') or ''} {r.get('ref') or r.get('record')} — "
                          "змініть її через `update`.")
        seen.add(k)
    if errors:
        raise MapError("Нічого не додано. Виправте:\n- " + "\n- ".join(errors))
    for r in rows:
        _write(ws, ws.max_row + 1, r, cmap)
    wb.save(path)
    print(f"Карта джерел: додано {len(rows)}, усього {len(_rows(ws, cmap))}")


def update(path, ref, archive, changes):
    changes = {k: v for k, v in changes.items() if v is not None}
    if not changes:
        raise MapError("Нічого змінювати: вкажіть хоча б одне поле (--status, --fs-checked, …).")
    wb, ws, cmap = _open(path)
    found = [(row, r) for row, r in _rows(ws, cmap)
             if " ".join(str(r.get("ref") or "").lower().split()) == " ".join(ref.lower().split())
             and (not archive or " ".join(str(r.get("archive") or "").lower().split())
                  == " ".join(archive.lower().split()))]
    if not found:
        raise MapError(f"У карті немає справи з шифром «{ref}»" + (f" ({archive})" if archive else "") + ".")
    if len(found) > 1:
        raise MapError(f"Шифр «{ref}» є в кількох рядках — додайте --archive.")
    row, r = found[0]
    r.update(changes)
    gate(r)
    _write(ws, row, r, cmap)
    wb.save(path)
    print(f"{r.get('archive') or ''} {ref}: змінено {', '.join(sorted(changes))}".strip())


def _stale(r, days, today):
    """Checks older than `days` (or missing) for one row."""
    out = []
    for key, what in CHECKS:
        d = _date(r.get(key), what)
        if d is None:
            out.append(f"{what}: не перевіряли")
        elif (today - d).days > days:
            out.append(f"{what}: {d.isoformat()} ({(today - d).days} дн. тому)")
    return out


def _label(r):
    return " ".join(x for x in (str(r.get("archive") or ""), str(r.get("ref") or "")) if x) or str(r.get("record"))


def summary(path, days, today=None):
    today = today or dt.date.today()
    wb, ws, cmap = _open(path)
    rows = [r for _, r in _rows(ws, cmap)]
    counts = {}
    for r in rows:
        s = str(r.get("status") or "?")
        s = "частково" if s.startswith("частково") else s
        counts[s] = counts.get(s, 0) + 1
    print(f"Серій у карті: {len(rows)} — " + ", ".join(f"{k}: {v}" for k, v in counts.items()))
    old = [(r, _stale(r, days, today)) for r in rows]
    old = [(r, s) for r, s in old if s and any(r.get(k) for k, _ in CHECKS)]
    if old:
        print(f"\nПеревірки, старші за {days} дн. або не всі три (справи з'являються онлайн):")
        for r, s in old:
            print(f"  {_label(r)} [{r.get('status')}]: " + "; ".join(s))
    unopened = [r for r in rows if r.get("status") == "не відкривали"]
    if unopened:
        print("\nЩе не відкривали:")
        for r in unopened:
            print(f"  {_label(r)} — {r.get('record') or ''} {r.get('years') or ''}".rstrip())
    locked = [r for r in rows if r.get("status") == LOCKED]
    if locked:
        print("\nВідкрити може лише людина (вхід чи оплата):")
        for r in locked:
            print(f"  {_label(r)} — {r.get('online') or ''}")
    bad = []
    for r in rows:
        try:
            gate(dict(r), today)
        except MapError as e:
            bad.append(str(e))
    if bad:
        print("\n⚠ Рядки, що не проходять перевірку (правлено вручну?):")
        for b in bad:
            print(f"  - {b}")


def archive_request(path, days, today=None) -> int:
    today = today or dt.date.today()
    wb, ws, cmap = _open(path)
    rows = [r for _, r in _rows(ws, cmap) if r.get("status") == REQUEST]
    if not rows:
        print(f"У карті немає справ зі статусом «{REQUEST}» — запитувати нічого.")
        return 0
    print(f"Справи для запиту ({len(rows)}):\n")
    print("| Архів | Шифр | Джерело | Роки | Каталог FamilySearch | Duck Inspector | Скани архіву | Примітка |")
    print("|---|---|---|---|---|---|---|---|")
    stale = []
    for r in rows:
        print("| " + " | ".join(str(r.get(k) or "—").replace("|", "/") for k in
                                ("archive", "ref", "record", "years", "fs_checked", "duck_checked",
                                 "archive_checked", "note")) + " |")
        s = _stale(r, days, today)
        if s:
            stale.append((r, s))
    if stale:
        print(f"\n⚠ Перевірки, старші за {days} дн. — повторіть їх перед надсиланням запиту "
              "і оновіть дати (`update --ref … --fs-checked … --duck-checked … --archive-checked …`):")
        for r, s in stale:
            print(f"  {_label(r)}: " + "; ".join(s))
        return 1
    print(f"\nУсі три перевірки кожної справи не старші за {days} дн.")
    return 0


def export_md(path):
    wb, ws, cmap = _open(path)
    print("| Record | Years | Archive ref (ф.-оп.-спр.) | Online (DGS / URL) | Covers our place? | Status | Checked |")
    print("|---|---|---|---|---|---|---|")
    for _, r in _rows(ws, cmap):
        checked = ", ".join(f"{what} {r[key]}" for key, what in CHECKS if r.get(key)) or "—"
        cells = [r.get("record"), r.get("years"), _label(r), r.get("online"), r.get("our_place"),
                 r.get("status"), checked]
        print("| " + " | ".join(str(c or "—").replace("|", "/").replace("\n", " ") for c in cells) + " |")


# --- reconcile: the FamilySearch list of an archive's cases against the archive's own list ---

_LETTER = r"(?:-?[а-яіїєґa-z](?!\w))?"
_LONG = re.compile(
    r"ф(?:онд)?\.?\s*(?P<pre>[РПНPH]\s*-?\s*)?(?P<f>\d+)\s*[,;]?\s*"
    r"оп(?:ис)?\.?\s*(?P<o>\d+" + _LETTER + r")\s*[,;]?\s*"
    r"спр(?:ава)?\.?\s*(?P<c>\d+" + _LETTER + r")(?:\s*(?:–|—|-|\.\.)\s*(?P<c2>\d+)(?![\w-]))?",
    re.I)
_SHORT = re.compile(
    r"(?<![\w-])(?P<pre>[РПНPHрпн]-?)?(?P<f>\d+)[-/](?P<o>\d+" + _LETTER + r")[-/]"
    r"(?P<c>\d+" + _LETTER + r")(?:\s*(?:–|—|\.\.)\s*(?P<c2>\d+))?(?![\w])")
# the next number of a list «спр. 33, 34 і 36–38»: not sheets, a date or a year
_NEXT = re.compile(
    r"\s*(?:[,;]|\s(?:і|й|та|и)\s)\s*(?:спр(?:ава|ави)?\.?\s*)?(?P<c>\d+" + _LETTER + r")"
    r"(?:\s*(?:–|—|-|\.\.)\s*(?P<c2>\d+))?(?![\w/-]|[.:]\d)"
    r"(?!\s*(?:арк|л\b|лл\b|зн|кадр|стор|стр|с\.|рр?\b|р[оі]к|гг?\b|год|док|шт|справ|№|"
    r"січ|лют|берез|квіт|трав|черв|лип|серп|верес|жовт|листоп|груд|"
    r"янв|фев|март|апр|ма[йя]\b|июн|июл|авг|сент|окт|нояб|дек))", re.I)
_LATIN = str.maketrans({"P": "Р", "H": "Н", "р": "Р", "п": "П", "н": "Н"})
_URL = re.compile(r"https?://\S+")


def _part(s: str) -> str:
    """'0012-а' → '12а': no leading zeros, no hyphen before a letter suffix."""
    m = re.fullmatch(r"0*(\d+)-?(\D?)", s.strip().lower())
    return (m.group(1) or "0") + m.group(2) if m else s.strip().lower()


def _span(case: str, last, shown: str) -> list:
    if not last:
        return [case]
    if not case.isdigit() or not int(case) < int(last) <= int(case) + 1000:
        raise MapError(f"Незрозумілий діапазон справ: «{shown}».")
    return [str(n) for n in range(int(case), int(last) + 1)]


def _is_year(m, before: str) -> bool:
    """«спр. 5, 1890–1895»: a year after the case, unless the cases themselves
    have such numbers («спр. 1890, 1891»)."""
    n, prev = int(re.match(r"\d+", m.group("c")).group(0)), int(re.match(r"\d+", before).group(0))
    return 1600 <= n <= 2030 and not prev < n <= prev + 50


def parse_ref_line(line: str):
    """One line of a case list → (refs, description) or None when it has no reference.

    Reference forms: «1011-1-123», «1011/1/123», «Р-2020-1-5», «ф. 1011, оп. 1, спр. 123»;
    a range of cases: «спр. 63–65», «1011-1-63–65» or «1011-1-63..65»; a list:
    «спр. 33, 34, 36–38»."""
    found = [m for m in (_LONG.search(line), _SHORT.search(line)) if m]
    if not found:
        return None
    m = min(found, key=lambda x: x.start())
    pre = re.sub(r"[\s-]", "", m.group("pre") or "").translate(_LATIN).upper()
    fond, opys, case = str(int(m.group("f"))), _part(m.group("o")), _part(m.group("c"))
    cases, end = _span(case, m.group("c2"), m.group(0)), m.end()
    while True:
        more = _NEXT.match(line, end)
        if not more or _is_year(more, cases[-1]):
            break
        cases += [c for c in _span(_part(more.group("c")), more.group("c2"), more.group(0).strip(" ,;"))
                  if c not in cases]
        end = more.end()
    desc = (line[:m.start()] + " " + line[end:]).strip(" \t|;,—–-")
    return [(pre, fond, opys, c) for c in cases], " ".join(desc.split())


def _ref(key) -> str:
    pre, fond, opys, case = key
    return f"{pre + '-' if pre else ''}{fond}-{opys}-{case}"


def read_case_list(path):
    """{key: description}, skipped lines. Blank lines and lines starting with # are ignored."""
    require_file(path)
    with open(path, encoding="utf-8-sig") as fh:
        lines = fh.read().splitlines()
    cases, skipped = {}, []
    for n, line in enumerate(lines, start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        try:
            parsed = parse_ref_line(line)
        except MapError as e:
            skipped.append(f"{path}:{n}: {e}")
            continue
        if parsed is None:
            skipped.append(f"{path}:{n}: {line.strip()[:80]}")
            continue
        keys, desc = parsed
        for k in keys:
            cases.setdefault(k, desc)
        other = [m.group(0) for m in (_LONG.search(desc), _SHORT.search(_URL.sub(" ", desc))) if m]
        if other:
            skipped.append(f"{path}:{n}: у рядку є ще один шифр («{other[0]}»), взято лише перший; "
                           "пишіть кожну справу окремим рядком")
    return cases, skipped


def reconcile(fs_path, archive_path, archive_name=None, json_out=None, today=None):
    today = today or dt.date.today()
    fs, skipped_fs = read_case_list(fs_path)
    ar, skipped_ar = read_case_list(archive_path)
    both = sorted(set(fs) & set(ar), key=_sort_key)
    only_ar = {k: v for k, v in ar.items() if k not in fs}
    only_fs = {k: v for k, v in fs.items() if k not in ar}
    by_number = {}
    for k in only_fs:
        by_number.setdefault(k[1:], []).append(k)
    letter = []
    for k in sorted(only_ar, key=_sort_key):
        twins = [t for t in by_number.get(k[1:], []) if t in only_fs]
        if twins:
            letter.append((k, twins[0]))
            del only_ar[k], only_fs[twins[0]]
    print(f"Звірка: у списку FamilySearch {len(fs)} справ, у списку архіву {len(ar)}.")
    print(f"Є в обох: {len(both)}.")

    def show(title, items):
        print(f"\n{title}: {len(items)}")
        for k in sorted(items, key=_sort_key):
            print(f"  {_ref(k)}" + (f" — {items[k]}" if items[k] else ""))

    show("Лише в архіві, немає у списку FamilySearch (кандидати: скани архіву або запит)", only_ar)
    show("Лише у FamilySearch, немає у списку архіву (опис неповний чи інший номер?)", only_fs)
    if letter:
        print(f"\nЗбіг лише без літери фонду (Р/П/Н) — перевірте номер фонду: {len(letter)}")
        for a, f in letter:
            print(f"  архів {_ref(a)} = FamilySearch {_ref(f)}")
    if skipped_fs or skipped_ar:
        print(f"\nРядки без шифру ф.-оп.-спр. або взяті не повністю: {len(skipped_fs) + len(skipped_ar)}")
        for s in skipped_fs + skipped_ar:
            print(f"  {s}")
    if json_out:
        rows = []
        for k in sorted(only_ar, key=_sort_key):
            url = _URL.search(only_ar[k] or "")
            title = " ".join(_URL.sub("", only_ar[k] or "").split()).strip(" ,;|")
            r = {"record": title or f"справа {_ref(k)}", "ref": _ref(k), "status": "не відкривали",
                 "note": f"немає у списку FamilySearch (звірка {today.isoformat()})"}
            if archive_name:
                r["archive"] = archive_name
            if url:
                r["online"] = url.group(0)
            rows.append(r)
        with open(json_out, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=1)
        print(f"\nРядків для `add --from {json_out}`: {len(rows)}.")


def _sort_key(k):
    def num(s):
        m = re.match(r"(\d+)(.*)", s)
        return (int(m.group(1)), m.group(2)) if m else (0, s)
    return (k[0], num(k[1]), num(k[2]), num(k[3]))


def read_json_arg(text=None, path=None):
    try:
        if path:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        if text is not None:
            return json.loads(text)
        return json.load(sys.stdin)
    except FileNotFoundError:
        fail(f"Не знайдено файл {path}.")
    except json.JSONDecodeError as e:
        fail(f"Не вдалося прочитати JSON: {e.msg}, рядок {e.lineno}, позиція {e.colno}.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("file")
    p = sub.add_parser("add"); p.add_argument("file")
    p.add_argument("--json"); p.add_argument("--from", dest="src")
    p.add_argument("--allow-duplicates", action="store_true")
    p = sub.add_parser("update", help="change one series, found by its reference")
    p.add_argument("file"); p.add_argument("--ref", required=True)
    p.add_argument("--archive", dest="u_archive_filter", help="archive, when the reference is not unique")
    for key in KEYS:
        if key not in ("ref", "archive"):
            p.add_argument("--" + key.replace("_", "-"), dest="u_" + key, metavar="TEXT")
    p = sub.add_parser("summary", help="statuses, old checks, unopened series")
    p.add_argument("file"); p.add_argument("--older-than", type=int, default=30, metavar="DAYS")
    p = sub.add_parser("archive-request", help="cases for an archive request, with their checks")
    p.add_argument("file"); p.add_argument("--older-than", type=int, default=30, metavar="DAYS")
    p = sub.add_parser("export-md", help="the source-map table for the case note")
    p.add_argument("file")
    p = sub.add_parser("reconcile", help="which cases of the archive's own list the FamilySearch list lacks")
    p.add_argument("fs_list", help="text file: the archive's cases found in the FamilySearch catalog")
    p.add_argument("archive_list", help="text file: the cases of the same fonds in the archive's описи")
    p.add_argument("--archive-name", help="archive for the rows of --json-out, e.g. ДАПО")
    p.add_argument("--json-out", metavar="FILE", help="write the cases only in the archive's list as rows")
    a = ap.parse_args(argv)
    if a.cmd == "init":
        init(a.file)
        print(f"Створено {a.file}")
    elif a.cmd == "add":
        data = read_json_arg(a.json, a.src)
        add(a.file, data if isinstance(data, list) else [data], a.allow_duplicates)
    elif a.cmd == "update":
        changes = {k[2:]: v for k, v in vars(a).items() if k.startswith("u_") and k != "u_archive_filter"}
        update(a.file, a.ref, a.u_archive_filter, changes)
    elif a.cmd == "summary":
        summary(a.file, a.older_than)
    elif a.cmd == "archive-request":
        raise SystemExit(archive_request(a.file, a.older_than))
    elif a.cmd == "reconcile":
        reconcile(a.fs_list, a.archive_list, a.archive_name, a.json_out)
    else:
        export_md(a.file)


if __name__ == "__main__":
    main()
