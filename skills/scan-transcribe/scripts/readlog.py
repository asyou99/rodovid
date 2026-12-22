#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Reading log built from agent notes files, and the size of a planned run.

  readlog.py summary notes-121-140.md notes-141-160.md notes-293-verify.md
  readlog.py plan --from 121 --to 320                 # entries: blocks of 20
  readlog.py plan --from 121 --to 320 --kind census   # confession registers, revisions: 10
  readlog.py plan --from 121 --to 320 --kind headings # mapping: blocks of 50

`summary` reads the agent notes files (references/schema.md, «Agent notes
file») — readers keep them, and a source is known by its archive reference, film
and scan codes, not by the wording. So the log does not depend on what an agent
says in its report: which images were read, which only partly, which are
left, and by which model. The lines «Перше читання: …» and «Друге
читання: …» for the transcription report come from here.

`plan` says how many images a run has, how many blocks that is (one agent
per block, one after another), and whether it is over the 30-image limit
that needs the person's yes first (rodovid-case, step 3).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import signal
import sys
from collections import OrderedDict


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

import agent_notes  # noqa: E402  (same folder)

# block sizes of agents/scan-reader.md: metric books, confession registers /
# revisions / скоропис, headings only
BLOCK = {"entries": 20, "census": 10, "headings": 50}
LIMIT = 30


def fail(message: str, code: int = 2):
    print(" ".join(str(message).split()), file=sys.stderr)
    raise SystemExit(code)


def in_order(images) -> list:
    return sorted({i for i in images if i not in (None, "")}, key=agent_notes.image_order)


def ranges(images) -> str:
    """[121, 122, 123, 125] -> '121–123, 125'; scan codes and file names follow
    the numbers one by one."""
    names = [i for i in in_order(images) if not isinstance(i, int)]
    nums = [i for i in in_order(images) if isinstance(i, int)]
    out, start, prev = [], None, None
    for n in nums:
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            out.append(f"{start}–{prev}" if prev != start else str(start))
            start = prev = n
    if start is not None:
        out.append(f"{start}–{prev}" if prev != start else str(start))
    return ", ".join(out + names) or "—"


_FOND = re.compile(r"\bф(?:онд)?\.?\s*((?:[рпн]\s*-?\s*)?\d+)", re.I)
_OPYS = re.compile(r"\bоп(?:ис|ись)?\.?\s*(\d+(?:-?[а-яіїєґ]\b)?)", re.I)
_CASE = re.compile(r"\b(?:спр(?:ава|ави)?|д(?:ело)?)\.?\s*(\d+(?:-?[а-яіїєґ]\b)?)", re.I)
_SHORT_REF = re.compile(r"(?<![\w-])((?:[рпн]-?)?\d+)[-/](\d+[а-яіїєґ]?)[-/](\d+[а-яіїєґ]?)(?![\w-])", re.I)


def source_key(n: agent_notes.Notes) -> dict:
    """What tells one source from another however it is worded: the archive
    reference, the film (DGS), the codes of its scans, the bare words."""
    text = n.header.get("source", "")
    plain = lambda x: re.sub(r"[\s-]", "", x.lower())                                    # noqa: E731
    fond, opys, cases = _FOND.search(text), _OPYS.search(text), _CASE.findall(text)
    ref = None
    if fond and cases:
        ref = (plain(fond.group(1)), plain(opys.group(1)) if opys else "", frozenset(map(plain, cases)))
    elif _SHORT_REF.search(text):
        f, o, c = _SHORT_REF.search(text).groups()
        ref = (plain(f), plain(o), frozenset([plain(c)]))
    dgs = re.search(r"\d{6,}", n.header.get("dgs", ""))
    return {"ref": ref, "dgs": dgs.group(0).lstrip("0") if dgs else "",
            "scans": {str(i["id"]) for i in n.images if str(i["id"]).startswith("3:1:")},
            "words": " ".join(re.findall(r"\w+", text.lower()))}


def same_source(a: dict, b: dict) -> bool:
    if a["scans"] & b["scans"]:
        return True
    for k in ("ref", "dgs"):
        if a[k] and b[k] and a[k] != b[k]:
            return False
    return bool(a["ref"] and a["ref"] == b["ref"] or a["dgs"] and a["dgs"] == b["dgs"] or a["words"] == b["words"])


def file_summary(n: agent_notes.Notes) -> dict:
    read = [i["id"] for i in n.images if i["status"] == "read"]
    partly = [i["id"] for i in n.images if i["status"] == "partly"]
    not_read = [i["id"] for i in n.images if i["status"] == "not_read"]
    planned = agent_notes.expand_ranges(n.header.get("images", "")) + agent_notes.expand_ranges(n.left)
    done = set(read) | set(partly) | {i["number"] for i in n.images if i["status"] != "not_read"}
    left = set(not_read) | set(planned)
    return {"file": n.path, "source": n.header.get("source", ""), "dgs": n.header.get("dgs", ""),
            "range": n.header.get("images", ""), "kind": agent_notes.KIND_UA.get(n.kind, n.kind or "?"),
            "kind_code": n.kind, "model": n.model, "agent": n.header.get("agent", ""),
            "read": in_order(read), "partly": in_order(partly), "not_read": in_order(not_read),
            "left": in_order(left - done), "done": in_order(done), "fields": len(n.fields)}


