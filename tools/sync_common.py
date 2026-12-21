#!/usr/bin/env python3
"""Write the shared «Common rules» block into every SKILL.md.

The full block goes into the main skill, rodovid-case; its source is
tools/common-rules.md. The other skills get the short one,
tools/common-rules-short.md, which says where the full text is: a case loads
five skills or so, and the same page five times only takes room. Each
SKILL.md holds a copy between the markers below; edit the source and run

  python3 tools/sync_common.py          # rewrite the copies
  python3 tools/sync_common.py --check  # exit 1 if a copy differs (tests, CI)

A SKILL.md without markers gets them around its existing
«## Common rules» section on the first run.
This tool is for maintainers; it is not part of the installed plugin.
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = "rodovid-case"            # the skill that holds the full text
FULL, SHORT = "common-rules.md", "common-rules-short.md"
END = "<!-- common-rules:end -->"
HEADING = "## Common rules"
BLOCK_RE = re.compile(re.escape("<!-- common-rules:start") + r".*?" + re.escape(END), re.S)


def source_of(path) -> str:
    """The source file of the block in this SKILL.md."""
    return FULL if os.path.basename(os.path.dirname(path)) == MAIN else SHORT


def source_block(name=FULL) -> str:
    with open(os.path.join(ROOT, "tools", name), encoding="utf-8") as fh:
        return fh.read().strip("\n")


def wrapped(name: str) -> str:
    return (f"<!-- common-rules:start — generated from tools/{name} by tools/sync_common.py; "
            f"edit the source, not this copy -->\n{source_block(name)}\n{END}")


def skill_files():
    return sorted(glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md")))


def copy_in(text: str):
    """The block currently in a SKILL.md (between markers), or None."""
    m = BLOCK_RE.search(text)
    if not m:
        return None
    inner = m.group(0)
    inner = inner[inner.index("\n") + 1:]
    return inner[: inner.rindex(END)].strip("\n")


def legacy_span(text: str):
    """Start and end of an unmarked «Common rules» section: the heading and
    the bullet list under it."""
    i = text.find(HEADING)
    if i < 0:
        return None
    lines = text[i:].split("\n")
    end = 1
    for n, line in enumerate(lines[1:], start=1):
        if line.startswith("- ") or line.startswith("  ") or not line.strip():
            end = n + 1
            continue
        break
    while end > 1 and not lines[end - 1].strip():
        end -= 1
    return i, i + len("\n".join(lines[:end]))


def sync(check=False) -> int:
    bad = []
    for path in skill_files():
        block = wrapped(source_of(path))
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if BLOCK_RE.search(text):
            new = BLOCK_RE.sub(lambda m: block, text, count=1)
        else:
            span = legacy_span(text)
            if not span:
                bad.append(f"{os.path.relpath(path, ROOT)}: немає блоку «Common rules»")
                continue
            new = text[:span[0]] + block + text[span[1]:]
        if new != text:
            if check:
                bad.append(f"{os.path.relpath(path, ROOT)}: блок відрізняється від tools/{source_of(path)}")
            else:
                with open(path, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(new)
                print(f"оновлено {os.path.relpath(path, ROOT)}")
    for line in bad:
        print(line, file=sys.stderr)
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="only compare, change nothing")
    a = ap.parse_args(argv)
    raise SystemExit(sync(a.check))


if __name__ == "__main__":
    main()
