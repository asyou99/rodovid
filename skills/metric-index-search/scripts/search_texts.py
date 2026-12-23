#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.0"]
# ///
"""Find a name or a place in our own transcriptions, however it was written.

  search_texts.py Розшифровки/ --term Вербовий
  search_texts.py Розшифровки/ --term "Вербовий|Вербовой" --term "Гнат|Игнатій" --near 2
  search_texts.py спогади.docx нотатки.md --term Сокирко --edits 0 --format json

Reads .docx, .md, .txt, .xlsx (every sheet, row by row), .csv and .tsv (row by
row), .json (text lines) and the page formats of handwriting recognition, PAGE
XML and ALTO; folders are read with their subfolders. The comparison forgives:
  - old letters and the other language (Ѳеодоръ ~ Федор, Вербовый ~ Вербовий),
  - case endings (Вербового, Вербовій), Latin look-alikes,
  - a word broken at the end of a line (Верб- / овый),
  - the words of one --term in another order (Степан Вербовий ~ Вербовий Степан):
    tried only when the given order is not there, and marked in the answer,
  - misread letters: about one per four; --edits sets the number, 0 = none.

--term may be repeated; variants of one person or place go in one --term,
separated by «|». --near N shows only places where N different terms stand in
one paragraph, table row or page line (with the line before and after).

The answer is a list of places to open, not a reading: check the scan. Nothing
found means only that these files do not have it: a transcription may skip or
misread the name. Files that could not be read are listed.
"""
from __future__ import annotations

import argparse
import csv
import functools
import itertools
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rodovid_common import fail, norm  # noqa: E402

SUFFIXES = (".docx", ".md", ".txt", ".xlsx", ".csv", ".tsv", ".json", ".xml")
HYPHENS = "-‐‑­—–¬="
WORD = re.compile(r"[^\W\d_]+(?:['’ʼ-][^\W\d_]+)*")
# endings of names and places, longest first; cut from both sides of a comparison
ENDINGS = ("ыми", "ими", "ого", "аго", "его", "ому", "ему",
           "ови", "еви", "ами", "ями", "ою", "ею", "ої", "ой", "ей", "ий", "ая", "яя", "ое", "ую", "юю", "их", "им", "ом",
           "ем", "ам", "ям", "ах", "ях", "а", "я", "у", "ю", "и", "е", "о", "й")
MAX_XML = 200 * 1024 * 1024


@functools.lru_cache(maxsize=200_000)
def stem(word: str) -> str:
    """The word without its case ending; at least four letters stay."""
    w = norm(word).replace("-", "")
    for e in ENDINGS:
        e = norm(e)
        if e and w.endswith(e) and len(w) - len(e) >= 4:
            return w[:-len(e)]
    return w


def allowed(pattern: str, edits=None) -> int:
    """Misread letters forgiven: none up to four letters, then one per four."""
    if edits is not None:
        return edits if len(pattern) > 3 else 0
    return 0 if len(pattern) <= 4 else len(pattern) // 4


