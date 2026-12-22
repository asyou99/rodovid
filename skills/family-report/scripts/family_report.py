#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = [
#   "openpyxl>=3.0", "pillow>=9", "reportlab>=4.0; python_version >= '3.10'",
#   "reportlab>=4.0,<5; python_version < '3.10'",
# ]
# ///
"""Family report from our Excel files: a PDF report, a large family tree
(PDF) and an interactive HTML page where every link opens its evidence.

  family_report.py init    рід-звіт.xlsx --ledger рід-докази.xlsx --title "Рід …"
  family_report.py from-ledger     рід-звіт.xlsx              # people of the ledger → «Люди»
  family_report.py documents       рід-звіт.xlsx              # its scans → «Документи»
  family_report.py import-mentions рід-звіт.xlsx "…особи, місця, розбіжності.xlsx" [--surname …]
  family_report.py mentions рід-звіт.xlsx [--person P003]     # groups of mentions still without a person
  family_report.py assign  рід-звіт.xlsx --person P003 --mentions M012,M013
  family_report.py add     рід-звіт.xlsx --sheet people|links|stories|documents|settings --from rows.json
  family_report.py check   рід-звіт.xlsx                      # what is missing or not backed (exit 1)
  family_report.py build   рід-звіт.xlsx --out звіт/ [--only html,pdf,tree] [--living name|hide|full]
                           [--for relatives]                  # a page for each person, evidence in its own file

The report workbook holds only what the ledger does not: who is who and in
which order to tell it. Sheets:
  «Звіт»      Поле | Значення: Назва, Підзаголовок, Початкова особа (P001),
              Уклав, Вступ, Реєстр доказів (path of the ledger xlsx),
              Не додавати з реєстру (names that from-ledger must leave out)
  «Люди»      ID, Повне ім'я, Дівоче прізвище, Стать (ч/ж), Народження,
              Місце народження, Смерть, Місце смерті, Стан / заняття,
              Жива людина (так/ні), Докази, Біографія, Світлина
  «Зв'язки»   Людина (ID), Зв'язок (батько / мати / подружжя), Хто це (ID),
              Природа (рідний / усиновлення / опіка), Докази, Примітка
  «Розповіді» №, Заголовок, Текст, Люди, Докази
  «Документи» №, Назва, Дата, Люди, Що тут, Де лежить, Посилання (one per
              line: «Анкета https://…»), Як отримати, Картинки (one per line:
              «файл | підпис»), Докази, Що ще з'ясувати
  «Згадки»    rows «Особи» of the transcription workbooks: M001 …, Людина (ID)

Evidence is cited by ID: E012 is a row of the ledger, M034 a row of «Згадки».
Levels are never typed in: a link has the level of the best ledger row that
states the kinship and passes the ledger's own gate; a mention in a
transcription gives at most «ймовірно»; no evidence means «гіпотеза».

Living people: «Жива людина» = так, or empty when no death is known and the
birth is not at least 110 years back, means the person is protected: by default
only the name is shown (--living hide leaves «Жива людина» instead of the name,
--living full shows everything: for the person's own copy).

The HTML needs only openpyxl; the two PDF files need reportlab. No network.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import signal
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "..", "evidence-ledger", "scripts"),
           os.path.join(HERE, "..", "..", "metric-index-search", "scripts")):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, os.path.abspath(_p))


def setup_console():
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
try:
    import ledger
    import record_dates
except ImportError:
    fail("Не знайдено ledger.py навички evidence-ledger або record_dates.py навички metric-index-search: "
         "запускайте скрипт із теки плагіна.")

SHEETS = OrderedDict([
    ("settings", ("Звіт", [("field", "Поле", 24), ("value", "Значення", 90)])),
    ("people", ("Люди", [
        ("id", "ID", 8), ("name", "Повне ім'я", 34), ("maiden", "Дівоче прізвище", 18), ("sex", "Стать", 8),
        ("birth", "Народження", 16), ("birth_place", "Місце народження", 24), ("death", "Смерть", 16),
        ("death_place", "Місце смерті", 24), ("occupation", "Стан / заняття", 24), ("living", "Жива людина", 10),
        ("evidence", "Докази", 24), ("bio", "Біографія", 70), ("photo", "Світлина", 26)])),
    ("links", ("Зв'язки", [
        ("person", "Людина (ID)", 14), ("relation", "Зв'язок", 14), ("relative", "Хто це (ID)", 14),
        ("nature", "Природа", 16), ("evidence", "Докази", 24), ("note", "Примітка", 60)])),
    ("stories", ("Розповіді", [
        ("order", "№", 6), ("title", "Заголовок", 36), ("text", "Текст", 100), ("people", "Люди", 20),
        ("evidence", "Докази", 24)])),
    ("mentions", ("Згадки", [
        ("id", "ID", 8), ("person", "Людина (ID)", 12), ("as_written", "Особа (як написано)", 34),
        ("who", "Хто це за текстом", 44), ("dates", "Дати", 22), ("places", "Місця", 26),
        ("document", "Документ", 34), ("page", "Сторінка (файл)", 26), ("level", "Рівень", 14),
        ("note", "Примітка", 40), ("fragment", "Фрагмент", 26), ("workbook", "Файл розшифровки", 34)])),
    ("documents", ("Документи", [
        ("id", "№", 8), ("title", "Назва", 36), ("date", "Дата", 16), ("people", "Люди", 20), ("what", "Що тут", 60),
        ("ref", "Де лежить", 36), ("link", "Посилання", 44), ("state", "Як отримати", 20),
        ("pictures", "Картинки", 44), ("evidence", "Докази", 20), ("todo", "Що ще з'ясувати", 40)])),
])
OPTIONAL = {"documents"}             # sheets that workbooks of older versions do not have
STATES = ["можна завантажити", "видно на сайті", "замовити в архіві", "удома", "не прочитано"]
PICTURE_FILES = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff")
ORIGINALS = "оригінали"              # folder next to the workbook: «Д08.jpg» is the original of document Д08
SKIP = "Не додавати з реєстру"
SETTINGS = ["Назва", "Підзаголовок", "Початкова особа", "Уклав", "Вступ", "Реєстр доказів", SKIP]
RELATIONS = {"батько": "батько", "father": "батько", "мати": "мати", "mother": "мати",
             "подружжя": "подружжя", "дружина": "подружжя", "чоловік": "подружжя", "spouse": "подружжя"}
NATURES = {"": "", "рідний": "рідний", "рідна": "рідний", "усиновлення": "усиновлення", "опіка": "опіка"}
SEXES = {"ч": "ч", "м": "ч", "m": "ч", "ж": "ж", "f": "ж", "": ""}
RANK = {"підтверджено": 3, "ймовірно": 2, "гіпотеза": 1}
CONFIRMED, PROBABLE, HYPOTHESIS = "підтверджено", "ймовірно", "гіпотеза"
FAMILY_HINT = ("Якщо хтось із родини особисто знав обох (батьки, діди), запитайте про це й запишіть у реєстр рядок "
               "з походженням «знає родина», а його ID — у «Докази» зв'язку.")
HISTORICAL_YEARS = 110
_EVIDENCE = re.compile(r"\b[EM]\d+\b")
_PERSON = re.compile(r"\bP\d+\b")
_LINK = re.compile(r"https?://\S+")
_YEAR = re.compile(r"(?<!\d)(1[4-9]\d\d|20\d\d)(?!\d)")
_TRANSCRIPTION = {"Особа (як написано)": "as_written", "Хто це за текстом": "who", "Дати": "dates", "Місця": "places",
                  "Документ": "document", "Сторінка (файл)": "page", "Рівень": "level", "Примітка": "note"}


# ------------------------------------------------------------------ workbook
def _text(v) -> str:
    return "" if v is None else str(v).strip()


def _sheet(wb, key):
    """The sheet; one that an older workbook lacks is made on the way."""
    name, columns = SHEETS[key]
    if name in wb.sheetnames:
        return wb[name]
    ws = wb.create_sheet(name)
    for i, (_, head, width) in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=i, value=head)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="44546A")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[cell.column_letter].width = width
    ws.freeze_panes = "A2"
    return ws


def init(path, ledger_path=None, title=None):
    if os.path.exists(path):
        fail(f"{path} вже існує — відкрийте його або виберіть іншу назву.")
    wb = Workbook()
    wb.remove(wb.active)
    for key in SHEETS:
        _sheet(wb, key)
    ws = wb[SHEETS["settings"][0]]
    given = {"Назва": title or "Родинний звіт", "Реєстр доказів": ledger_path or ""}
    for field in SETTINGS:
        ws.append([field, given.get(field) or None])
    wb.save(path)


def _open(path):
    if not os.path.exists(path):
        fail(f"Не знайдено: {path} — перевірте шлях до файлу або створіть його командою init.")
    try:
        wb = load_workbook(path)
    except Exception as e:
        fail(f"Не вдалося відкрити {path} як книгу Excel (.xlsx): {type(e).__name__}.")
    missing = [name for key, (name, _) in SHEETS.items() if name not in wb.sheetnames and key not in OPTIONAL]
    if missing:
        fail(f"У файлі {path} немає аркушів {', '.join(missing)} — це не файл звіту (створіть його командою init).")
    return wb


def _columns(ws, key) -> dict:
    heads = {_text(c.value): c.column for c in ws[1]}
    lost = [h for _, h, _ in SHEETS[key][1] if h not in heads]
    if lost:
        fail(f"На аркуші «{ws.title}» немає стовпців: {', '.join(lost)}.")
    return {k: heads[h] for k, h, _ in SHEETS[key][1]}


def _rows(wb, key) -> list:
    if key in OPTIONAL and SHEETS[key][0] not in wb.sheetnames:
        return []
    ws = wb[SHEETS[key][0]]
    cols = _columns(ws, key)
    out = []
    for n in range(2, ws.max_row + 1):
        row = {k: _text(ws.cell(row=n, column=c).value) for k, c in cols.items()}
        if any(row.values()):
            row["_row"] = n
            out.append(row)
    return out


def _append(wb, key, row: dict):
    ws = _sheet(wb, key)
    cols = _columns(ws, key)
    n = ws.max_row + 1
    for k, v in row.items():
        cell = ws.cell(row=n, column=cols[k], value=v if v != "" else None)
        cell.alignment = Alignment(wrap_text=True, vertical="top")


def _next(rows, letter) -> int:
    nums = [int(r["id"][1:]) for r in rows if re.fullmatch(letter + r"\d+", r["id"])]
    return max(nums or [0]) + 1


def _document_errors(d, people) -> list:
    out, what = [], d.get("id") or "документ"
    if not re.fullmatch(r"Д\d+", d.get("id", "")):
        out.append(f"{what}: номер документа має бути як Д01")
    if d.get("state") and d["state"].lower() not in STATES:
        out.append(f"{what}: «{d['state']}» — у «Як отримати» дозволено: {', '.join(STATES)}")
    lost = [i for i in _PERSON.findall(d.get("people", "")) if i not in people]
    if lost:
        out.append(f"{what}: немає людини {', '.join(lost)} на аркуші «Люди»")
    if d.get("link") and any(not _LINK.search(x) for x in _lines(d["link"])):
        out.append(f"{what}: кожен рядок «Посилання» має містити адресу https://…")
    return out


def _lines(text) -> list:
    return [x.strip() for x in str(text or "").split("\n") if x.strip()]


def links_of(text) -> list:
    """[(words, address)] from «Анкета https://…», one link per line."""
    out = []
    for line in _lines(text):
        m = _LINK.search(line)
        if m:
            words = (line[:m.start()] + " " + line[m.end():]).strip(" \t|:—–-")
            out.append((" ".join(words.split()) or "Відкрити оригінал", m.group(0)))
    return out


