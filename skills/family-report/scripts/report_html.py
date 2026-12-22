#!/usr/bin/env python3
"""The interactive page: the tree, the people, the stories and the evidence in
one file that works without a network. Used by family_report.py."""
from __future__ import annotations

import base64
import datetime as dt
import io
import json
import mimetypes
import os
from html import escape

from family_report import nice_date
from report_tree import LEVEL_STYLE, generation_label

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "report_template.html")
MAX_SIDE, PAGE_SIDE = 1500, 1800
RATINGS_NOTE = ("Рівень кожного зв'язку взято з реєстру доказів. «Підтверджено»: запис прочитали незалежно двічі, "
                "доведено, що він саме про цю людину, і він прямо називає спорідненість. «Ймовірно»: щось із цього "
                "ще не перевірено. «Гіпотеза»: припущення, яке треба довести.")


def picture(path):
    """A data: address of the picture, made smaller when Pillow is there."""
    if not path:
        return ""
    try:
        from PIL import Image, ImageOps
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((MAX_SIDE, MAX_SIDE))
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=82)
        kind, raw = "image/jpeg", buf.getvalue()
    except ImportError:
        kind = mimetypes.guess_type(path)[0] or ""
        if not kind.startswith("image/"):
            return ""
        with open(path, "rb") as fh:
            raw = fh.read()
    except Exception:                              # not a picture, or a damaged one
        return ""
    return f"data:{kind};base64," + base64.b64encode(raw).decode("ascii")


def scan(path):
    """A page to be read: WebP keeps handwriting sharp in a small file."""
    try:
        from PIL import Image, ImageOps
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((PAGE_SIDE, PAGE_SIDE))
            buf = io.BytesIO()
            im.save(buf, "WEBP", quality=58, method=6)
        return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:                              # no Pillow, no WebP in it, or not a picture
        return picture(path)


def documents(rep) -> list:
    out = []
    for d in rep.shown_documents():
        pics = [{"src": scan(path), "cap": caption} for path, caption in d["shots"]]
        out.append({"id": d["id"], "title": d["title"], "date": nice_date(d["date"]), "people": d["people_ids"],
                    "what": d["what"], "where": d["ref"], "state": d["state"], "original": d["original"],
                    "links": [{"t": words, "u": url} for words, url in d["links"]],
                    "pics": [p for p in pics if p["src"]], "evidence": d["evidence_ids"], "todo": d["todo"]})
    return out


def years(rep, pid) -> str:
    p = rep.people[pid]
    if not rep.details(pid):
        return ""
    born, died = nice_date(p["birth"]) or "?", nice_date(p["death"]) or "?"
    return "" if born == died == "?" else f"{born} – {died}"


def kin(rep, pid) -> list:
    """Relatives of one person: role, ID, level and evidence; the evidence
    only when neither of the two is protected."""
    out = []

    def one(role, other, link):
        shown = rep.details(pid) and rep.details(other)
        if link["nature"] not in ("", "рідний"):
            role += f" ({link['nature']})"
        out.append({"role": role, "id": other, "level": link["level"],
                    "evidence": link["evidence_ids"] if shown else []})

    by_sex = lambda q, m, f, n: {"ч": m, "ж": f}.get(rep.people[q]["sex"], n)      # noqa: E731
    parents = rep.parents.get(pid, ())
    for q, link in sorted(parents, key=lambda k: k[1]["relation"] != "батько"):
        one(link["relation"].capitalize(), q, link)
    for q, link in rep.spouses.get(pid, ()):
        one(by_sex(q, "Чоловік", "Дружина", "Подружжя"), q, link)
    mine = {q for q, _ in parents}
    for q, link in rep.children.get(pid, ()):
        one(by_sex(q, "Син", "Дочка", "Дитина"), q, link)
    for q in rep.people:
        shared = mine & {b for b, _ in rep.parents.get(q, ())}
        if q != pid and shared:
            links = [l for b, l in list(parents) + rep.parents[q] if b in shared]
            weakest = min((l["level"] for l in links), key=lambda v: {"підтверджено": 3, "ймовірно": 2}.get(v, 1))
            role = by_sex(q, "Брат", "Сестра", "Брат або сестра")
            if len(shared) == 1 and len(mine) > 1 and len(rep.parents[q]) > 1:
                role += " по матері" if links[0]["relation"] == "мати" else " по батькові"
            out.append({"role": role, "id": q, "level": weakest, "evidence": []})
    return out