def summary(paths) -> dict:
    files, search, keys = [], [], []
    for p in paths:
        try:
            n = agent_notes.read_notes(p)
        except agent_notes.NotesError as e:
            fail(str(e))
        if n.layout == "search" and not n.images and not n.fields:
            search.append(n.path)          # index-searcher / source-scout: not a reading
            continue
        files.append(file_summary(n))
        keys.append(source_key(n))
    by_source, known = OrderedDict(), []            # known: (key of a file, name of its group)
    for f, key in zip(files, keys):
        name = next((g for k, g in known if same_source(k, key)), None)
        if name is None:
            name = " ".join((f["source"] or "?").split())
            if name in by_source:                    # another film or file under the same words
                name += f" · {'DGS ' + key['dgs'] if key['dgs'] else 'інший файл'} ({len(by_source) + 1})"
        known.append((key, name))
        s = by_source.setdefault(name, {"first": {}, "second": {}, "other": {}, "partly": set(), "left": set(),
                                        "done": set()})
        role = "first" if f["kind_code"] in ("first", "surname", "full", "mapping") else (
            "second" if f["kind_code"] == "second" else "other")
        model = f["model"] or "модель не вказано"
        s[role].setdefault(model, set()).update(f["read"] + f["partly"])
        s["partly"].update(f["partly"])
        s["done"].update(f["done"])
        s["left"].update(f["left"])
    sources = []
    for name, s in by_source.items():
        first_models = sorted(s["first"])
        second_models = sorted(s["second"])
        fam = agent_notes.model_family
        same = bool({fam(m) for m in first_models} & {fam(m) for m in second_models})
        sources.append({
            "source": name,
            "first_reading": {m: ranges(v) for m, v in s["first"].items()},
            "second_reading": {m: ranges(v) for m, v in s["second"].items()},
            "partly": in_order(s["partly"]), "left": in_order(s["left"] - s["done"]),
            "not_independent": same,
            "line_first": "Перше читання: " + ("; ".join(f"{m} (зн. {ranges(s['first'][m])})"
                                                        for m in first_models) or "не робилось"),
            "line_second": "Друге читання: " + ("; ".join(f"{m} (зн. {ranges(s['second'][m])})"
                                                         for m in second_models) or "не робилось")
                           + (" — не незалежне" if same else ""),
        })
    return {"files": files, "sources": sources, "search_files": search}


def render_summary(res, out):
    out.write("# Журнал читання\n\n| Файл | Вид читання | Модель | Прочитано | Частково | Не прочитано | Лишилося |\n"
              "|---|---|---|---|---|---|---|\n")
    for f in res["files"]:
        out.write(f"| {f['file']} | {f['kind']} | {f['model'] or '—'} | {ranges(f['read'])} | "
                  f"{ranges(f['partly'])} | {ranges(f['not_read'])} | {ranges(f['left'])} |\n")
    for path in res.get("search_files", []):
        out.write(f"| {path} | файл пошуку (index-searcher / source-scout), не читання | — | — | — | — | — |\n")
    for s in res["sources"]:
        out.write(f"\n## {s['source']}\n\n{s['line_first']}\n{s['line_second']}\n")
        if s["partly"]:
            out.write(f"Частково читається (у «Що лишилося»): зн. {ranges(s['partly'])}\n")
        out.write(f"Лишилося прочитати: {ranges(s['left'])}\n")


def plan(first, last, kind="entries", block=None) -> dict:
    if last < first:
        fail(f"--to ({last}) менше за --from ({first}).")
    size = block or BLOCK[kind]
    images = last - first + 1
    blocks = [(a, min(a + size - 1, last)) for a in range(first, last + 1, size)]
    return {"from": first, "to": last, "images": images, "kind": kind, "block": size,
            "blocks": len(blocks), "ranges": [f"{a}–{b}" if a != b else str(a) for a, b in blocks],
            "over_limit": images > LIMIT}


def render_plan(res, out):
    what = "лише заголовки" if res["kind"] == "headings" else "записи"
    out.write(f"Знімків: {res['images']} (зн. {res['from']}–{res['to']}), читаються {what}.\n")
    out.write(f"Блоків по {res['block']}: {math.ceil(res['images'] / res['block'])} — "
              f"{', '.join(res['ranges'])}. Один агент на блок, блоки по черзі, один читач на браузер.\n")
    if res["over_limit"]:
        out.write(f"Понад {LIMIT} знімків: спершу скажіть людині обсяг, крок драбини читання, що він може "
                  "дати і дешевшу альтернативу — і дочекайтеся «так» (rodovid-case, крок 3).\n")
    else:
        out.write(f"Не більше {LIMIT} знімків: окремої згоди на обсяг не треба.\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("summary", help="what was read, partly read and left, by which model")
    p.add_argument("files", nargs="+", help="agent notes files")
    p.add_argument("--format", choices=["md", "json"], default="md")
    p = sub.add_parser("plan", help="size of a planned run: images, blocks, over 30?")
    p.add_argument("--from", dest="first", type=int, required=True)
    p.add_argument("--to", dest="last", type=int, required=True)
    p.add_argument("--kind", choices=list(BLOCK), default="entries",
                   help="entries: metric books, blocks of 20; census: confession registers, "
                        "revisions, скоропис, blocks of 10; headings: mapping, blocks of 50")
    p.add_argument("--block", type=int, help="block size, if not the default")
    p.add_argument("--format", choices=["md", "json"], default="md")
    a = ap.parse_args(argv)
    if a.cmd == "summary":
        res = summary(a.files)
        render = render_summary
    else:
        if a.block is not None and a.block < 1:
            fail("--block має бути додатним числом.")
        res = plan(a.first, a.last, a.kind, a.block)
        render = render_plan
    if a.format == "json":
        json.dump(res, sys.stdout, ensure_ascii=False, indent=1)
        sys.stdout.write("\n")
    else:
        render(res, sys.stdout)


if __name__ == "__main__":
    main()
