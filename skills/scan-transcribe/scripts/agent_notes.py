"""Read an agent notes file (format: references/schema.md, «Agent notes file»).

Readers (scan-reader, evidence-verifier) keep one markdown file per block:
a header that says what was read and by which model, the table «Знімки»
(one row per image, written as soon as the image is done) and the table
«Поля» (one row per field read). This module turns such a file into data
for compare_readings.py, readlog.py and index_writer.py --from-agent-file.

Only the Python standard library is used.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

HEADER_KEYS = {
    "джерело": "source", "source": "source",
    "dgs": "dgs", "плівка": "dgs",
    "знімки": "images", "images": "images", "діапазон": "images", "range": "images",
    "вид читання": "kind", "kind of reading": "kind", "reading": "kind",
    "модель": "model", "model": "model",
    "агент": "agent", "agent": "agent",
    "книга": "book", "аркуш": "book", "book": "book", "sheet": "book",
    "дата": "date", "date": "date",
}
KINDS = {
    "розмітка": "mapping", "mapping": "mapping", "заголовки": "mapping",
    "пошук прізвищ": "surname", "surname pass": "surname", "прізвища": "surname",
    "перше читання": "first", "first reading": "first",
    "сліпе друге читання": "second", "друге читання": "second", "blind-read": "second",
    "blind read": "second", "second reading": "second",
    "повний перепис": "full", "full transcription": "full",
    "огляд": "review", "review": "review",
}
KIND_UA = {"mapping": "розмітка", "surname": "пошук прізвищ", "first": "перше читання",
           "second": "сліпе друге читання", "full": "повний перепис", "review": "огляд"}
STATUS = {"прочитано": "read", "read": "read", "частково": "partly", "partly": "partly",
          "частково читається": "partly", "не прочитано": "not_read", "not read": "not_read",
          "не відкрилось": "not_read", "не відкрився": "not_read"}
STATUS_UA = {"read": "прочитано", "partly": "частково", "not_read": "не прочитано"}
COLS = {
    "знімок": "image", "зобр.": "image", "зображення": "image", "image": "image", "зн.": "image",
    "стан": "status", "status": "status", "read / partly / not read": "status",
    "знайдено": "found", "records found": "found", "found": "found",
    "запис": "entry", "запис № / двір": "entry", "entry": "entry", "рядок": "entry", "двір": "entry",
    "поле": "field", "field": "field",
    "прочитання": "value", "reading": "value", "value": "value",
    "що заважало читати": "obstacle", "obstacle": "obstacle", "що заважало": "obstacle",
    "фрагмент": "fragment", "fragment": "fragment",
}


class NotesError(ValueError):
    pass


@dataclass
class Notes:
    path: str
    header: dict = field(default_factory=dict)
    images: list = field(default_factory=list)     # dicts: image, id, number, status, found
    fields: list = field(default_factory=list)     # dicts: image, id, number, entry, field, value, obstacle
    left: str = ""                                 # «Лишилося: …»
    layout: str = "reader"                         # "search": index-searcher / source-scout file

    @property
    def model(self) -> str:
        return self.header.get("model", "")

    @property
    def kind(self) -> str:
        return KINDS.get(self.header.get("kind", "").strip().lower(), self.header.get("kind", ""))

    def declared_range(self):
        return parse_range(self.header.get("images", ""))


def model_family(text) -> str:
    """'claude-xyz-5-2' / 'Xyz 5.2' / 'xyz' -> 'xyz': a model's name without
    vendor prefix and version, for telling whether two readers differ."""
    t = re.sub(r"claude", " ", str(text or "").lower())
    words = re.findall(r"[a-zа-яіїєґ]+", t)
    return words[0] if words else ""


_ARK = re.compile(r"(?<![\w:])3:1:[a-z0-9]+(?:-[a-z0-9]+)*", re.I)          # one scan on FamilySearch
_FILM = re.compile(r"/film/\w+\S*?[?&]i=(\d+)", re.I)                      # film viewer, counted from 0
_FILE = re.compile(r"[^\s|,;()`]+\.(?:jpe?g|jp2|png|tiff?|webp|gif|bmp|pdf|djvu)(?!\w)", re.I)
_LABEL = r"(?:знімок|знімка|знімки|зн|зображення|зобр|снимок|сн|кадр|скан|images?|img|scan|№|#)?[\s.:№#]*"
# «121», «зн. 121», «121–122», «5/226»; anything more («121 зв.», «1949, акт 5») is a name
_NUMBER_ONLY = re.compile(rf"{_LABEL}(\d+)(?:\s*[–—-]\s*\d+)?(?:\s*(?:/|із?|з|из|of)\s*\d+)?\W*", re.I)
_NUMBER_FIRST = re.compile(rf"{_LABEL}(\d+)(?![\w:])", re.I)


def image_id(text):
    """What tells one image from another: the viewer's number (int) or, when
    there is none, the scan code, the file name or the text as written (str).
    Two different scans must never get the same id: the first digits of a
    FamilySearch code («3:1:…») or of a file name («a1.jpg») are not a number."""
    t = " ".join(str(text or "").replace("`", "").split())
    ark = _ARK.search(t)
    if ark:
        return ark.group(0).upper()
    film = _FILM.search(t)
    if film:
        return int(film.group(1)) + 1
    if "://" in t:
        return t
    m = _NUMBER_ONLY.fullmatch(t)
    if m:
        return int(m.group(1))
    t = re.sub(r"[^\s|]*[/\\](?=[^/\\]*$)", "", t) if _FILE.search(t) else t       # without folders
    m = re.fullmatch(r"0*(\d+)\.\w+", t)                                       # 020.png
    return int(m.group(1)) if m else t


def image_number(text):
    """The viewer's number an image counts under in a range like «121–140»
    («121 (ліва сторінка)» -> 121), or None when it is named another way."""
    n = image_id(text)
    if isinstance(n, int):
        return n
    m = None if _ARK.search(n) or _FILE.search(n) or "://" in n else _NUMBER_FIRST.match(n)
    return int(m.group(1)) if m else None


def parse_range(text):
    """'121–140' / '121-140' / '121' -> (121, 140); None if there is no number."""
    nums = [int(n) for n in re.findall(r"\d+", str(text or ""))]
    if not nums:
        return None
    return (nums[0], nums[1]) if len(nums) > 1 else (nums[0], nums[0])


def expand_ranges(text):
    """'135–140, 142' -> [135, …, 140, 142]; scan codes and file names stay
    themselves: '3:1:AAA-1, b2.jpg' -> ['3:1:AAA-1', 'b2.jpg']."""
    out, text = [], str(text or "")
    coded = bool(_ARK.search(text) or _FILE.search(text))
    for part in re.split(r"[,;]", text):
        named = _ARK.findall(part) or _FILE.findall(part)
        if named or "://" in part:
            out += [image_id(x) for x in named or [part]]
            continue
        part = re.sub(r"\([^)]*\)", " ", part)
        r = parse_range(part)
        # beside scan codes «… and neighbours, up to 20 in all» is not image 20
        if r and not (coded and image_number(part) is None):
            out += list(range(r[0], r[1] + 1))
    return out


def image_order(image):
    """Sort key for ids: numbers first, in order, then codes and names."""
    return (0, image, "") if isinstance(image, int) else (1, 0, str(image))


def _cells(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def _is_rule(cells):
    return all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c) and any(cells)


def read_notes(path) -> Notes:
    if not os.path.exists(path):
        raise NotesError(f"Не знайдено файл нотаток агента: {path}")
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    notes = Notes(path=str(path))
    in_header, table_cols, table_kind = True, None, None
    for raw in lines:
        line = raw.strip()
        if line.startswith("<!--"):
            continue
        m = re.match(r"(?:лишилося|залишилось|left)\s*:\s*(.*)$", line, re.I)
        if m:
            notes.left = m.group(1).strip()
            continue
        if line.startswith("## "):
            if line[3:].strip().lower() in ("збіги", "уся таблиця", "запити"):
                notes.layout = "search"
            in_header, table_cols, table_kind = False, None, None
            continue
        if line.startswith("# "):
            continue
        if in_header and not line.startswith("|"):
            m = re.match(r"[-*]?\s*([^:|]+?)\s*:\s*(.*)$", line)
            if m and m.group(1).strip().lower() in HEADER_KEYS:
                notes.header[HEADER_KEYS[m.group(1).strip().lower()]] = m.group(2).strip()
            continue
        if not line.startswith("|"):
            table_cols = None
            continue
        cells = _cells(line)
        if table_cols is None:
            table_cols = [COLS.get(c.lower(), c.lower()) for c in cells]
            table_kind = "fields" if "field" in table_cols and "value" in table_cols else (
                "images" if "image" in table_cols and "status" in table_cols else None)
            in_header = False
            continue
        if _is_rule(cells) or table_kind is None:
            continue
        row = {table_cols[i]: (cells[i] if i < len(cells) else "") for i in range(len(table_cols))}
        if table_kind == "images":
            status = STATUS.get(row.get("status", "").strip().lower())
            if status is None:
                raise NotesError(f"{path}: стан знімка «{row.get('status')}» не з переліку "
                                 "(прочитано / частково / не прочитано)")
            notes.images.append({"image": row.get("image", ""), "id": image_id(row.get("image")),
                                 "number": image_number(row.get("image")),
                                 "status": status, "found": row.get("found", ""),
                                 "fragment": row.get("fragment", "")})
        else:
            notes.fields.append({"image": row.get("image", ""), "id": image_id(row.get("image")),
                                 "number": image_number(row.get("image")),
                                 "entry": row.get("entry", ""), "field": row.get("field", ""),
                                 "value": row.get("value", ""), "obstacle": row.get("obstacle", "")})
    return notes


_PRE_REFORM = re.compile(r"[ѣѢѳѲѵѴ]|ъ\b")


def modern_spelling(text) -> str:
    """Pre-1918 Russian spelling to modern for index workbooks (schema.md,
    «Spelling»): only for text that is visibly pre-reform (ѣ, ѳ, ѵ or a
    final ъ), so Ukrainian і, ї, є stay as they are."""
    t = str(text)
    if not _PRE_REFORM.search(t):
        return t
    t = re.sub(r"ъ\b", "", t)
    for a, b in (("ѣ", "е"), ("Ѣ", "Е"), ("ѳ", "ф"), ("Ѳ", "Ф"), ("ѵ", "и"), ("Ѵ", "И"),
                 ("і", "и"), ("І", "И")):
        t = t.replace(a, b)
    return t


def rows_for_index(notes: Notes, keep_letters=False) -> list:
    """Group the «Поля» rows by (image, entry) into index rows; «Файл» is the
    image unless the reader wrote it as a field."""
    groups, order = {}, []
    for f in notes.fields:
        key = (f["image"], f["entry"])
        if key not in groups:
            groups[key] = {}
            order.append(key)
        value = f["value"]
        if value in ("", "—", "-"):
            continue
        groups[key][f["field"]] = value if keep_letters else modern_spelling(value)
    out = []
    for key in order:
        row = groups[key]
        if not row:
            continue
        if "Файл" not in row:
            img = str(key[0]).strip()
            row["Файл"] = f"зн. {img}" if img.isdigit() else img
        out.append(row)
    return out