def facts(rep, pid) -> list:
    p = rep.people[pid]
    if not rep.details(pid):
        return []
    out = []
    for field, what in (("birth", "Народження"), ("death", "Смерть")):
        text = ", ".join(x for x in (nice_date(p[field]), p[field + "_place"]) if x)
        if text:
            out.append({"what": what, "text": text, "level": p[field + "_level"], "dated": bool(p[field])})
    if p["occupation"]:
        out.append({"what": "Стан, заняття", "text": p["occupation"], "level": "", "dated": False})
    return out


def grouped(rep) -> list:
    """[(label, [person IDs])]: the generations, the oldest first, then the
    people who are not joined to the root."""
    gen = rep.generations()
    out = [(generation_label(g), [p for p in rep.people if gen.get(p) == g])
           for g in sorted(set(gen.values()), reverse=True)]
    rest = [p for p in rep.people if p not in gen]
    return out + ([("Поза деревом: зв'язок ще не встановлено", rest)] if rest else [])


def about(rep) -> list:
    s = rep.settings
    out = [("h2", s.get("Назва") or "Родинний звіт")]
    out += [("p", s[k]) for k in ("Підзаголовок", "Вступ") if s.get(k)]
    count = {lv: sum(l["level"] == lv for l in rep.links) for lv in LEVEL_STYLE}
    out.append(("p", f"Людей: {len(rep.people)}. Зв'язків: {len(rep.links)}, з них "
                     + ", ".join(f"{k}: {v}" for k, v in count.items()) + "."))
    out.append(("p", RATINGS_NOTE))
    if any(p["protected"] for p in rep.people.values()) and rep.living != "full":
        out.append(("p", "Про людей, які живі або можуть бути живі, відомостей тут немає."))
    if s.get("Уклав"):
        out.append(("p", "Уклад: " + s["Уклав"]))
    out.append(("p", "Стан на " + dt.date.today().strftime("%d.%m.%Y") + "."))
    return out


def write(rep, tree, path) -> str:
    stories = rep.shown_stories()
    people = {}
    for pid, p in rep.people.items():
        open_ = rep.details(pid)
        people[pid] = {"name": rep.shown_name(pid), "maiden": p["maiden"] if open_ else "", "years": years(rep, pid),
                       "protected": not open_, "facts": facts(rep, pid), "kin": kin(rep, pid),
                       "bio": p["bio"] if open_ else "", "evidence": p["evidence_ids"] if open_ else [],
                       "picture": picture(rep.file_of(p["photo"])) if open_ else ""}
    evidence = {}
    for eid in rep.used_evidence(stories):
        card = rep.card(eid)
        card["picture"] = picture(card.pop("file"))
        evidence[eid] = card
    data = {"docs": documents(rep), "root": rep.root, "people": people, "evidence": evidence,
            "stories": [{"n": n, "title": s["title"], "text": s["text"], "people": s["people_ids"],
                         "evidence": s["evidence_ids"]} for n, s in enumerate(stories)],
            "generations": [{"label": label, "people": ids} for label, ids in grouped(rep)],
            "about": about(rep)}
    key = "".join(
        f'<div><svg viewBox="0 0 44 8" aria-hidden="true"><line x1="2" y1="4" x2="42" y2="4" stroke="{colour}" '
        f'stroke-width="2.4" stroke-linecap="round"{(" stroke-dasharray=%s%s%s" % (chr(34), " ".join(map(str, dash)), chr(34))) if dash else ""}/>'
        f"</svg>{words}</div>" for colour, dash, words in LEVEL_STYLE.values())
    with open(TEMPLATE, encoding="utf-8") as fh:
        page = fh.read()
    # inside <script> the text must not close the tag
    raw = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace(
        "\u2029", "\\u2029")
    parts = {"%%TITLE%%": escape(rep.settings.get("Назва") or "Родинний звіт"), "%%SVG%%": tree.svg(),
             "%%KEY%%": key, "%%DATA%%": raw}
    out, rest = [], page
    while rest:                                    # one pass: values are never searched for markers
        spots = [(rest.find(m), m) for m in parts if m in rest]
        if not spots:
            out.append(rest)
            break
        at, marker = min(spots)
        out += [rest[:at], parts[marker]]
        rest = rest[at + len(marker):]
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(out))
    return path


if __name__ == "__main__":
    print("Допоміжний модуль: запускайте family_report.py build …")