def pictures_of(text) -> list:
    """[(path, caption)] from «фрагменти/E001.png | Верх сторінки», one per line."""
    return [(p.strip(), " ".join(c.split()) or "Фрагмент") for p, _, c in (x.partition("|") for x in _lines(text))]


def add_rows(path, key, rows):
    """Add people, links, stories, documents or settings from JSON; nothing is
    written when any row has an unknown field or names an unknown person."""
    wb = _open(path)
    allowed = {k for k, _, _ in SHEETS[key][1]} | {h for _, h, _ in SHEETS[key][1]}
    by_head = {h: k for k, h, _ in SHEETS[key][1]}
    rows = rows if isinstance(rows, list) else [rows]
    clean, errors = [], []
    for r in rows:
        if not isinstance(r, dict):
            fail("Кожен рядок — це об'єкт JSON з полями.")
        bad = sorted(k for k in r if k not in allowed)
        if bad:
            errors.append(f"невідомі поля {', '.join(bad)} (дозволено: {', '.join(k for k, _, _ in SHEETS[key][1])})")
        clean.append({by_head.get(k, k): _text(v) if not isinstance(v, list) else
                      ("\n" if by_head.get(k, k) in ("link", "pictures") else ", ").join(map(str, v))
                      for k, v in r.items()})
    people = {p["id"] for p in _rows(wb, "people")}
    if key == "people":
        n = _next(_rows(wb, "people"), "P")
        for r in clean:
            if not r.get("name"):
                errors.append(f"людина без поля name: {r}")
            if not r.get("id"):
                r["id"], n = f"P{n:03d}", n + 1
            if r["id"] in people:
                errors.append(f"ID {r['id']} уже зайнятий")
            people.add(r["id"])
    if key == "links":
        for r in clean:
            for k in ("person", "relative"):
                if r.get(k) not in people:
                    errors.append(f"немає людини {r.get(k) or '(порожньо)'} на аркуші «Люди»")
            if r.get("relation", "").lower() not in RELATIONS:
                errors.append(f"зв'язок «{r.get('relation')}»: дозволено батько / мати / подружжя")
    if key == "documents":
        have = _rows(wb, "documents")
        taken, n = {d["id"] for d in have}, _next(have, "Д")
        for r in clean:
            if not r.get("title"):
                errors.append(f"документ без поля title: {r}")
            if not r.get("id"):
                r["id"], n = f"Д{n:02d}", n + 1
            if r["id"] in taken:
                errors.append(f"номер {r['id']} уже зайнятий")
            taken.add(r["id"])
            r["state"] = r.get("state", "").lower()
            errors += _document_errors(r, people)
    if errors:
        fail("Не додано нічого: " + "; ".join(errors))
    if key == "settings":
        ws = wb[SHEETS[key][0]]
        have = {r["field"]: r["_row"] for r in _rows(wb, key)}
        for r in clean:
            if r.get("field") in have:
                ws.cell(row=have[r["field"]], column=2, value=r.get("value") or None)
            else:
                _append(wb, key, r)
    else:
        for r in clean:
            _append(wb, key, r)
    wb.save(path)
    ids = ", ".join(r["id"] for r in clean if r.get("id"))
    print(f"Додано на «{SHEETS[key][0]}»: {len(clean)}" + (f" ({ids})" if ids else ""))


