#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Compare two readings of the same entries, field by field.

  compare_readings.py first-121-140.md second-293.md
  compare_readings.py first.md second.md --decisive Отец,Мать --out справа-звірка-E007.json

Both files are agent notes files (references/schema.md, «Agent notes
file»): the first reading and the blind second reading. Fields are matched
by image, entry and field name. Before comparing, ѣ/е, і/и, ѳ/ф, ѵ/и, ё/е,
a final ъ, ь before a vowel (Прокофьевъ = Прокофіевъ) and letter case are
folded, so modern and old spelling do not count as a disagreement; numbers are
compared as numbers (020 = 20).

Two readings that differ only in how they were written down are no
disagreement either (since 0.11.0): the unit of an age («24 л.» = «24»), the
kind of place in a place field («дер. Вибли» = «Вибли», but «хут. Вибли» is
not «село Вибли»), an abbreviated estate («мещ.» = «мѣщанинъ»), the word
«законная» («законная жена его» in the field of the mother), the order of the
words of one name, the form of one date («25 февраля 1930» = «25/II 1930 г.» =
«25.02.1930», since 0.11.1). They are listed apart, under
«Різниться лише спосіб запису», so that nobody has to be asked about them.

Decisive fields are the ones named with --decisive, or by default every
field the second reader read (the blind reader is given only the fields a
conclusion rests on). The comparison is «без розбіжностей» only when every
decisive field was read by both, the values agree, neither reading marks
it «(?)», and the two readings were made by different models. The JSON
written with --out is the comparison file that the evidence ledger asks for
(`compare_file`) before it accepts «підтверджено» checked by an agent.
"""
from __future__ import annotations

import argparse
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

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(1, os.path.join(HERE, "..", "..", "metric-index-search", "scripts"))
import agent_notes  # noqa: E402  (same folder)
from record_dates import same_date  # noqa: E402  (metric-index-search)

FORMAT_VERSION = 1
_FOLD = str.maketrans({"ѣ": "е", "і": "и", "ї": "и", "ѳ": "ф", "ѵ": "и", "ё": "е"})
_UNCERTAIN = re.compile(r"\(\?\)|\[\?\]")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
_AGE = re.compile(r"(\d+) (?:л|лет|лета|год|года|годов|г|р|рок|роки|рокив|рик)")
_PLACE_FIELD = re.compile(r"мест|мисц|село|город|деревн|насел|приход|параф|откуда|звидки|place", re.I)
_PLACE_KIND = {"дер": "деревня", "деревня": "деревня", "с": "село", "сел": "село", "село": "село",
               "х": "хутор", "хут": "хутор", "хутор": "хутор", "г": "город", "гор": "город", "город": "город",
               "м": "местечко", "мест": "местечко", "местечко": "местечко", "слоб": "слобода", "слобода": "слобода"}
_ESTATE = {"кр": "крестьян", "крест": "крестьян", "мещ": "мещан", "коз": "коза", "козач": "козач",
           "ряд": "рядов", "свящ": "священ", "двор": "дворян"}
_MOTHER_FIELD = re.compile(r"^(мать|мати|жена|дружина)\b")
_KIN_OR_JOIN = {"и", "та", "с", "з", "сын", "син", "дочь", "дочка", "жена", "дружина", "вдова", "брат", "сестра", "отец"}


def fail(message: str, code: int = 2):
    print(" ".join(str(message).split()), file=sys.stderr)
    raise SystemExit(code)


def fold(value) -> str:
    """Comparable form of a reading."""
    t = _UNCERTAIN.sub(" ", str(value or "")).lower().translate(_FOLD)
    t = re.sub(r"ъ\b", "", t)
    t = re.sub(r"[«»\"'’ʼ.,;:]+", " ", t)
    t = re.sub(r"ь(?=[аеиоуюяэы])", "и", t)
    t = " ".join(t.split())
    return "" if t in ("—", "-", "–") else t


def same(a, b) -> bool:
    fa, fb = fold(a), fold(b)
    if _NUMBER.fullmatch(fa.replace(" ", "")) and _NUMBER.fullmatch(fb.replace(" ", "")):
        return float(fa.replace(" ", "").replace(",", ".")) == float(fb.replace(" ", "").replace(",", "."))
    return fa == fb


def _plain(value, place: bool, mother=False) -> tuple:
    """(kind of place or "", words) of a reading without its way of writing."""
    t = fold(value)
    if mother:
        t = re.sub(r"^(законн\w* )?жена (его|сего) (?=\w)", "", t)     # says what the field says
    m = _AGE.fullmatch(t)
    words = [m.group(1).lstrip("0") or "0"] if m else [w for w in t.split() if not w.startswith("законн")]
    kind = ""
    if place and len(words) > 1 and words[0] in _PLACE_KIND:
        kind, words = _PLACE_KIND[words[0]], words[1:]
    return kind, words


def _word_same(x, y) -> bool:
    if x == y or (_NUMBER.fullmatch(x) and _NUMBER.fullmatch(y) and same(x, y)):
        return True
    return any(short in _ESTATE and len(full) > len(short) and full.startswith(_ESTATE[short])
               for short, full in ((x, y), (y, x)))


def form_only(a, b, field="") -> bool:
    """Do two different strings say the same and differ only in the way they
    were written down? Letters of a name never differ here."""
    if same_date(_UNCERTAIN.sub(" ", str(a)), _UNCERTAIN.sub(" ", str(b))):
        return True
    place, mother = bool(_PLACE_FIELD.search(fold(field))), bool(_MOTHER_FIELD.search(fold(field)))
    (ka, wa), (kb, wb) = _plain(a, place, mother), _plain(b, place, mother)
    if not wa or len(wa) != len(wb) or (ka and kb and ka != kb):
        return False
    if all(map(_word_same, wa, wb)):
        return True
    # the words of one name in another order, after the same estate or without
    # one; never in a list of people, a phrase about kinship or a date
    if len(wa) > 2 and _word_same(wa[0], wb[0]) and wa[0].startswith(tuple(_ESTATE.values())):
        wa, wb = wa[1:], wb[1:]
    one_name = 2 <= len(wa) <= 3 and not re.search(r"[,;]|\d", f"{a}{b}") and not _KIN_OR_JOIN & {*wa, *wb}
    return one_name and sorted(wa) == sorted(wb)


model_family = agent_notes.model_family


def _key(f):
    img = " ".join(re.findall(r"\w+", str(f["id"]).casefold()))
    entry = re.sub(r"^(?:запис|двір|двор|рядок|entry)?\s*(?:№|n°|#)?\s*(?=\d)", "", " ".join(f["entry"].lower().split()))
    return (img, entry, " ".join(f["field"].lower().split()))


def _by_key(fields) -> dict:
    """The rows of one reading by image, entry and field. A field that was read
    in several rows (two godparents) is compared whole, never by its last row."""
    out = {}
    for f in fields:
        k = _key(f)
        if k not in out:
            out[k] = f
        elif f["value"] not in out[k]["value"].split("; "):
            obstacles = [x for x in (out[k]["obstacle"], f["obstacle"]) if x and x not in ("—", "-")]
            out[k] = dict(out[k], value=f"{out[k]['value']}; {f['value']}", obstacle="; ".join(obstacles))
    return out


def compare(first: agent_notes.Notes, second: agent_notes.Notes, decisive=None) -> dict:
    a, b = _by_key(first.fields), _by_key(second.fields)
    wanted = {d.strip().lower() for d in decisive} if decisive else None
    keys = [k for k in b if wanted is None or k[2] in wanted]
    if wanted is not None:
        keys += [k for k in a if k[2] in wanted and k not in b]
    agreed, differ, uncertain, missing, form = [], [], [], [], []
    for k in keys:
        fa, fb = a.get(k), b.get(k)
        place = {"image": str((fa or fb)["id"]), "entry": (fa or fb)["entry"], "field": (fa or fb)["field"]}
        if fa is None or fb is None:
            missing.append(dict(place, first=fa["value"] if fa else None, second=fb["value"] if fb else None))
            continue
        exact = same(fa["value"], fb["value"])
        if not exact and not form_only(fa["value"], fb["value"], fa["field"]):
            differ.append(dict(place, first=fa["value"], second=fb["value"],
                               obstacle=" / ".join(x for x in (fa["obstacle"], fb["obstacle"])
                                                   if x and x not in ("—", "-"))))
            continue
        if _UNCERTAIN.search(fa["value"]) or _UNCERTAIN.search(fb["value"]):
            uncertain.append(dict(place, first=fa["value"], second=fb["value"]))
            continue
        agreed.append(dict(place, value=fb["value"]))
        if not exact:
            form.append(dict(place, first=fa["value"], second=fb["value"]))
    m1, m2 = first.model, second.model
    independent = bool(m1 and m2 and model_family(m1) != model_family(m2))
    ok = independent and not differ and not uncertain and not missing and bool(agreed)
    return {"format": FORMAT_VERSION, "first": first.path, "second": second.path,
            "first_model": m1, "second_model": m2, "independent": independent,
            "second_kind": agent_notes.KIND_UA.get(second.kind, second.kind),
            "decisive": sorted({k[2] for k in keys}), "agreed": agreed, "disagreements": differ,
            "uncertain": uncertain, "missing": missing, "form_only": form, "ok": ok}


def render_md(res, out):
    out.write(f"Перше читання: {res['first_model'] or 'модель не вказано'}\n")
    out.write(f"Друге читання: {res['second_model'] or 'модель не вказано'}"
              f"{'' if res['independent'] else ' — не незалежне'}\n\n")
    if res["disagreements"]:
        out.write("## Розбіжності\n\n| Поле | Читання 1 | Читання 2 | Знімок | Запис | Що заважало читати |\n"
                  "|---|---|---|---|---|---|\n")
        for d in res["disagreements"]:
            out.write(f"| {d['field']} | {d['first']} | {d['second']} | {d['image']} | {d['entry']} | "
                      f"{d['obstacle'] or '—'} |\n")
        out.write("\nНе вибирайте прочитання самі: поле лишається «(?)». Питайте людину одним списком наприкінці "
                  "кроку й лише про місця, від яких залежить людина, дата або родинний зв'язок; пошук тим часом "
                  "ведіть далі з обома варіантами.\n\n")
    if res["form_only"]:
        out.write("## Різниться лише спосіб запису (не розбіжність)\n\n")
        for d in res["form_only"]:
            out.write(f"- {d['field']} (зн. {d['image']}, запис {d['entry']}): «{d['first']}» / «{d['second']}»\n")
        out.write("\n")
    if res["uncertain"]:
        out.write("## Збігаються, але з «(?)»\n\n")
        for d in res["uncertain"]:
            out.write(f"- {d['field']} (зн. {d['image']}, запис {d['entry']}): «{d['first']}» / «{d['second']}»\n")
        out.write("\n")
    if res["missing"]:
        out.write("## Прочитано лише в одному з читань\n\n")
        for d in res["missing"]:
            out.write(f"- {d['field']} (зн. {d['image']}, запис {d['entry']}): "
                      f"«{d['first'] or '—'}» / «{d['second'] or '—'}»\n")
        out.write("\n")
    total = len(res["agreed"]) + len(res["disagreements"]) + len(res["uncertain"]) + len(res["missing"])
    out.write(f"Збіглося вирішальних полів: {len(res['agreed'])} з {total}.\n")
    if res["ok"]:
        out.write("Висновок: без розбіжностей у вирішальних полях, читали різні моделі.\n")
    else:
        why = []
        if not res["independent"]:
            why.append("та сама модель або модель не вказано")
        if res["disagreements"]:
            why.append(f"розбіжностей: {len(res['disagreements'])}")
        if res["uncertain"]:
            why.append(f"з «(?)»: {len(res['uncertain'])}")
        if res["missing"]:
            why.append(f"прочитано не обома: {len(res['missing'])}")
        if not res["agreed"]:
            why.append("немає жодного спільного поля")
        out.write("Висновок: для «підтверджено» не досить — " + "; ".join(why) + ".\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("first", help="notes file of the first reading")
    ap.add_argument("second", help="notes file of the blind second reading")
    ap.add_argument("--decisive", help="comma-separated field names a conclusion rests on "
                                       "(default: every field of the second reading)")
    ap.add_argument("--out", help="write the comparison file (JSON) for the ledger's compare_file")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    a = ap.parse_args(argv)
    try:
        first, second = agent_notes.read_notes(a.first), agent_notes.read_notes(a.second)
    except agent_notes.NotesError as e:
        fail(str(e))
    if not first.fields or not second.fields:
        fail(f"У {a.first if not first.fields else a.second} немає таблиці «Поля» — нема чого порівнювати.")
    res = compare(first, second, a.decisive.split(",") if a.decisive else None)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=1)
    if a.format == "json":
        json.dump(res, sys.stdout, ensure_ascii=False, indent=1)
        sys.stdout.write("\n")
    else:
        render_md(res, sys.stdout)
        if a.out:
            sys.stdout.write(f"Файл звірки: {a.out}\n")


if __name__ == "__main__":
    main()
