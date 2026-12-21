#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Pages of a scanned case on Wikimedia Commons, saved as pictures.

  commons_pages.py list "ДАПО Р-9126-32"                     # files whose names begin so
  commons_pages.py info "ДАХО 40-110-11. 1829. ….pdf"        # pages, size, rights, holder
  commons_pages.py get  "ДАХО 40-110-11. 1829. ….pdf" --pages 3-20 --out скани/ [--width 1920]

THE ONLY SCRIPT OF THE PLUGIN THAT USES THE NETWORK. It speaks to one site,
commons.wikimedia.org, without an account, and sends only the file name and
the page number; no names of people, nothing from your files.

`get` saves one picture per page, стор-0003.jpg, and the file «джерело.txt»
with the name, address, holder and rights. Pages already in the folder are not
asked for again, so a broken run is continued by the same command. One run
takes at most 60 pages, one by one with a pause; when the site asks to wait,
the script waits, and after three refusals it stops and says where.

The name of a file is a volunteer's: check the reference and the years on the
title page of the case.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import signal
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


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


HOST = "commons.wikimedia.org"
AGENT = "rodovid-agent-plugin/0.10 (genealogy scans, one request at a time)"
WIDTHS = [500, 960, 1280, 1920, 3840]       # the site's own picture sizes
MOST = 60
PAUSE = 2.0
TRIES = 3
MAX_WAIT = 120
MAX_BYTES = 60 * 1024 * 1024