# -------------------------------------------------------------------- ledger
def settings_of(wb) -> dict:
    return {r["field"]: r["value"] for r in _rows(wb, "settings")}


def load_ledger(path, settings) -> dict:
    """{E ID: row} of the ledger named in «Звіт»; every row gets `_problem`
    (why it does not pass the ledger's gate) and `_base` (its folder)."""
    ref = settings.get("Реєстр доказів")
    if not ref:
        return {}
    base = os.path.dirname(os.path.abspath(path))
    full = ref if os.path.isabs(ref) else os.path.join(base, ref)
    if not os.path.exists(full):
        fail(f"Реєстр доказів «{ref}» не знайдено (шукали: {full}); виправте шлях на аркуші «Звіт».")
    out = {}
    folder = os.path.dirname(os.path.abspath(full))
    rows = [{k: _text(v) for k, v in r.items()} for r in ledger._rows(full)]
    for r in rows:
        r["_problem"], r["_base"] = ledger._gate_problem(r, folder, rows), folder
        out[r["id"]] = r
    return out


def life_dates(rows) -> tuple:
    """({"birth": row, "death": row}, rows with a date that name such an event
    only among others) from the ledger rows of one person."""
    found, mixed = {}, []
    for r in rows:
        if r["level"] not in RANK or not r["date"]:
            continue
        event = r["event"].strip()
        for field, words in (("birth", record_dates.BIRTH), ("death", record_dates.DEATH)):
            if re.match(words, event, re.I):
                found.setdefault(field, r)
                break
        else:
            if record_dates.is_birth(event) or record_dates.is_death(event):
                mixed.append(r)
    return found, mixed


def _names(text) -> set:
    return {" ".join(x.lower().split()) for x in re.split(r"[,;\n]", text) if x.strip()}


def from_ledger(path):
    """People named in the ledger that are not on «Люди» yet; for those who
    are there, the empty fields of birth and death. A filled field is never
    changed: a different date in the ledger is only shown."""
    wb = _open(path)
    settings = settings_of(wb)
    led = load_ledger(path, settings)
    if not led:
        fail("На аркуші «Звіт» не вказано «Реєстр доказів».")
    people, ws = _rows(wb, "people"), wb[SHEETS["people"][0]]
    cols, skip = _columns(ws, "people"), _names(settings.get(SKIP, ""))
    known, cited = {}, {}
    for p in people:
        known.setdefault(" ".join(p["name"].lower().split()), []).append(p)
        for eid in _EVIDENCE.findall(p["evidence"]):
            cited.setdefault(eid, []).append(p)
    n, added, kin, filled, differ, elsewhere, mixed = _next(people, "P"), [], [], [], [], [], []
    grouped = OrderedDict()
    for r in led.values():
        if r["person"]:
            grouped.setdefault(" ".join(r["person"].split()), []).append(r)

    def fill(p, dates):
        for field, r in dates.items():
            what = {"birth": "народження", "death": "смерть"}[field]
            if not p[field]:
                new = {field: r["date"]}
                if r["place"] and not p[field + "_place"]:
                    new[field + "_place"] = r["place"]
                if r["id"] not in _EVIDENCE.findall(p["evidence"]):
                    new["evidence"] = ", ".join(x for x in (p["evidence"], r["id"]) if x)
                for k, v in new.items():
                    p[k] = v
                    ws.cell(row=p["_row"], column=cols[k], value=v)
                filled.append(f"{p['id']} {p['name']}: {what} {r['date']}"
                              + (f", {r['place']}" if field + "_place" in new else "") + f" ({r['id']})")
            elif p[field] != r["date"] and not record_dates.same_date(p[field], r["date"]):
                differ.append(f"{p['id']} {p['name']}: {what} у звіті «{p[field]}», у реєстрі «{r['date']}» ({r['id']})")

    for name, rows in grouped.items():
        kin += [r for r in rows if ledger.is_kinship(r)]
        dates, several = life_dates(rows)
        mixed += several
        same = known.get(name.lower())
        if same:
            if len(same) == 1:
                fill(same[0], dates)
            elif dates:
                differ.append(f"{name}: у звіті {len(same)} людини з таким ім'ям "
                              f"({', '.join(p['id'] for p in same)}), дати з реєстру впишіть самі "
                              f"({', '.join(r['id'] for r in dates.values())})")
            continue
        if name.lower() in skip:
            continue
        owners = list(OrderedDict((p["id"], p) for r in rows for p in cited.get(r["id"], ())).values())
        if owners:
            elsewhere.append(f"{name} ({', '.join(r['id'] for r in rows)}): ці докази вже стоять у "
                             + ", ".join(f"{p['id']} {p['name']}" for p in owners))
            continue
        row = {"id": f"P{n:03d}", "name": name, "evidence": ", ".join(r["id"] for r in rows)}
        for field, r in dates.items():
            row[field], row[field + "_place"] = r["date"], r["place"]
        _append(wb, "people", row)
        added.append(f"{row['id']} {name}")
        n += 1
    wb.save(path)
    print(f"Додано людей: {len(added)}" + (":" if added else "."))
    for a in added:
        print("  " + a)
    for title, lines in (("Дописано порожні поля", filled),
                         ("Дати різняться, у звіті нічого не змінено", differ),
                         ("Не додано як нових людей", elsewhere),
                         ("Кілька подій в одному рядку реєстру, дату не взято (одна подія, один рядок)",
                          [f"{r['id']} {r['person']}: «{r['event']}», {r['date']}" for r in mixed])):
        if lines:
            print(f"{title} ({len(lines)}):")
            for line in lines:
                print("  " + line)
    if kin:
        print("Твердження про спорідненість — з них складіть «Зв'язки» (add --sheet links):")
        for r in kin:
            print(f"  {r['id']} [{r['level']}] {r['person']}: {r['claim']}")
    print("Перевірте тезок: одне ім'я в реєстрі може означати двох людей, а дві форми імені — одну. "
          f"Кого у звіті бути не повинно, впишіть через кому в поле «{SKIP}» на аркуші «Звіт».")