def distance(a: str, b: str, limit: int) -> int:
    """Edit distance, or limit + 1 as soon as it is certainly larger."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j - 1] + (x != y), prev[j] + 1, cur[j - 1] + 1)
        if min(cur) > limit:
            return limit + 1
        prev = cur
    return prev[-1]


# ------------------------------------------------------------------ files
def _docx(path):
    """(place, text) for every paragraph; table rows as one line."""
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as z:
        if z.getinfo("word/document.xml").file_size > MAX_XML:
            raise ValueError("завеликий документ")
        root = _xml(z.read("word/document.xml"))

    def text(el):
        out = []
        for x in el.iter():
            if x.tag == w + "t":
                out.append(x.text or "")
            elif x.tag in (w + "tab", w + "br", w + "cr"):
                out.append("\n" if x.tag != w + "tab" else " ")
        return "".join(out)

    n = 0
    for el in root.find(w + "body"):
        if el.tag == w + "p":
            n += 1
            for line in text(el).split("\n"):
                yield f"абзац {n}", line
        elif el.tag == w + "tbl":
            n += 1
            for k, tr in enumerate(el.iter(w + "tr"), 1):
                yield f"таблиця після абзацу {n - 1}, рядок {k}", " | ".join(text(tc) for tc in tr.iter(w + "tc"))


def _xml(data: bytes):
    if re.search(rb"<!(DOCTYPE|ENTITY)", data[:4096], re.I):
        raise ValueError("XML із DOCTYPE не читаємо")
    return ET.fromstring(data)


def _page_xml(path):
    with open(path, "rb") as fh:
        root = _xml(fh.read(MAX_XML))
    local = lambda t: t.rsplit("}", 1)[-1]                                              # noqa: E731
    if local(root.tag).lower() not in ("pcgts", "alto"):
        raise ValueError("це не PAGE XML і не ALTO")
    n = 0
    for line in root.iter():
        if local(line.tag) != "TextLine":
            continue
        n += 1
        words = [u.text or "" for c in line if local(c.tag) == "TextEquiv" for u in c if local(u.tag) == "Unicode"][:1]
        words = words or [s.get("CONTENT", "") for s in line if local(s.tag) in ("String", "HYP")]
        yield f"рядок {n}", " ".join(words)


def _json(path):
    with open(path, encoding="utf-8-sig") as fh:
        data = json.load(fh)
    n = 0
    stack = [data]
    while stack:
        cur = stack.pop()
        if isinstance(cur, str):
            for line in cur.split("\n"):
                n += 1
                yield f"текст {n}", line
        elif isinstance(cur, dict):
            stack.extend(reversed(list(cur.values())))
        elif isinstance(cur, list):
            stack.extend(reversed(cur))


def _xlsx(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        for ws in wb.worksheets:
            for n, row in enumerate(ws.iter_rows(values_only=True), 1):
                cells = [" ".join(str(c).split()) for c in row if c not in (None, "")]
                if cells:
                    yield f"«{ws.title}», рядок {n}", " | ".join(cells)
    finally:
        wb.close()


def _table(path):
    """Rows of a table saved as text; the separator is the one its first line
    has most of."""
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        for n, row in enumerate(csv.reader(fh, delimiter=max(",;\t", key=head.count)), 1):
            cells = [" ".join(c.split()) for c in row if c.strip()]
            if cells:
                yield f"рядок {n}", " | ".join(cells)


def _plain(path):
    with open(path, encoding="utf-8-sig") as fh:
        page = 1
        for n, line in enumerate(fh, 1):
            page += line.count("\f")
            yield f"рядок {n}" + (f", с. {page}" if page > 1 else ""), line.rstrip("\n")


READERS = {".docx": _docx, ".xml": _page_xml, ".json": _json, ".xlsx": _xlsx, ".csv": _table,
           ".tsv": _table, ".md": _plain, ".txt": _plain}


def files_of(paths) -> list:
    out = []
    for p in paths:
        if os.path.isdir(p):
            for folder, dirs, names in os.walk(p):
                dirs[:] = sorted(d for d in dirs if not d.startswith("."))
                out += [os.path.join(folder, n) for n in sorted(names)
                        if n.lower().endswith(SUFFIXES) and not n.startswith(("~$", "."))]
        elif not os.path.exists(p):
            fail(f"Не знайдено: {p} — перевірте шлях.")
        elif not p.lower().endswith(SUFFIXES):
            fail(f"{p}: читаю лише {', '.join(SUFFIXES)}.")
        else:
            out.append(p)
    return list(dict.fromkeys(out))


# ------------------------------------------------------------------ search
def parse_terms(values, edits) -> list:
    terms = []
    for value in values:
        variants = [v.strip() for v in value.split("|") if v.strip()]
        if not variants or any(len(norm(v).replace("-", "").replace(" ", "")) < 3 for v in variants):
            fail(f"Закороткий запит «{value}»: потрібно щонайменше три літери.")
        patterns = [[stem(w) for w in WORD.findall(v)] for v in variants]
        terms.append((variants[0], [(p, [allowed(x, edits) for x in p]) for p in patterns if p]))
    return terms


def words_of(text, following="") -> list:
    """Stems of the words of a line; a word broken at its end is joined with the
    beginning of the next line."""
    found = [stem(w) for w in WORD.findall(text)]
    tail = text.rstrip()
    if following and tail and tail[-1] in HYPHENS:
        first, second = WORD.findall(tail.rstrip(HYPHENS + " ")), WORD.findall(following)
        if first and second:
            found.append(stem(first[-1] + second[0]))
    return found


def match(words, variants):
    """(the fewest misread letters, were the words in another order?) for one
    term in one line, or None."""
    d = _match(words, variants)
    if d is not None:
        return d, False
    other = [([p[i] for i in order], [limits[i] for i in order]) for p, limits in variants if 2 <= len(p) <= 4
             for order in itertools.permutations(range(len(p)))]
    d = _match(words, other)
    return None if d is None else (d, True)


def _match(words, variants):
    best = None
    for pattern, limits in variants:
        for i in range(len(words) - len(pattern) + 1):
            total = 0
            for w, p, limit in zip(words[i:i + len(pattern)], pattern, limits):
                d = distance(p, w, limit)
                if d > limit:
                    break
                total += d
            else:
                if best is None or total < best:
                    best = total
    return best


def search_file(path, terms, near) -> list:
    lines = list(READERS[os.path.splitext(path)[1].lower()](path))
    stems = [words_of(t, lines[i + 1][1] if i + 1 < len(lines) else "") for i, (_, t) in enumerate(lines)]
    found = [{name: d for name, variants in terms for d in [match(w, variants)] if d is not None} for w in stems]
    out = []
    for i, here in enumerate(found):
        if not here:
            continue
        around = {}
        for j in range(max(0, i - 1), min(len(found), i + 2)):
            around.update(found[j])
        if len(around) < near:
            continue
        where, text = lines[i]
        if text.rstrip()[-1:] in tuple(HYPHENS) and i + 1 < len(lines):
            text = f"{text.rstrip()} / {lines[i + 1][1].strip()}"
        out.append({"file": path, "place": where, "terms": {name: d for name, (d, _) in here.items()},
                    "reordered": [name for name, (_, swapped) in here.items() if swapped],
                    "together": sorted(around), "text": " ".join(text.split())})
    return out


def cut(text, width=220) -> str:
    return text if len(text) <= width else text[:width].rstrip() + " …"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="files or folders with transcriptions")
    ap.add_argument("--term", action="append", required=True, help="name or place; variants after «|»; repeat for more")
    ap.add_argument("--near", type=int, default=1, metavar="N", help="N different terms together")
    ap.add_argument("--edits", type=int, help="misread letters forgiven per word (default: one per four letters)")
    ap.add_argument("--limit", type=int, default=60, help="places to print (default 60)")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    args = ap.parse_args(argv)
    if args.edits is not None and args.edits < 0:
        fail("--edits — нуль або більше.")
    if not 1 <= args.near <= len(args.term):
        fail(f"--near — від 1 до кількості різних --term ({len(args.term)}).")
    terms = parse_terms(args.term, args.edits)
    files = files_of(args.paths)
    if not files:
        fail(f"Немає файлів {', '.join(SUFFIXES)} у: {', '.join(args.paths)}.")
    hits, unread = [], []
    for path in files:
        try:
            hits += search_file(path, terms, args.near)
        except (OSError, ValueError, KeyError, AttributeError, TypeError, csv.Error, ET.ParseError,
                zipfile.BadZipFile) as e:
            unread.append({"file": path, "why": f"{type(e).__name__}: {e}"[:160]})
    hits.sort(key=lambda h: (-len(h["together"]), len(h["reordered"]), sum(h["terms"].values()) / len(h["terms"])))
    if args.format == "json":
        print(json.dumps({"files": len(files), "unread": unread, "hits": hits}, ensure_ascii=False, indent=1))
        return 1 if unread else 0
    print(f"Файлів: {len(files)}, місць зі збігом: {len(hits)}"
          + (f", показано {args.limit}" if len(hits) > args.limit else ""))
    for h in hits[:args.limit]:
        how = ", ".join(name + (f" (інших літер: {d})" if d else "")
                        + (" (з перестановкою слів)" if name in h["reordered"] else "") for name, d in h["terms"].items())
        print(f"\n{h['file']} — {h['place']}\n  {how}\n  {cut(h['text'])}")
    if unread:
        print(f"\n⚠ Не прочитано файлів ({len(unread)}), їх пошук не охоплює:")
        for u in unread:
            print(f"  {u['file']} — {u['why']}")
    if not hits:
        print("Нічого немає лише в цих файлах: розшифровка могла пропустити чи інакше прочитати ім'я.")
    return 1 if unread else 0


if __name__ == "__main__":
    sys.exit(main())
