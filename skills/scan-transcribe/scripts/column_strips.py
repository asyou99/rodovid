#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow>=9"]
# ///
"""One column of many scans on one sheet, for a quick look at names.

  column_strips.py grid   скани/стор-0003.jpg --out сітка.jpg       # the page with a grid: read the fractions off it
  column_strips.py sheets скани/ --box 0.13,0.33,0.46,0.97 --out стрічки/ [--from 3 --to 60]
  column_strips.py sheets скани/ --box … --half auto --per-sheet 8 --contrast 1.4 --out стрічки/

The scans are files saved in one folder, all of the same layout; the last
number in a file name is the image number. --box is the part to cut out, as
fractions of the page: left, top, right, bottom. --half takes one side of a
double page first (auto: the right half of a landscape image). Every strip is
signed with its image number; a sheet holds up to 12 strips side by side.

Sheets are for finding the images worth opening: read an entry on the full
scan, never from a strip. A name not seen on the sheets is not «не знайдено»:
the page may be skewed, the column cut, the entry continued elsewhere. The
script lists missing and repeated image numbers. No network.
"""
from __future__ import annotations

import argparse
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


def pillow():
    try:
        from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps
    except ImportError:
        fail("Потрібен пакет Pillow: встановіть його командою «python3 -m pip install pillow» і запустіть скрипт ще раз.")
    return Image, ImageDraw, ImageEnhance, ImageFont, ImageOps


SUFFIXES = (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp")
GAP, LABEL = 12, 34


def number(name):
    m = re.search(r"(\d+)\D*$", os.path.splitext(name)[0])
    return int(m.group(1)) if m else None


def ranges(nums) -> str:
    """[3, 4, 5, 9] → '3–5, 9'."""
    out = []
    for n in nums:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}–{b}" for a, b in out)


def scans(folder, first=None, last=None):
    """([(number, path)], names without a number); a number used twice is an error."""
    if not os.path.isdir(folder):
        fail(f"Не знайдено теки: {folder} — перевірте шлях.")
    found, odd = {}, []
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(SUFFIXES) or name.startswith("."):
            continue
        n = number(name)
        if n is None:
            odd.append(name)
        elif (first is None or n >= first) and (last is None or n <= last):
            found.setdefault(n, []).append(name)
    twice = [f"{n}: {', '.join(names)}" for n, names in sorted(found.items()) if len(names) > 1]
    if twice:
        fail("Той самий номер знімка в кількох файлах: " + "; ".join(twice[:5]) + ". Залиште по одному.")
    return [(n, os.path.join(folder, names[0])) for n, names in sorted(found.items())], odd


def parse_box(text):
    try:
        box = tuple(float(x) for x in text.split(","))
    except ValueError:
        box = ()
    if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
        fail(f"--box «{text}»: чотири частки від 0 до 1 через кому — ліворуч, згори, праворуч, знизу, "
             "наприклад 0.13,0.33,0.46,0.97.")
    return box