def documents_from_ledger(path):
    """A row on «Документи» for every record of the ledger that has a link or a
    saved fragment and stands in no document yet. One scan is one document."""
    wb = _open(path)
    led = load_ledger(path, settings_of(wb))
    if not led:
        fail("На аркуші «Звіт» не вказано «Реєстр доказів».")
    have, people = _rows(wb, "documents"), _rows(wb, "people")
    cited = {i for d in have for i in _EVIDENCE.findall(d["evidence"])}
    base, groups = os.path.dirname(os.path.abspath(path)), OrderedDict()
    for eid, r in led.items():
        shot = "" if r["fragment"].startswith(ledger.NO_FRAGMENT.strip()) else r["fragment"]
        if eid not in cited and r["level"] in RANK and (r["link"] or shot):
            groups.setdefault(r["link"] or (r["source"], r["image"]), []).append(dict(r, _shot=shot))
    n, added = _next(have, "Д"), []
    for rows in groups.values():
        ids, names = [r["id"] for r in rows], list(OrderedDict.fromkeys(r["person"] for r in rows if r["person"]))
        who = [p["id"] for p in people if set(ids) & set(_EVIDENCE.findall(p["evidence"]))
               or p["name"].lower() in {x.lower() for x in names}]
        shots = []
        for shot in OrderedDict.fromkeys(r["_shot"] for r in rows if r["_shot"]):
            full = shot if os.path.isabs(shot) else os.path.join(rows[0]["_base"], shot)
            try:
                shots.append(os.path.relpath(full, base).replace(os.sep, "/") if os.path.isfile(full) else shot)
            except ValueError:                     # another drive on Windows
                shots.append(full)
        event = next((r["event"] for r in rows if r["event"]), "")
        row = {"id": f"Д{n:02d}", "title": f"{event[:1].upper() + event[1:] or 'Запис'}: {', '.join(names)}".strip(": "),
               "date": next((r["date"] for r in rows if r["date"]), ""), "people": ", ".join(who),
               "what": "; ".join(f"{r['person']}: {r['claim']}".strip(": ") for r in rows),
               "ref": ", ".join(x for x in (rows[0]["source"], rows[0]["image"]) if x), "link": rows[0]["link"],
               "pictures": "\n".join(shots), "evidence": ", ".join(ids)}
        _append(wb, "documents", row)
        added.append(f"{row['id']} {row['title']} ({row['evidence']})")
        n += 1
    wb.save(path)
    print(f"Додано документів: {len(added)}" + (":" if added else "."))
    for a in added:
        print("  " + a)
    if added:
        print(f"Перевірте назви й заповніть «Як отримати» ({', '.join(STATES)}).")


# ------------------------------------------------------------------ mentions
def import_mentions(path, books, surnames=()):
    wb = _open(path)
    have = _rows(wb, "mentions")
    seen = {(r["as_written"], r["document"], r["page"]) for r in have}
    n, added, skipped = _next(have, "M"), 0, 0
    want = [s.lower() for s in surnames or ()]
    for book in books:
        if not os.path.exists(book):
            fail(f"Не знайдено: {book} — перевірте шлях до файлу.")
        try:
            src = load_workbook(book, read_only=True)
        except Exception as e:
            fail(f"Не вдалося відкрити {book} як книгу Excel (.xlsx): {type(e).__name__}.")
        if "Особи" not in src.sheetnames:
            fail(f"У файлі {book} немає аркуша «Особи» — це не файл розшифровки.")
        rows = list(src["Особи"].iter_rows(values_only=True))
        src.close()
        heads = [_text(h) for h in (rows[0] if rows else [])]
        if "Особа (як написано)" not in heads:
            fail(f"На аркуші «Особи» файлу {book} немає стовпця «Особа (як написано)».")
        for raw in rows[1:]:
            r = {_TRANSCRIPTION[h]: _text(v) for h, v in zip(heads, raw) if h in _TRANSCRIPTION}
            if not r.get("as_written"):
                continue
            if want and not any(w in (r["as_written"] + " " + r.get("who", "")).lower() for w in want):
                skipped += 1
                continue
            key = (r["as_written"], r.get("document", ""), r.get("page", ""))
            if key in seen:
                continue
            seen.add(key)
            r.update(id=f"M{n:03d}", workbook=os.path.basename(book))
            _append(wb, "mentions", r)
            n, added = n + 1, added + 1
    wb.save(path)
    print(f"Додано згадок: {added}" + (f"; інших прізвищ пропущено: {skipped}" if want else "") +
          ". Далі: `mentions` покаже групи, `assign` прив'яже їх до людей.")


def mentions(path, person=None, surnames=(), limit=60):
    wb = _open(path)
    rows = _rows(wb, "mentions")
    if person:
        rows = [r for r in rows if r["person"] == person]
        print(f"Згадки {person}: {len(rows)}")
        for r in rows:
            print(f"  {r['id']} {r['as_written']} — {r['who']} [{r['document']}, {r['page']}]")
        return
    want = [s.lower() for s in surnames or ()]
    free = [r for r in rows if not r["person"]
            and (not want or any(w in (r["as_written"] + " " + r["who"]).lower() for w in want))]
    groups = OrderedDict()
    for r in free:
        groups.setdefault(" ".join(sorted(re.findall(r"[^\W\d_]+", r["as_written"].lower()))), []).append(r)
    print(f"Згадок: {len(rows)}, без людини: {len(free)}, груп з однаковим написанням: {len(groups)}")
    for g in sorted(groups.values(), key=len, reverse=True)[:limit]:
        who = "; ".join(dict.fromkeys(r["who"] for r in g if r["who"]))
        print(f"  {g[0]['as_written']} ({len(g)}): {', '.join(r['id'] for r in g)} — {who[:160]}")
    if len(groups) > limit:
        print(f"  … ще груп: {len(groups) - limit} (--surname звузить список, --limit покаже більше)")
    print("Однакове написання не означає ту саму людину: перед `assign` звірте «Хто це за текстом».")