class SameSite(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only inside Wikimedia, only over HTTPS."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urllib.parse.urlsplit(newurl)
        if u.scheme != "https" or not (u.hostname or "").endswith(".wikimedia.org"):
            raise urllib.error.HTTPError(newurl, code, "перенаправлення на інший сайт", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(SameSite)


class Refused(Exception):
    pass


def ask(path, params):
    """(body, content type) of one page of the site, waiting when asked to."""
    url = f"https://{HOST}/w/{path}?" + urllib.parse.urlencode(params)
    why = ""
    for attempt in range(TRIES):
        wait = 5 * (attempt + 1)
        try:
            with OPENER.open(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=60) as r:
                body = r.read(MAX_BYTES + 1)
                if len(body) > MAX_BYTES:
                    raise Refused("файл завеликий")
                kind = r.headers.get("Content-Type", "")
            if "json" in kind:
                error = json.loads(body.decode("utf-8")).get("error") or {}
                if error.get("code") == "maxlag" or "too-busy" in str(error.get("code")):
                    why = str(error.get("info", "сайт перевантажений"))
                    time.sleep(wait)
                    continue
            return body, kind
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise Refused(f"сайт відповів {e.code}")
            why = f"сайт відповів {e.code}"
            asked = (e.headers.get("Retry-After") or "").strip()
            wait = max(wait, int(asked)) if asked.isdigit() else wait
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            why = f"немає зв'язку ({getattr(e, 'reason', e)})"
        if wait > MAX_WAIT:
            raise Refused(f"{why}, просить чекати {wait} с")
        if attempt + 1 < TRIES:
            time.sleep(wait)
    raise Refused(why)


def api(**params):
    body, _ = ask("api.php", dict(params, format="json", formatversion="2", maxlag="5"))
    try:
        return json.loads(body.decode("utf-8"))
    except ValueError:
        raise Refused("незрозуміла відповідь сайту")


def file_name(text) -> str:
    """The bare file name from a name, «File:…» or an address of the file page."""
    t = str(text).strip()
    if re.match(r"https?://", t):
        u = urllib.parse.urlsplit(t)
        if u.hostname not in (HOST, "uk.wikipedia.org", "uk.wikisource.org"):
            fail(f"Адреса не з {HOST}: {t}")
        t = urllib.parse.unquote(u.path.rsplit("/wiki/", 1)[-1])
    t = re.sub(r"^\s*(file|файл|image)\s*:\s*", "", t, flags=re.I).replace("_", " ").strip()
    if not t or re.search(r"[\[\]{}|#<>\n]", t):
        fail(f"«{text}» не схоже на назву файлу Вікісховища.")
    return t


def plain(value) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", str(value or ""))).split())


def info(name) -> dict:
    data = api(action="query", titles=f"File:{name}", prop="imageinfo", iiprop="url|size|mime|extmetadata")
    page = ((data.get("query") or {}).get("pages") or [{}])[0]
    if page.get("missing") or not page.get("imageinfo"):
        fail(f"На Вікісховищі немає файлу «{name}». Точну назву покаже команда list за її початком.")
    i = page["imageinfo"][0]
    meta = {k: plain(v.get("value")) for k, v in (i.get("extmetadata") or {}).items() if isinstance(v, dict)}
    return {"name": name, "pages": int(i.get("pagecount") or 1), "bytes": int(i.get("size") or 0),
            "mime": i.get("mime", ""), "address": i.get("descriptionurl", ""),
            "holder": meta.get("Credit", ""), "author": meta.get("Artist", ""),
            "rights": meta.get("LicenseShortName", ""), "title": meta.get("ImageDescription", "")}


def describe(i) -> str:
    return (f"{i['name']}\n  Сторінок: {i['pages']}, файл {i['bytes'] / 1e6:.0f} МБ, {i['mime']}\n"
            f"  Опис: {i['title'] or 'не вказано'}\n  Джерело: {i['holder'] or 'не вказано'}; автор: "
            f"{i['author'] or 'не вказано'}; права: {i['rights'] or 'не вказано'}\n  {i['address']}")


def listing(prefix, limit) -> int:
    prefix = file_name(prefix)
    data = api(action="query", list="allpages", apnamespace="6", apprefix=prefix[:1].upper() + prefix[1:],
               aplimit=str(limit))
    names = [p["title"].split(":", 1)[1] for p in (data.get("query") or {}).get("allpages", [])]
    print(f"Файлів, назва яких починається з «{prefix}»: {len(names)}"
          + (" (є ще: додайте --limit або довший початок)" if data.get("continue") else ""))
    for n in names:
        print("  " + n)
    if not names:
        print("Порожній перелік означає лише, що так не починається жодна назва: спробуйте інший вигляд шифру.")
    return 0


def parse_pages(text, count) -> list:
    out = []
    for part in re.split(r"[,;\s]+", str(text).strip()):
        m = re.fullmatch(r"(\d+)(?:[-–](\d+))?", part)
        if not m:
            fail(f"--pages «{text}»: напишіть, наприклад, 3-20 або 3,7,12-15.")
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if not 1 <= a <= b <= count:
            fail(f"Сторінок у файлі {count}, а «{part}» виходить за межі.")
        out += range(a, b + 1)
    out = list(dict.fromkeys(out))
    if len(out) > MOST:
        fail(f"За один раз не більше {MOST} сторінок, а тут {len(out)}: поділіть на частини.")
    return out


def get(args) -> int:
    i = info(file_name(args.file))
    pages = parse_pages(args.pages, i["pages"])
    os.makedirs(args.out, exist_ok=True)
    note = os.path.join(args.out, "джерело.txt")
    if os.path.exists(note):
        with open(note, encoding="utf-8") as fh:
            if fh.readline().strip() != i["name"]:
                fail(f"У теці {args.out} вже лежать сторінки іншого файлу (див. {note}): виберіть іншу теку.")
    with open(note, "w", encoding="utf-8") as fh:
        fh.write(describe(i) + f"\n  Завантажено з {HOST} {dt.date.today().isoformat()}, ширина {args.width} пікс.\n")
    saved, had = [], []
    for n in pages:
        path = os.path.join(args.out, f"стор-{n:04d}.jpg")
        if os.path.exists(path):
            had.append(n)
            continue
        if saved:
            time.sleep(args.pause)
        params = {"f": i["name"], "w": str(args.width)}
        if i["pages"] > 1:
            params["p"] = str(n)
        try:
            body, kind = ask("thumb.php", params)
            if not kind.startswith("image/"):
                raise Refused(f"замість зображення прийшло {kind or 'невідомо що'}")
        except Refused as e:
            print(f"Збережено сторінок: {len(saved)}. Зупинено на сторінці {n}: {e}. Пізніше запустіть ту саму "
                  "команду ще раз: збережене не завантажується вдруге.", file=sys.stderr)
            return 1
        with open(path + ".part", "wb") as fh:
            fh.write(body)
        os.replace(path + ".part", path)
        saved.append(n)
    print(f"Збережено сторінок: {len(saved)} у {args.out}" + (f"; уже були: {len(had)}" if had else "")
          + f". Усього у файлі {i['pages']}. Опис: {note}")
    print("Шифр і роки звірте з титулом справи; графу імен на багатьох сторінках покаже column_strips.py.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list", help="files whose names begin with a reference"); p.add_argument("prefix")
    p.add_argument("--limit", type=int, default=50, choices=range(1, 501), metavar="N")
    p = sub.add_parser("info", help="pages, size and rights of one file"); p.add_argument("file")
    p = sub.add_parser("get", help="save pages as pictures"); p.add_argument("file")
    p.add_argument("--pages", required=True, help="3-20 or 3,7,12-15")
    p.add_argument("--out", required=True)
    p.add_argument("--width", type=int, default=1920, choices=WIDTHS)
    p.add_argument("--pause", type=float, default=PAUSE, help="seconds between pages, at least 1")
    args = ap.parse_args(argv)
    if args.cmd == "get" and args.pause < 1:
        fail("--pause — щонайменше 1 секунда.")
    try:
        if args.cmd == "list":
            return listing(args.prefix, args.limit)
        if args.cmd == "info":
            print(describe(info(file_name(args.file))))
            return 0
        return get(args)
    except Refused as e:
        fail(f"Вікісховище не відповіло: {e}. Спробуйте пізніше.", 1)


if __name__ == "__main__":
    sys.exit(main())