def load(path, half, Image, ImageOps):
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("L")
    w, h = im.size
    if half == "left":
        return im.crop((0, 0, w // 2, h))
    if half == "right" or (half == "auto" and w > h):
        return im.crop((w // 2, 0, w, h))
    return im


def grid(path, out, half):
    Image, ImageDraw, _, ImageFont, ImageOps = pillow()
    if not os.path.isfile(path):
        fail(f"Не знайдено: {path} — перевірте шлях до файлу.")
    try:
        im = load(path, half, Image, ImageOps)
    except OSError as e:
        fail(f"Не вдалося відкрити {path} як зображення: {type(e).__name__}.")
    im.thumbnail((1400, 1400))
    im = im.convert("RGB")
    d, font = ImageDraw.Draw(im), ImageFont.load_default()
    w, h = im.size
    for k in range(1, 20):
        strong = k % 2 == 0
        colour = "#C00000" if strong else "#E8A0A0"
        d.line([(w * k / 20, 0), (w * k / 20, h)], fill=colour, width=2 if strong else 1)
        d.line([(0, h * k / 20), (w, h * k / 20)], fill=colour, width=2 if strong else 1)
        if strong:
            for xy in ((w * k / 20 + 3, 2), (3, h * k / 20 + 2)):
                d.rectangle([xy[0] - 1, xy[1], xy[0] + 20, xy[1] + 12], fill="white")
                d.text(xy, f"{k / 20:.1f}", fill="#C00000", font=font)
    im.save(out)
    print(f"Сітка: {out}. Лінії через 0.05; межі графи впишіть у --box як ліворуч,згори,праворуч,знизу.")


def sheets(args) -> int:
    Image, ImageDraw, ImageEnhance, ImageFont, ImageOps = pillow()
    box = parse_box(args.box)
    if not 1 <= args.per_sheet <= 24:
        fail("--per-sheet — від 1 до 24.")
    frames, odd = scans(args.folder, args.first, args.last)
    if not frames:
        fail(f"У {args.folder} немає знімків із номером у назві для цього проміжку.")
    os.makedirs(args.out, exist_ok=True)
    font = ImageFont.load_default()
    made, broken = [], []
    for start in range(0, len(frames), args.per_sheet):
        strips = []
        for n, path in frames[start:start + args.per_sheet]:
            try:
                im = load(path, args.half, Image, ImageOps)
            except OSError as e:
                broken.append(f"{os.path.basename(path)} ({type(e).__name__})")
                continue
            w, h = im.size
            im = im.crop((int(w * box[0]), int(h * box[1]), max(int(w * box[2]), int(w * box[0]) + 1),
                          max(int(h * box[3]), int(h * box[1]) + 1)))
            if args.contrast != 1:
                im = ImageEnhance.Contrast(im).enhance(args.contrast)
            im = im.resize((args.width, max(1, round(im.size[1] * args.width / im.size[0]))))
            strips.append((n, im))
        if not strips:
            continue
        rows = [strips[i:i + args.columns] for i in range(0, len(strips), args.columns)]
        heights = [max(s.size[1] for _, s in row) + LABEL + GAP for row in rows]
        sheet = Image.new("L", (args.columns * (args.width + GAP) + GAP, sum(heights) + GAP), 255)
        d, y = ImageDraw.Draw(sheet), GAP
        for row, height in zip(rows, heights):
            for i, (n, strip) in enumerate(row):
                x = GAP + i * (args.width + GAP)
                mark = Image.new("L", (60, 12), 255)
                ImageDraw.Draw(mark).text((0, 0), str(n), fill=0, font=font)
                sheet.paste(mark.resize((150, 30)), (x, y))
                sheet.paste(strip, (x, y + LABEL))
                d.line([(x - GAP // 2, y), (x - GAP // 2, y + height - GAP)], fill=160)
            y += height
        path = os.path.join(args.out, f"стрічка-{strips[0][0]:04d}-{strips[-1][0]:04d}.jpg")
        sheet.save(path, quality=88)
        made.append(path)
    nums = [n for n, _ in frames]
    lo = args.first if args.first is not None else nums[0]
    hi = args.last if args.last is not None else nums[-1]
    lost = sorted(set(range(lo, hi + 1)) - set(nums))
    print(f"Знімків: {len(frames) - len(broken)} ({ranges(nums)}), аркушів: {len(made)}")
    for path in made:
        print("  " + path)
    if lost:
        print(f"⚠ Немає файлів для номерів: {ranges(lost)}.")
    if broken:
        print("⚠ Не вдалося відкрити: " + ", ".join(broken))
    if odd:
        print("⚠ Без номера в назві, пропущено: " + ", ".join(odd[:10]) + (" …" if len(odd) > 10 else ""))
    print("Аркуші лише показують, які знімки відкрити: запис читати на повному скані.")
    return 1 if broken else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    halves = ["none", "left", "right", "auto"]
    p = sub.add_parser("grid", help="one page with a grid, to choose the column"); p.add_argument("scan")
    p.add_argument("--out", required=True); p.add_argument("--half", choices=halves, default="none")
    p = sub.add_parser("sheets", help="the column of many scans on sheets"); p.add_argument("folder")
    p.add_argument("--box", required=True, help="left,top,right,bottom as fractions 0–1")
    p.add_argument("--out", required=True, help="folder for the sheets")
    p.add_argument("--from", dest="first", type=int); p.add_argument("--to", dest="last", type=int)
    p.add_argument("--half", choices=halves, default="none")
    p.add_argument("--per-sheet", type=int, default=12)
    p.add_argument("--columns", type=int, default=4, choices=range(1, 7), help="strips in one row (default 4)")
    p.add_argument("--width", type=int, default=420, choices=range(120, 1601), metavar="PX",
                   help="width of a strip (default 420)")
    p.add_argument("--contrast", type=float, default=1.0)
    args = ap.parse_args(argv)
    if args.cmd == "grid":
        return grid(args.scan, args.out, args.half) or 0
    return sheets(args)


if __name__ == "__main__":
    sys.exit(main())