def assign(path, person, ids):
    wb = _open(path)
    if person not in {p["id"] for p in _rows(wb, "people")}:
        fail(f"Немає людини {person} на аркуші «Люди».")
    want = set(re.findall(r"M\d+", ids))
    rows = {r["id"]: r for r in _rows(wb, "mentions")}
    lost = sorted(want - set(rows))
    if lost or not want:
        fail(f"Немає таких згадок: {', '.join(lost) or ids}.")
    ws = wb[SHEETS["mentions"][0]]
    col = _columns(ws, "mentions")["person"]
    for i in want:
        ws.cell(row=rows[i]["_row"], column=col, value=person)
    wb.save(path)
    print(f"{person}: прив'язано згадок — {len(want)}")


# --------------------------------------------------------------------- model
def year(text):
    m = _YEAR.search(_text(text))
    return int(m.group(1)) if m else None


def nice_date(text) -> str:
    """1888-03-14 → 14.03.1888, 1888-03 → 03.1888; anything else as written."""
    return re.sub(r"(?<![\d-])(\d{4})-(\d\d)(?:-(\d\d))?(?![\d-])",
                  lambda m: ".".join(x for x in (m.group(3), m.group(2), m.group(1)) if x), _text(text))


def is_protected(p, today=None) -> bool:
    """Living, or perhaps living: shown by the name only."""
    flag = p["living"].lower()
    if flag in ("так", "yes", "жива", "живий"):
        return True
    if flag in ("ні", "no") or p["death"]:
        return False
    born = year(p["birth"])
    return born is None or born > (today or dt.date.today()).year - HISTORICAL_YEARS


