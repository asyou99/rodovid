#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.0"]
# ///
"""The family tree as a GEDCOM 5.5.1 file for other programs and sites.

  gedcom_export.py build рід-звіт.xlsx --out рід.ged [--living name|hide] [--only-confirmed]
  gedcom_export.py check рід.ged                # structure of a file: levels, pointers, line lengths

The input is the report workbook of family_report.py with its ledger; nothing
is typed in twice. What goes into the file:
  - links rated «підтверджено» or «ймовірно» (--only-confirmed: the first
    only); hypotheses stay out, and people joined to the first person only by
    a hypothesis stay out with them — the script names them;
  - dates and places of birth, death and marriage that have evidence of their
    own; the others are listed, or added with --with-unsourced and the note
    «без доказу»;
  - sources: every fact and link carries its ledger row — source, image, link,
    transcription, level — and QUAY by the kind of source, not by our level;
  - living and possibly living people by name only (--living hide: «Жива
    людина»), without dates, places, sources or notes.

Dates stay as the record has them. Before February 1918 they are in the old
style; the event gets a note about it. --julian marks them with @#DJULIAN@, as
the standard asks: some sites then show an empty date.

The file is written on this computer only; uploading it anywhere is the
person's decision.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "..", "metric-index-search", "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, os.path.abspath(_p))
import family_report as fr  # noqa: E402
from family_report import CONFIRMED, FAMILY_HINT, PROBABLE, fail, ledger  # noqa: E402
from rodovid_common import person_checked, person_parts, same_surname, tokens  # noqa: E402

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
QUAY = {"оригінал": "3", "копія": "2", "витяг": "2", "знає родина": "1", "звіт": "1", "індекс": "1", "чуже дерево": "0"}
OLD_STYLE = "Дата як у записі; до лютого 1918 року записи велися за старим стилем."
NEW_STYLE_FROM = (1918, 2, 14)
MAX_LINE = 255          # characters of a whole line in GEDCOM 5.5.1
PIECE = 200
NATURE = {"рідний": "birth", "усиновлення": "adopted", "опіка": "foster"}


# -------------------------------------------------------------------- dates
def _day(y, m, d):
    try:
        dt.date(y, m, d)
        return f"{d} {MONTHS[m - 1]} {y}"
    except ValueError:
        return f"{d} {MONTHS[m - 1]} {y}" if (m, d) == (2, 29) and y % 4 == 0 else None    # 29.02.1900, old style


def one_date(text):
    """(GEDCOM date, (y, m, d) or None) for one plain date, or (None, None)."""
    t = text.strip().rstrip(".").replace(" р", "").strip()
    m = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", t)
    if m:
        y, mo, d = map(int, m.groups())
        g = _day(y, mo, d) if 1 <= mo <= 12 else None
        return (g, (y, mo, d)) if g else (None, None)
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", t)
    if m:
        d, mo, y = map(int, m.groups())
        g = _day(y, mo, d) if 1 <= mo <= 12 else None
        return (g, (y, mo, d)) if g else (None, None)
    m = re.fullmatch(r"(\d{4})-(\d\d)", t) or re.fullmatch(r"(?P<m>\d{1,2})\.(?P<y>\d{4})", t)
    if m:
        y, mo = (int(m.group("y")), int(m.group("m"))) if m.groupdict() else map(int, m.groups())
        return (f"{MONTHS[mo - 1]} {y}", None) if 1 <= mo <= 12 else (None, None)
    return (t, None) if re.fullmatch(r"\d{4}", t) else (None, None)


def gedcom_date(text, julian=False):
    """(DATE value or None, True when the day is old style). Nothing is made
    up: a text that does not fit becomes a date phrase in brackets."""
    t = " ".join(str(text or "").split())
    if not t:
        return None, False
    low = t.lower()
    for pattern, tag in ((r"(?:≈|~|бл\.?|близько|прибл\.?|приблизно|около|ок\.)\s*(.+)", "ABT"),
                         (r"(?:до|раніше|перед)\s+(.+)", "BEF"), (r"(?:після|пізніше|по)\s+(.+)", "AFT")):
        m = re.fullmatch(pattern, low)
        if m:
            g, _ = one_date(m.group(1))
            return (f"{tag} {g}", False) if g else (f"({t})", False)
    m = re.fullmatch(r"(\d{4})\s*(?:-|–|—|/|або|чи)\s*(\d{4})", low)
    if m and m.group(1) < m.group(2):
        return f"BET {m.group(1)} AND {m.group(2)}", False
    g, ymd = one_date(low)
    if not g:
        return f"({t})", False
    old = bool(ymd and ymd < NEW_STYLE_FROM)
    return (f"@#DJULIAN@ {g}" if old and julian else g), old


# -------------------------------------------------------------------- names
def split_name(name):
    """(given and patronymic, surname) in the order GEDCOM wants."""
    words = tokens(name)
    given, patr, surname = person_parts(name)
    if not surname and len(words) > 1:
        surname = next((w for w in reversed(words) if w not in (given, patr)), "")
    rest = [w for w in words if w != surname]
    return " ".join(rest), surname


def name_lines(rep, pid) -> list:
    p = rep.people[pid]
    if p["protected"] and rep.living == "hide":
        return [(1, "NAME", "Жива людина //")]
    first, surname = split_name(p["name"])
    full = lambda s: f"{first} /{s}/".strip()                                               # noqa: E731
    if p["protected"]:
        return [(1, "NAME", full(surname))]
    maiden = p["maiden"]
    if maiden and maiden.lower() != surname.lower():
        out = [(1, "NAME", full(maiden)), (2, "TYPE", "birth")]
        return out + ([(1, "NAME", full(surname)), (2, "TYPE", "married")] if surname else [])
    husbands = [split_name(rep.people[s]["name"])[1] for s, _ in rep.spouses.get(pid, ())]
    if not maiden and p["sex"] == "ж" and surname and any(h and same_surname(surname, h) for h in husbands):
        return [(1, "NAME", full(surname)), (2, "TYPE", "married")]
    return [(1, "NAME", full(surname))]


# --------------------------------------------------------------------- file
class Gedcom:
    def __init__(self, rep, julian=False, only_confirmed=False, unsourced=False):
        self.rep, self.julian, self.unsourced = rep, julian, unsourced
        self.levels = (CONFIRMED,) if only_confirmed else (CONFIRMED, PROBABLE)
        self.sources = OrderedDict()
        self.lines, self.bare = [], []
        self.links = [l for l in rep.links if l["level"] in self.levels]
        self.kept = self._joined()
        self.links = [l for l in self.links if l["person"] in self.kept]
        self.families()

    def _joined(self) -> list:
        """People joined to the first person by links that go into the file."""
        near = {}
        for l in self.links:
            near.setdefault(l["person"], []).append(l["relative"])
            near.setdefault(l["relative"], []).append(l["person"])
        seen, todo = {self.rep.root}, [self.rep.root]
        while todo:
            for other in near.get(todo.pop(), ()):
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
        return [i for i in self.rep.people if i in seen]

    def families(self):
        self.fams = OrderedDict()       # (husband, wife) → {"children": {child: [links]}, "marriage": link}
        parents = OrderedDict()
        for l in self.links:
            if l["relation"] != "подружжя":
                parents.setdefault((l["person"], l["nature"] if l["nature"] in ("усиновлення", "опіка") else ""),
                                   {}).setdefault(l["relation"], []).append(l)
        for l in self.links:
            if l["relation"] == "подружжя":
                a, b = l["person"], l["relative"]
                sex = self.rep.people[a]["sex"], self.rep.people[b]["sex"]
                pair = (b, a) if sex[0] == "ж" and sex[1] != "ж" or sex[1] == "ч" and sex[0] != "ч" else (a, b)
                self.fams.setdefault(pair, {"children": OrderedDict(), "marriage": None})["marriage"] = l
        for (child, _), who in parents.items():
            fathers, mothers = who.get("батько", []), who.get("мати", [])
            for k in range(max(len(fathers), len(mothers))):
                pair = [ls[k] if k < len(ls) else None for ls in (fathers, mothers)]
                key = tuple(l["relative"] if l else "" for l in pair)
                fam = self.fams.setdefault(key, {"children": OrderedDict(), "marriage": None})
                fam["children"].setdefault(child, []).extend(l for l in pair if l)
        self.fam_id = {key: f"@F{n}@" for n, key in enumerate(self.fams, 1)}
        self.of_child, self.of_spouse = {}, {}
        for key, fam in self.fams.items():
            for pid in key:
                if pid:
                    self.of_spouse.setdefault(pid, []).append(key)
            for child in fam["children"]:
                self.of_child.setdefault(child, []).append(key)

    # lines
    def put(self, level, tag, value="", xref=""):
        """One value as GEDCOM lines: «@» doubled in text, new lines as CONT,
        long text as CONC cut inside a word, where no space can be lost."""
        value = str(value)
        if not re.fullmatch(r"@[A-Z]\d+@", value) and not value.startswith("@#D"):
            value = value.replace("@", "@@")
        head = f"{level} {xref + ' ' if xref else ''}{tag}"
        for n, para in enumerate(value.split("\n")):
            start = head if n == 0 else f"{level + 1} CONT"
            while True:
                cut = len(para) if len(para) <= PIECE else PIECE
                while cut < len(para) and cut > 1 and (para[cut - 1].isspace() or para[cut].isspace()
                                                       or "@" in para[cut - 1:cut + 1]):
                    cut -= 1
                self.lines.append(f"{start} {para[:cut]}".rstrip())
                para = para[cut:]
                if not para:
                    break
                start = f"{level + 1} CONC"

    def cite(self, level, eid, extra=""):
        c = self.rep.card(eid)
        title = c["source"] or "Джерело не названо"
        sid = self.sources.setdefault(title, f"@S{len(self.sources) + 1}@")
        self.put(level, "SOUR", sid)
        page = ", ".join(x for x in (c["image"], f"рядок {eid}") if x)
        self.put(level + 1, "PAGE", page)
        if c["transcript"]:
            self.put(level + 1, "DATA")
            self.put(level + 2, "TEXT", c["transcript"])
        note = "; ".join(x for x in (extra, f"рівень: {c['level']}", c["title"], c["link"]) if x)
        self.put(level + 1, "NOTE", note)
        origin = c["origin"].lower()
        quay = "1" if origin.startswith("спогад") else QUAY.get(origin)
        if quay:
            self.put(level + 1, "QUAY", quay)

    def event(self, tag, date, place, evidence, bare=""):
        if not (date or place):
            return
        self.put(1, tag)
        value, old = gedcom_date(date, self.julian)
        if value:
            self.put(2, "DATE", value)
        if place:
            self.put(2, "PLAC", place)
        for eid in evidence:
            self.cite(2, eid)
        note = " ".join(x for x in (OLD_STYLE if old else "", bare) if x)
        if note:
            self.put(2, "NOTE", note)

    def person(self, pid):
        p = self.rep.people[pid]
        self.put(0, "INDI", xref=f"@I{int(re.sub(r'[^0-9]', '', pid) or 0)}@")
        for level, tag, value in name_lines(self.rep, pid):
            self.put(level, tag, value)
        if p["protected"]:
            self.put(1, "RESN", "confidential")
        else:
            if p["sex"]:
                self.put(1, "SEX", {"ч": "M", "ж": "F"}[p["sex"]])
            for field, tag, what, pattern in (("birth", "BIRT", "народження", r"народж|рожд|хрещ|крещ|birth|bapt"),
                                              ("death", "DEAT", "смерті", r"смерт|помер|похов|умер|death|died|burial")):
                self.fact(p, field, tag, what, pattern)
            if p["occupation"] and self.unsourced:
                self.put(1, "OCCU", p["occupation"])
        for key in self.of_child.get(pid, ()):
            self.put(1, "FAMC", self.fam_id[key])
            links = self.fams[key]["children"][pid]
            nature = {NATURE[l["nature"]] for l in links if l["nature"] in NATURE}
            if len(nature) == 1:
                self.put(2, "PEDI", nature.pop())
            if not p["protected"]:
                self.put(2, "NOTE", "; ".join(f"{l['relation']}: {l['level']} ({', '.join(l['evidence_ids'])})"
                                              for l in links))
        for key in self.of_spouse.get(pid, ()):
            self.put(1, "FAMS", self.fam_id[key])
        self.put(1, "REFN", pid)
        if not p["protected"]:
            shown = OrderedDict()
            for key in self.of_child.get(pid, ()):
                for l in self.fams[key]["children"][pid]:
                    if self.rep.details(l["relative"]):
                        for eid in l["evidence_ids"]:
                            shown.setdefault(eid, []).append(l["relation"])
            for eid, what in shown.items():
                self.cite(1, eid, "зв'язок: " + ", ".join(what))

    def fact(self, p, field, tag, what, pattern):
        date, place = p[field], p[field + "_place"]
        if not (date or place):
            if field == "death" and p["living"].lower() in ("ні", "no"):
                self.put(1, "DEAT", "Y")
            return
        good = p[field + "_level"] in self.levels
        if good:
            self.event(tag, date, place, [e for e in p["evidence_ids"] if self._about(e, date, pattern)])
        else:
            self.bare.append(f"{p['id']} {p['name']} — дата {what}: {date or place}")
            if self.unsourced:
                self.event(tag, date, place, [], "Без доказу в реєстрі.")
            elif field == "death":
                self.put(1, "DEAT", "Y")

    def _about(self, eid, date, pattern) -> bool:
        """The same rule as for the level: evidence about this event, this year."""
        when = fr.year(date)
        if self.rep.level_of(eid) not in self.levels:
            return False
        if eid in self.rep.ledger:
            r = self.rep.ledger[eid]
            return bool(re.search(pattern, f"{r['event']} {r['claim']}", re.I)) and \
                when in (fr.year(r["date"]), fr.year(r["claim"]))
        return str(when) in self.rep.mentions[eid]["dates"]

    def family(self, key):
        fam = self.fams[key]
        self.put(0, "FAM", xref=self.fam_id[key])
        num = lambda pid: f"@I{int(re.sub(r'[^0-9]', '', pid) or 0)}@"                       # noqa: E731
        for tag, pid in zip(("HUSB", "WIFE"), key):
            if pid:
                self.put(1, tag, num(pid))
        for child in fam["children"]:
            self.put(1, "CHIL", num(child))
        link = fam["marriage"]
        if link and all(self.rep.details(i) for i in key if i):
            for eid in link["evidence_ids"]:
                r = self.rep.ledger.get(eid)
                if r and self.rep.level_of(eid) in self.levels and re.search(r"шлюб|брак|вінч|marriage",
                                                                             f"{r['event']} {r['claim']}", re.I):
                    self.event("MARR", r["date"], r["place"], [eid])
                    if r["date"] or r["place"]:
                        break
            else:
                self.put(1, "NOTE", f"подружжя: {link['level']} ({', '.join(link['evidence_ids'])})")

    def text(self, name, today=None) -> str:
        today = today or dt.date.today()
        s = self.rep.settings
        self.lines, self.bare = [], []
        self.put(0, "HEAD")
        self.put(1, "SOUR", "RODOVID-AGENT")
        self.put(2, "NAME", "rodovid-agent")
        self.put(1, "DATE", f"{today.day} {MONTHS[today.month - 1]} {today.year}")
        self.put(1, "SUBM", "@U1@")
        self.put(1, "FILE", name)
        self.put(1, "GEDC")
        self.put(2, "VERS", "5.5.1")
        self.put(2, "FORM", "LINEAGE-LINKED")
        self.put(1, "CHAR", "UTF-8")
        self.put(1, "LANG", "Ukrainian")
        self.put(1, "NOTE", f"{s.get('Назва') or 'Родинне дерево'}. Гіпотез у файлі немає; рівень кожного зв'язку й "
                            "його джерело записано біля людини.")
        self.put(0, "SUBM", xref="@U1@")
        self.put(1, "NAME", s.get("Уклав") or "не вказано")
        for pid in self.kept:
            self.person(pid)
        for key in self.fams:
            self.family(key)
        for title, sid in self.sources.items():
            self.put(0, "SOUR", xref=sid)
            self.put(1, "TITL", title)
        self.put(0, "TRLR")
        return "\r\n".join(self.lines) + "\r\n"


# -------------------------------------------------------------------- check
_LINE = re.compile(r"(\d{1,2}) (?:(@[^@#\s][^@]*@) )?([A-Z0-9_]+)(?: (.*))?")


def problems(text) -> list:
    """Structure of a GEDCOM file: levels, tags, pointers both ways, lengths."""
    out, records, refs, stack = [], {}, [], []
    rows = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").rstrip("\n").split("\n")
    last = -1
    for n, raw in enumerate(rows, 1):
        m = _LINE.fullmatch(raw)
        if not m:
            out.append(f"рядок {n}: не схожий на рядок GEDCOM: {raw[:60]}")
            continue
        level, xref, tag, value = int(m.group(1)), m.group(2), m.group(3), m.group(4) or ""
        if level > last + 1:
            out.append(f"рядок {n}: рівень {level} після {last}")
        if len(raw) > MAX_LINE:
            out.append(f"рядок {n}: {len(raw)} знаків, дозволено {MAX_LINE}")
        last = level
        stack = stack[:level] + [(xref or "", tag)]
        if level == 0 and xref:
            if xref in records:
                out.append(f"рядок {n}: {xref} використано двічі")
            records[xref] = tag
        if re.fullmatch(r"@[^@#\s][^@]*@", value):
            refs.append((n, stack[0][0], tag, value))
    if not rows or not rows[0].startswith("0 HEAD"):
        out.append("файл не починається з 0 HEAD")
    if rows[-1] != "0 TRLR":
        out.append("файл не закінчується 0 TRLR")
    kind = {"FAMC": "FAM", "FAMS": "FAM", "HUSB": "INDI", "WIFE": "INDI", "CHIL": "INDI", "SOUR": "SOUR", "SUBM": "SUBM"}
    links = set()
    for n, owner, tag, ref in refs:
        if ref not in records:
            out.append(f"рядок {n}: {tag} вказує на {ref}, а такого запису немає")
        elif tag in kind and records[ref] != kind[tag]:
            out.append(f"рядок {n}: {tag} {ref} — це {records[ref]}, а потрібен {kind[tag]}")
        links.add((owner, tag, ref))
    for owner, tag, ref in sorted(links):
        back = {"FAMC": ("CHIL",), "FAMS": ("HUSB", "WIFE"), "CHIL": ("FAMC",), "HUSB": ("FAMS",), "WIFE": ("FAMS",)}
        if tag in back and not any((ref, b, owner) in links for b in back[tag]):
            out.append(f"{owner} {tag} {ref}: немає зворотного посилання")
    return out


def check(path) -> int:
    try:
        with open(path, encoding="utf-8-sig", newline="") as fh:
            text = fh.read()
    except OSError:
        fail(f"Не знайдено: {path} — перевірте шлях до файлу.")
    except UnicodeDecodeError:
        fail(f"{path} не в кодуванні UTF-8.")
    bad = problems(text)
    count = lambda t: len(re.findall(rf"^0 @[^@]+@ {t}\b", text, re.M))                     # noqa: E731
    print(f"Людей: {count('INDI')}, родин: {count('FAM')}, джерел: {count('SOUR')}")
    if bad:
        print(f"Помилки будови ({len(bad)}):")
        for line in bad[:40]:
            print("  - " + line)
        return 1
    print("Будова файлу правильна. Чи прийме його обраний сайт, покаже лише пробне завантаження.")
    return 0


def build(args) -> int:
    rep = fr.Report(args.file, args.living)
    if rep.problems:
        fail(f"Файл не зібрано, треба виправити ({len(rep.problems)}): " + " ".join(rep.problems[:5])
             + " Усе покаже `family_report.py check`.")
    ged = Gedcom(rep, args.julian, args.only_confirmed, args.with_unsourced)
    text = ged.text(os.path.basename(args.out))
    bad = problems(text)
    if bad:
        fail("Помилка будови файлу, його не записано: " + "; ".join(bad[:3]))
    with open(args.out, "w", encoding="utf-8-sig", newline="") as fh:
        fh.write(text)
    print(f"Створено: {args.out} (GEDCOM 5.5.1, UTF-8). Людей: {len(ged.kept)}, родин: {len(ged.fams)}, "
          f"джерел: {len(ged.sources)}.")
    left = [f"{i} {p['name']}" for i, p in rep.people.items() if i not in ged.kept]
    if left:
        print(f"Не передано, бо з початковою особою їх пов'язують лише гіпотези або нічого ({len(left)}): "
              + ", ".join(left))
        cut = [l for l in rep.links if l not in ged.links and (l["person"] in ged.kept) != (l["relative"] in ged.kept)]
        if cut:
            print(f"⚠ Дерево обривається тут ({len(cut)}): "
                  + "; ".join(f"{rep._pair(l)} [{l['level']}]" for l in cut) + ". " + FAMILY_HINT)
    weak = [l for l in rep.links if l not in ged.links and l["person"] in ged.kept and l["relative"] in ged.kept]
    if weak:
        print(f"Зв'язки нижчого рівня не передано ({len(weak)}): " + "; ".join(rep._pair(l) for l in weak))
    if ged.bare:
        print(("Дати без доказу передано з приміткою" if args.with_unsourced else
               "Дати й місця без доказу не передано (додасть --with-unsourced)")
              + f" ({len(ged.bare)}): " + "; ".join(ged.bare))
    unsure = [f"{i} «{rep.people[i]['name']}» → прізвище {split_name(rep.people[i]['name'])[1] or '—'} (?)"
              for i in ged.kept if person_checked(rep.people[i]["name"]).unsure]
    if unsure:
        print(f"Порядок слів в імені непевний, перевірте прізвище ({len(unsure)}): " + "; ".join(unsure))
    guarded = [i for i in ged.kept if rep.people[i]["protected"]]
    if guarded:
        how = "без імен" if args.living == "hide" else "лише ім'я"
        print(f"Живі або можливо живі люди ({len(guarded)}) — {how}: "
              + ", ".join(f"{i} {rep.people[i]['name']}" for i in guarded))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build", help="write the .ged file from the report workbook"); p.add_argument("file")
    p.add_argument("--out", required=True)
    p.add_argument("--living", choices=["name", "hide"], default="name")
    p.add_argument("--only-confirmed", action="store_true", help="leave out «ймовірно» too")
    p.add_argument("--with-unsourced", action="store_true", help="dates and occupations without evidence, with a note")
    p.add_argument("--julian", action="store_true", help="mark days before 14.02.1918 as Julian")
    p = sub.add_parser("check", help="structure of a GEDCOM file"); p.add_argument("file")
    args = ap.parse_args(argv)
    return build(args) if args.cmd == "build" else check(args.file)


if __name__ == "__main__":
    sys.exit(main())