class Report:
    """Everything the three outputs need, with the levels worked out."""

    def __init__(self, path, living="name"):
        wb = _open(path)
        self.path, self.living = path, living
        self.base = os.path.dirname(os.path.abspath(path))
        self.settings = settings_of(wb)
        self.ledger = load_ledger(path, self.settings)
        self.mentions = {r["id"]: r for r in _rows(wb, "mentions")}
        self.people = OrderedDict((p["id"], p) for p in _rows(wb, "people") if p["id"])
        self.all_people = _rows(wb, "people")
        self.links = _rows(wb, "links")
        self.stories = _rows(wb, "stories")
        self.documents = _rows(wb, "documents")
        self.problems, self.notes = [], []
        self.root = next(iter(_PERSON.findall(self.settings.get("Початкова особа", ""))), "")
        self._prepare()

    # evidence
    def evidence(self, text) -> list:
        return [i for i in dict.fromkeys(_EVIDENCE.findall(text or "")) if i in self.ledger or i in self.mentions]

    def level_of(self, eid) -> str:
        """What one piece of evidence is worth as such."""
        if eid in self.ledger:
            r = self.ledger[eid]
            if r["level"] == CONFIRMED and r["_problem"]:
                return PROBABLE
            return r["level"]
        lvl = self.mentions[eid]["level"].lower()
        return lvl if lvl in (HYPOTHESIS, "не знайдено") else PROBABLE

    def link_level(self, link) -> str:
        """The best evidence that states the kinship itself. A row about
        something else (a birth, a shared house) supports a hypothesis only."""
        best = HYPOTHESIS
        for eid in self.evidence(link["evidence"]):
            lvl = self.level_of(eid)
            if lvl not in RANK:
                continue
            if eid in self.ledger:
                r = self.ledger[eid]
                states = ledger.is_kinship(r) or (link["relation"] == "подружжя" and re.search(
                    r"шлюб|брак|вінч|marriage", f"{r['event']} {r['claim']}", re.I))
                lvl = lvl if states else HYPOTHESIS
            if RANK[lvl] > RANK[best]:
                best = lvl
        return best

    def _prepare(self):
        bad = self.problems.append
        seen = set()
        for p in self.all_people:
            if not p["id"]:
                bad(f"«Люди», рядок {p['_row']}: немає ID.")
            elif p["id"] in seen:
                bad(f"«Люди»: ID {p['id']} використано двічі.")
            seen.add(p["id"])
        undated = OrderedDict()
        for p in self.people.values():
            if not p["name"]:
                bad(f"{p['id']}: немає імені.")
            sex = p["sex"].lower()
            if sex not in SEXES:
                bad(f"{p['id']}: стать «{p['sex']}» — дозволено ч або ж.")
            p["sex"] = SEXES.get(sex, "")
            p["protected"] = is_protected(p)
            if p["protected"] and not p["living"]:
                self.notes.append(f"{p['id']} {p['name']}: невідомо, чи людина жива, тому показуємо лише ім'я; "
                                  f"впишіть «Жива людина»: так / ні.")
            self._unknown(p["id"] or "?", p["evidence"])
            p["evidence_ids"] = list(dict.fromkeys(
                self.evidence(p["evidence"]) + [m["id"] for m in self.mentions.values() if m["person"] == p["id"]]))
            for field, what, pattern in (("birth", "народження", record_dates.BIRTH),
                                         ("death", "смерті", record_dates.DEATH)):
                p[field + "_level"] = self._fact_level(p, field, pattern) if p[field] else ""
                if p[field] and not p[field + "_level"]:
                    undated.setdefault(what, []).append(f"{p['id']} {p['name']}")
        for what, who in undated.items():
            self.notes.append(f"Дата {what} без доказу ({len(who)}): {', '.join(who)}.")
        self._check_new_dates()
        good, pairs, bare = [], {}, []
        for link in self.links:
            where = f"«Зв'язки», рядок {link['_row']}"
            rel = RELATIONS.get(link["relation"].lower())
            if not rel:
                bad(f"{where}: зв'язок «{link['relation']}» — дозволено батько / мати / подружжя.")
                continue
            lost = [i or "(порожньо)" for i in (link["person"], link["relative"]) if i not in self.people]
            if lost:
                bad(f"{where}: немає людини {', '.join(lost)}.")
                continue
            if link["person"] == link["relative"]:
                bad(f"{where}: людина не може бути {rel} самій собі.")
                continue
            if link["nature"].lower() not in NATURES:
                bad(f"{where}: природа «{link['nature']}» — дозволено рідний / усиновлення / опіка.")
            link["relation"], link["nature"] = rel, NATURES.get(link["nature"].lower(), "")
            key = (rel, *sorted((link["person"], link["relative"]))) if rel == "подружжя" else \
                (rel, link["person"], link["relative"])
            if key in pairs:
                bad(f"{where}: той самий зв'язок уже є в рядку {pairs[key]}.")
                continue
            pairs[key] = link["_row"]
            self._unknown(where, link["evidence"])
            link["evidence_ids"] = self.evidence(link["evidence"])
            link["level"] = self.link_level(link)
            if not link["evidence_ids"]:
                bare.append(self._pair(link))
            for eid in link["evidence_ids"]:
                r = self.ledger.get(eid)
                if r and r["level"] == CONFIRMED and r["_problem"]:
                    self.notes.append(f"{eid}: «підтверджено» не проходить гейт реєстру, у звіті «ймовірно» "
                                      f"(`ledger.py check` скаже, чого бракує).")
                if r and not all(self._named(self.people[i], r) for i in (link["person"], link["relative"])):
                    self.notes.append(f"{where}: рядок {eid} («{r['person']}: {r['claim']}») не називає обох людей "
                                      f"({self._pair(link)}) — перевірте, чи це той доказ.")
            good.append(link)
        if bare:
            self.notes.append(f"Зв'язки без доказів, показано як «гіпотеза», у GEDCOM не потраплять ({len(bare)}): "
                              f"{'; '.join(bare)}. {FAMILY_HINT}")
        self.links = good
        self.parents, self.children, self.spouses = {}, {}, {}
        for link in good:
            a, b = link["person"], link["relative"]
            if link["relation"] == "подружжя":
                self.spouses.setdefault(a, []).append((b, link))
                self.spouses.setdefault(b, []).append((a, link))
            else:
                self.parents.setdefault(a, []).append((b, link))
                self.children.setdefault(b, []).append((a, link))
        for pid, ps in self.parents.items():
            for rel in ("батько", "мати"):
                n = [b for b, l in ps if l["relation"] == rel and l["nature"] in ("", "рідний")]
                if len(n) > 1:
                    self.notes.append(f"{pid} {self.people[pid]['name']}: кілька людей записано як {rel} "
                                      f"({', '.join(n)}) — лишіть одного або позначте природу зв'язку.")
        self._check_years()
        if self._circle():
            bad(f"«Зв'язки»: людина виходить предком самої себе ({self._circle()}).")
        if not self.people:
            bad("На аркуші «Люди» нікого немає.")
        elif not self.root:
            bad("На аркуші «Звіт» не вказано «Початкова особа» (ID, наприклад P001).")
        elif self.root not in self.people:
            bad(f"Початкової особи {self.root} немає на аркуші «Люди».")
        for s in self.stories:
            self._unknown(f"Розповідь «{s['title']}»", s["evidence"])
            s["evidence_ids"] = self.evidence(s["evidence"])
            ids = _PERSON.findall(s["people"])
            s["people_ids"] = [i for i in ids if i in self.people]
            for i in ids:
                if i not in self.people:
                    bad(f"Розповідь «{s['title']}»: немає людини {i}.")
            if not s["evidence_ids"]:
                self.notes.append(f"Розповідь «{s['title']}» — без доказів, у звіті позначено «родинний переказ».")
        self.stories.sort(key=lambda s: (float(s["order"]) if re.fullmatch(r"\d+(\.\d+)?", s["order"]) else 1e9))
        self._prepare_documents()
        self.notes = list(dict.fromkeys(self.notes))

    def _prepare_documents(self):
        seen, own = set(), os.path.join(self.base, ORIGINALS)
        files = sorted(os.listdir(own)) if os.path.isdir(own) else []
        used, unknown = set(), []
        for d in self.documents:
            what = d["id"] or f"«Документи», рядок {d['_row']}"
            self.problems += _document_errors(d, self.people)
            if d["id"] in seen:
                self.problems.append(f"«Документи»: номер {what} використано двічі.")
            seen.add(d["id"])
            self._unknown(what, d["evidence"])
            d["evidence_ids"], d["state"] = self.evidence(d["evidence"]), d["state"].lower()
            d["people_ids"] = [i for i in dict.fromkeys(_PERSON.findall(d["people"])) if i in self.people]
            d["links"] = links_of(d["link"])
            # «Д08.jpg», «д08 анкета.png», also with a Latin D
            mine = [f for f in files if d["id"] and re.match(rf"[ДдDd]{d['id'][1:]}(?!\d)", f)]
            used.update(mine)
            d["original"] = bool(mine)
            d["shots"] = [(os.path.join(own, f), "Оригінал") for f in mine if f.lower().endswith(PICTURE_FILES)]
            if len(d["shots"]) < len(mine):
                self.notes.append(f"{what}: оригінал не є картинкою ({', '.join(f for f in mine if not f.lower().endswith(PICTURE_FILES))}), "
                                  f"на сторінці його не видно; додайте ще й картинку.")
            for ref, caption in pictures_of(d["pictures"]):
                full = self.file_of(ref)
                if full:
                    d["shots"].append((full, caption))
                else:
                    self.notes.append(f"{what}: немає файлу картинки «{ref}».")
            if not d["state"] and not mine:
                unknown.append(d["id"])
            if d["people_ids"] and any(self.people[i]["protected"] for i in d["people_ids"]):
                self.notes.append(f"{what}: серед людей є жива або можливо жива — перевірте, що на картинках немає "
                                  f"відомостей про неї.")
        if unknown:
            self.notes.append(f"Документи, де не заповнено «Як отримати» ({len(unknown)}): {', '.join(unknown)}.")
        spare = [f for f in files if f not in used and not f.startswith(".")]
        if spare:
            self.notes.append(f"Файли в теці «{ORIGINALS}», номер яких не збігається з жодним документом: {', '.join(spare)}.")

    @staticmethod
    def _named(p, row) -> bool:
        """Does the ledger row name this person? By the first letters of the
        given name: enough to notice a wrong ID, not a proof."""
        stem = p["name"].lower()[:3]
        return any(w.startswith(stem) for w in re.findall(
            r"[^\W\d_]+", f"{row['person']} {row['claim']} {row['transcript']} {row['reasoning']}".lower()))

    def _pair(self, link):
        return f"{self.people[link['person']]['name']} ← {link['relation']} {self.people[link['relative']]['name']}"

    def _unknown(self, where, text):
        lost = [i for i in dict.fromkeys(_EVIDENCE.findall(text or ""))
                if i not in self.ledger and i not in self.mentions]
        if lost:
            self.problems.append(f"{where}: немає доказів {', '.join(lost)} ні в реєстрі, ні в «Згадках».")

    def _fact_level(self, p, field, pattern):
        """The level of a date: only evidence about this event in this year
        counts, so that a child's baptism does not prove the father's birth."""
        best, when = "", year(p[field])
        for eid in p["evidence_ids"]:
            lvl = self.level_of(eid)
            if lvl not in RANK:
                continue
            if eid in self.ledger:
                r = self.ledger[eid]
                if not re.search(pattern, f"{r['event']} {r['claim']}", re.I) or \
                        when not in (year(r["date"]), year(r["claim"])):
                    continue
            elif str(when) not in self.mentions[eid]["dates"]:
                continue
            if when is None:
                continue
            if RANK[lvl] > RANK.get(best, 0):
                best = lvl
        return best

    def _check_new_dates(self):
        """The ledger has a birth or a death that «Люди» does not show yet."""
        same = {}
        for p in self.people.values():
            same.setdefault(" ".join(p["name"].lower().split()), []).append(p)
        rows = {}
        for r in self.ledger.values():
            rows.setdefault(" ".join(r["person"].lower().split()), []).append(r)
        waiting = [f"{p['id']} {p['name']} ({', '.join(new)})" for name, ps in same.items() if len(ps) == 1
                   for p in ps for new in [[r["id"] for f, r in life_dates(rows.get(name, ()))[0].items() if not p[f]]]
                   if new]
        if waiting:
            self.notes.append(f"У реєстрі є дати, яких немає у звіті ({len(waiting)}): {'; '.join(waiting)}. "
                              f"Їх допише `from-ledger`.")

    def _check_years(self):
        for link in self.links:
            a, b = self.people[link["person"]], self.people[link["relative"]]
            ya, yb = year(a["birth"]), year(b["birth"])
            if link["relation"] == "подружжя" or not ya or link["nature"] not in ("", "рідний"):
                continue
            if yb and not 13 <= ya - yb <= 75:
                self.notes.append(f"{self._pair(link)}: різниця років народження {ya - yb} — перевірте.")
            died = year(b["death"])
            if died and ya > died + (1 if link["relation"] == "батько" else 0):
                self.notes.append(f"{self._pair(link)}: народження {ya} після смерті ({died}) — перевірте.")

    def _circle(self):
        state = {}
        for start in self.people:
            stack = [(start, iter(self.parents.get(start, ())))] if start not in state else []
            state.setdefault(start, 1)
            while stack:
                node, it = stack[-1]
                nxt = next(it, None)
                if nxt is None:
                    state[node] = 2
                    stack.pop()
                elif state.get(nxt[0]) == 1:
                    return nxt[0]
                elif nxt[0] not in state:
                    state[nxt[0]] = 1
                    stack.append((nxt[0], iter(self.parents.get(nxt[0], ()))))
        return ""

    # what is shown
    def shown_name(self, pid) -> str:
        p = self.people[pid]
        return "Жива людина" if p["protected"] and self.living == "hide" else p["name"]

    def details(self, pid) -> bool:
        return not self.people[pid]["protected"] or self.living == "full"

    def shown_stories(self) -> list:
        """Stories that name a protected person are left out of the copy
        without names; build() lists them."""
        if self.living != "hide":
            return self.stories
        return [s for s in self.stories if not any(self.people[i]["protected"] for i in s["people_ids"])]

    def shown_documents(self) -> list:
        """Documents of protected people only are never shown; the copy without
        names leaves out every document that names one."""
        if self.living == "full":
            return self.documents
        rule = any if self.living == "hide" else all
        return [d for d in self.documents
                if not (d["people_ids"] and rule(self.people[i]["protected"] for i in d["people_ids"]))]

    def generations(self) -> dict:
        """{person ID: generation}: 0 for the root, 1 for the parents, −1 for
        the children. Only people joined to the root."""
        gen, todo = {self.root: 0}, [self.root]
        while todo:
            cur = todo.pop(0)
            near = [(b, 1) for b, _ in self.parents.get(cur, ())] + [(c, -1) for c, _ in self.children.get(cur, ())] \
                + [(s, 0) for s, _ in self.spouses.get(cur, ())]
            for other, step in near:
                if other not in gen:
                    gen[other] = gen[cur] + step
                    todo.append(other)
        return gen

    def used_evidence(self, stories=None) -> list:
        """Evidence IDs in the order they are first needed; nothing that is
        cited only for a protected person."""
        out = []
        for pid in self.people:
            if self.details(pid):
                out += self.people[pid]["evidence_ids"]
        for link in self.links:
            if self.details(link["person"]) and self.details(link["relative"]):
                out += link["evidence_ids"]
        for s in stories if stories is not None else self.shown_stories():
            out += s["evidence_ids"]
        for d in self.shown_documents():
            if all(self.details(i) for i in d["people_ids"]):
                out += d["evidence_ids"]
        order = {i: n for n, i in enumerate(list(self.ledger) + list(self.mentions))}
        return sorted(dict.fromkeys(out), key=order.get)

    def file_of(self, ref, base=None):
        """The picture a cell names, if it is there: next to the ledger or the
        report workbook."""
        if not ref or ref.startswith(ledger.NO_FRAGMENT.strip()):
            return None
        tried = [ref] if os.path.isabs(ref) else [os.path.join(b, ref) for b in (base, self.base) if b]
        return next((t for t in tried if os.path.isfile(t)), None)

    def card(self, eid) -> dict:
        """One piece of evidence in the words of the report."""
        if eid in self.ledger:
            r = self.ledger[eid]
            return {"id": eid, "title": f"{r['person']}: {r['claim']}".strip(": "), "level": self.level_of(eid),
                    "ratings": [(ledger.RATINGS[k], r[k]) for k in ledger.RATINGS if r.get(k)],
                    "date": nice_date(r["date"]), "place": r["place"],
                    "source": r["source"], "image": r["image"], "link": r["link"],
                    "transcript": r["transcript"], "reasoning": r["reasoning"], "candidates": r["candidates"],
                    "origin": r["origin"], "checked": r["checked_by"],
                    "file": self.file_of(r["fragment"], r["_base"])}
        m = self.mentions[eid]
        return {"id": eid, "title": m["as_written"], "level": self.level_of(eid), "ratings": [],
                "date": m["dates"], "place": m["places"], "source": m["document"], "image": m["page"], "link": "",
                "transcript": "", "reasoning": m["who"], "candidates": "", "origin": "", "checked": "",
                "file": self.file_of(m["fragment"])}


# -------------------------------------------------------------------- output
def check(path) -> int:
    rep = Report(path)
    levels = {lv: sum(l["level"] == lv for l in rep.links) for lv in RANK}
    print(f"Людей: {len(rep.people)}, зв'язків: {len(rep.links)} ("
          + ", ".join(f"{k}: {v}" for k, v in levels.items()) + f"), розповідей: {len(rep.stories)}")
    if rep.root in rep.people:
        out = [i for i in rep.people if i not in rep.generations()]
        if out:
            print(f"Не з'єднані з початковою особою ({len(out)}), у дереві їх не буде: "
                  + ", ".join(f"{i} {rep.people[i]['name']}" for i in out))
    if rep.notes:
        print(f"Зверніть увагу ({len(rep.notes)}):")
        for line in rep.notes:
            print("  - " + line)
    if rep.problems:
        print(f"Треба виправити ({len(rep.problems)}):")
        for line in rep.problems:
            print("  - " + line)
        return 1
    print("Файл звіту узгоджений: можна запускати build.")
    return 0


def build(path, out, only, living, reader="research"):
    rep = Report(path, living)
    if rep.problems:
        fail(f"Звіт не зібрано, треба виправити ({len(rep.problems)}): " + " ".join(rep.problems[:5]) +
             (" …" if len(rep.problems) > 5 else "") + " Усе покаже `check`.")
    os.makedirs(out, exist_ok=True)
    from report_tree import Tree
    made = []
    tree = Tree(rep)
    if "html" in only:
        import report_html
        made.append(report_html.write(rep, tree, os.path.join(out, "родинне-дерево.html")))
    if "pdf" in only or "tree" in only:
        import report_pdf
        fonts = report_pdf.register_fonts(fail)
        if "tree" in only:
            made.append(report_pdf.write_tree(rep, tree, os.path.join(out, "велике-дерево.pdf"), fonts))
        if "pdf" in only:
            target = os.path.join(out, "родинний-звіт.pdf")
            if reader == "relatives":
                made.append(report_pdf.write_family_book(rep, tree, target, fonts))
                if rep.used_evidence():
                    made.append(report_pdf.write_evidence(rep, os.path.join(out, "докази.pdf"), fonts))
            else:
                made.append(report_pdf.write_report(rep, tree, target, fonts))
    print("Створено: " + ", ".join(made))
    guarded = [p for p in rep.people.values() if p["protected"]]
    if guarded and living != "full":
        how = "без імен" if living == "hide" else "лише ім'я"
        print(f"Живі або можливо живі люди ({len(guarded)}) — {how}: "
              + ", ".join(f"{p['id']} {p['name']}" for p in guarded))
    elif guarded:
        print(f"⚠ Повні відомості про {len(guarded)} живих або можливо живих людей: копія лише для вас, не для "
              "публікації.")
    left = len(rep.stories) - len(rep.shown_stories())
    if left:
        print(f"Розповідей, де названо живих людей, пропущено: {left}.")
    left = len(rep.documents) - len(rep.shown_documents())
    if left:
        print(f"Документів, де названо живих людей, пропущено: {left}.")
    lost = [i for i in rep.used_evidence() if (rep.ledger.get(i) or rep.mentions.get(i)).get("fragment")
            and not rep.card(i)["file"] and not (rep.ledger.get(i) or rep.mentions[i])["fragment"].startswith(
                ledger.NO_FRAGMENT.strip())]
    if lost:
        print(f"⚠ Файл фрагмента не знайдено: {', '.join(lost)}.")
    if rep.notes:
        print(f"Зауважень до даних: {len(rep.notes)} — `check` їх покаже.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="an empty report workbook"); p.add_argument("file")
    p.add_argument("--ledger", help="evidence ledger (.xlsx), path relative to the report workbook")
    p.add_argument("--title")
    p = sub.add_parser("from-ledger", help="people named in the ledger → «Люди»"); p.add_argument("file")
    p = sub.add_parser("documents", help="records of the ledger with a link or a fragment → «Документи»")
    p.add_argument("file")
    p = sub.add_parser("import-mentions", help="rows «Особи» of transcription workbooks → «Згадки»")
    p.add_argument("file"); p.add_argument("books", nargs="+")
    p.add_argument("--surname", action="append", help="only rows with this text in the name or description")
    p = sub.add_parser("mentions", help="mentions without a person, grouped by spelling"); p.add_argument("file")
    p.add_argument("--person", help="mentions of this person")
    p.add_argument("--surname", action="append", help="only groups with this text in the name or description")
    p.add_argument("--limit", type=int, default=60, help="how many groups to show (default 60)")
    p = sub.add_parser("assign", help="these mentions are this person"); p.add_argument("file")
    p.add_argument("--person", required=True); p.add_argument("--mentions", required=True)
    p = sub.add_parser("add", help="rows from JSON"); p.add_argument("file")
    p.add_argument("--sheet", required=True, choices=["people", "links", "stories", "documents", "settings"])
    p.add_argument("--json"); p.add_argument("--from", dest="src")
    p = sub.add_parser("check", help="what is missing or not backed (exit 1 if the report cannot be built)")
    p.add_argument("file")
    p = sub.add_parser("build", help="write the report files"); p.add_argument("file")
    p.add_argument("--out", required=True, help="folder for the files")
    p.add_argument("--only", default="html,pdf,tree", help="any of html,pdf,tree (default: all)")
    p.add_argument("--living", choices=["name", "hide", "full"], default="name",
                   help="living people: name only / not named / everything")
    p.add_argument("--for", dest="reader", choices=["research", "relatives"], default="research",
                   help="relatives: a page for each person, the evidence in a file of its own")
    a = ap.parse_args(argv)
    if a.cmd == "init":
        init(a.file, a.ledger, a.title); print(f"Створено {a.file}")
    elif a.cmd == "from-ledger":
        from_ledger(a.file)
    elif a.cmd == "documents":
        documents_from_ledger(a.file)
    elif a.cmd == "import-mentions":
        import_mentions(a.file, a.books, a.surname)
    elif a.cmd == "mentions":
        mentions(a.file, a.person, a.surname, a.limit)
    elif a.cmd == "assign":
        assign(a.file, a.person, a.mentions)
    elif a.cmd == "add":
        add_rows(a.file, a.sheet, ledger.read_json_arg(a.json, a.src))
    elif a.cmd == "check":
        raise SystemExit(check(a.file))
    else:
        only = {x.strip() for x in a.only.split(",") if x.strip()}
        if not only or only - {"html", "pdf", "tree"}:
            fail(f"--only {a.only}: дозволено html, pdf, tree через кому.")
        build(a.file, a.out, only, a.living, a.reader)


if __name__ == "__main__":
    main()
