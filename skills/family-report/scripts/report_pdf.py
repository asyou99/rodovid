#!/usr/bin/env python3
"""The two PDF files: the family report and the large tree. Used by
family_report.py; needs reportlab and a font with Cyrillic letters."""
from __future__ import annotations

import datetime as dt
import glob
import os
import sys
from html import escape

from report_html import RATINGS_NOTE, facts, grouped, kin
from report_tree import CARD_W, INK, LABEL_W, LEVEL_STYLE, MUTED, PAD, Tree, wrap

# reportlab 5 does not start on Python 3.9
PACKAGE = "reportlab" if sys.version_info >= (3, 10) else '"reportlab<5"'
INSTALL = (f"Для PDF потрібен пакет reportlab: встановіть його командою «python3 -m pip install {PACKAGE}» "
           "(сторінку HTML можна зібрати й без нього: --only html).")
# (regular, bold, italic); the first family found with every letter we need is used
FAMILIES = [
    ("PTSerif-Regular", "PTSerif-Bold", "PTSerif-Italic"), ("PTF55F", "PTF75F", "PTF56F"),
    ("NotoSerif-Regular", "NotoSerif-Bold", "NotoSerif-Italic"),
    ("LiberationSerif-Regular", "LiberationSerif-Bold", "LiberationSerif-Italic"),
    ("times", "timesbd", "timesi"), ("Times New Roman", "Times New Roman Bold", "Times New Roman Italic"),
    ("georgia", "georgiab", "georgiai"), ("Georgia", "Georgia Bold", "Georgia Italic"),
    ("DejaVuSerif", "DejaVuSerif-Bold", "DejaVuSerif-Italic"),
    ("DejaVuSans", "DejaVuSans-Bold", "DejaVuSans-Oblique"),
    ("LiberationSans-Regular", "LiberationSans-Bold", "LiberationSans-Italic"),
    ("arial", "arialbd", "ariali"), ("Arial", "Arial Bold", "Arial Italic"),
]
NEEDED = "АяґєіїҐЄІЇѣѢъыѳѵ«»–—†…№"
FONT_DIRS = ["~/.fonts", "~/.local/share/fonts", "/usr/share/fonts", "/usr/local/share/fonts",
             "~/Library/Fonts", "/Library/Fonts", "/System/Library/Fonts", "C:/Windows/Fonts",
             "~/AppData/Local/Microsoft/Windows/Fonts"]


def font_files() -> dict:
    out = {}
    extra = [os.environ["RODOVID_FONT_DIR"]] if os.environ.get("RODOVID_FONT_DIR") else []
    for d in extra + FONT_DIRS:
        for f in glob.glob(os.path.join(os.path.expanduser(d), "**", "*.[tT][tT][fF]"), recursive=True):
            out.setdefault(os.path.splitext(os.path.basename(f))[0], f)
    return out


def register_fonts(fail) -> str:
    """Register one family as RegularF / BoldF / ItalicF; its name is returned."""
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
    except ImportError:
        fail(INSTALL)
    files = font_files()
    for names in FAMILIES:
        if not all(n in files for n in names[:2]):
            continue
        try:
            regular = TTFont("RegularF", files[names[0]])
            if any(ord(ch) not in regular.face.charToGlyph for ch in NEEDED):
                continue
            pdfmetrics.registerFont(regular)
            pdfmetrics.registerFont(TTFont("BoldF", files[names[1]]))
            pdfmetrics.registerFont(TTFont("ItalicF", files.get(names[2], files[names[0]])))
        except Exception:
            continue
        pdfmetrics.registerFontFamily("RegularF", normal="RegularF", bold="BoldF", italic="ItalicF",
                                      boldItalic="BoldF")
        return names[0]
    fail("Не знайдено шрифту з кирилицею та ѣ, ѳ (PT Serif, Noto Serif, Liberation, Times New Roman, DejaVu): "
         "встановіть один із них або вкажіть теку зі шрифтом у змінній RODOVID_FONT_DIR.")


# --------------------------------------------------------------------- tree
def paint(canvas, tree):
    """Draw the tree with its top left corner at (0, tree.height)."""
    from reportlab.lib.colors import HexColor
    from reportlab.pdfbase.pdfmetrics import stringWidth
    h = tree.height
    canvas.setLineCap(1)
    canvas.setLineJoin(1)
    for e in tree.edges:
        colour, dash, _ = LEVEL_STYLE.get(e["level"], ("#9AA39E", (), ""))
        canvas.setStrokeColor(HexColor(colour))
        canvas.setLineWidth(1.5)
        canvas.setDash(list(dash))
        p = canvas.beginPath()
        for n, (x, y) in enumerate(e["points"]):
            (p.lineTo if n else p.moveTo)(x, h - y)
        canvas.drawPath(p)
    canvas.setDash([])
    canvas.setLineWidth(0.9)
    canvas.setFillColor(HexColor(MUTED))
    canvas.setFont("BoldF", 11)
    for y, text in tree.labels:
        for n, line in enumerate(wrap(text, 11, LABEL_W - 26, True)):
            canvas.drawString(8, h - y - n * 14, line)
    for c in tree.cards.values():
        canvas.setFillColor(HexColor(c["fill"]))
        canvas.setStrokeColor(HexColor(c["stroke"]))
        canvas.roundRect(c["x"], h - c["y"] - c["h"], CARD_W, c["h"], 6, fill=1)
        for text, size, bold, y in c["lines"]:
            font = "BoldF" if bold else "RegularF"
            wide = stringWidth(text, font, size)
            if wide > CARD_W - 2 * PAD:
                size *= (CARD_W - 2 * PAD) / wide
            canvas.setFont(font, size)
            canvas.setFillColor(HexColor(c["ink"] if bold else c["soft"]))
            canvas.drawString(c["x"] + PAD, h - c["y"] - y, text)


def _legend(canvas, x, y):
    from reportlab.lib.colors import HexColor
    canvas.setFont("RegularF", 11)
    for colour, dash, words in LEVEL_STYLE.values():
        canvas.setStrokeColor(HexColor(colour))
        canvas.setLineWidth(2)
        canvas.setDash(list(dash))
        canvas.line(x, y + 4, x + 44, y + 4)
        canvas.setDash([])
        canvas.setFillColor(HexColor(INK))
        canvas.drawString(x + 52, y, words)
        x += 150


def write_tree(rep, tree, path, fonts) -> str:
    """One page as large as the tree needs: for a plotter or the screen."""
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A3, landscape
    from reportlab.pdfgen.canvas import Canvas
    title = rep.settings.get("Назва") or "Родинне дерево"
    least_w, least_h = landscape(A3)
    margin, head = 40, 92
    width, height = max(least_w, tree.width + 2 * margin), max(least_h, tree.height + head + 2 * margin)
    # a PDF page side is at most 14400 points: beyond that the drawing is reduced
    scale = min(1, 14000 / width, 14000 / height)
    canvas = Canvas(path, pagesize=(width * scale, height * scale))
    canvas.setTitle("Родинне дерево: " + title)
    canvas.setAuthor(rep.settings.get("Уклав") or "")
    canvas.scale(scale, scale)
    canvas.setFillColor(HexColor(INK))
    canvas.setFont("BoldF", 26)
    canvas.drawString(margin, height - margin - 22, title)
    canvas.setFont("RegularF", 12)
    canvas.setFillColor(HexColor(MUTED))
    canvas.drawString(margin, height - margin - 44, "Старші покоління вгорі. Лінія показує, наскільки доведено "
                      "зв'язок. Стан на " + dt.date.today().strftime("%d.%m.%Y"))
    _legend(canvas, margin, height - margin - 68)
    grow = min(1.7, (width - 2 * margin) / tree.width, (height - head - 2 * margin) / tree.height)
    canvas.translate((width - tree.width * grow) / 2, height - head - margin - tree.height * grow)
    canvas.scale(grow, grow)
    paint(canvas, tree)
    canvas.showPage()
    canvas.save()
    return path


# ------------------------------------------------------------------- report
def _styles():
    from reportlab.lib.colors import HexColor
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.styles import ParagraphStyle
    base = ParagraphStyle("body", fontName="RegularF", fontSize=11, leading=16, textColor=HexColor(INK),
                          alignment=TA_LEFT, spaceAfter=7)
    out = {"body": base}
    for name, kw in {
        "title": dict(fontName="BoldF", fontSize=30, leading=36, spaceAfter=12),
        "sub": dict(fontSize=15, leading=21, textColor=HexColor(MUTED), spaceAfter=18),
        "h1": dict(fontName="BoldF", fontSize=20, leading=25, spaceBefore=26, spaceAfter=12, keepWithNext=1),
        "h2": dict(fontName="BoldF", fontSize=14, leading=19, spaceBefore=14, spaceAfter=5, keepWithNext=1),
        "h3": dict(fontName="BoldF", fontSize=11.5, leading=16, spaceBefore=10, spaceAfter=2, keepWithNext=1),
        "fact": dict(spaceAfter=2, leading=15),
        "toc": dict(leading=20),
        "small": dict(fontSize=9.5, leading=13.5, textColor=HexColor(MUTED), spaceAfter=4),
        "quote": dict(fontName="ItalicF", leftIndent=14, spaceBefore=3, spaceAfter=6),
    }.items():
        out[name] = ParagraphStyle(name, parent=base, **kw)
    return out


def _level(level) -> str:
    colour = {"підтверджено": "#2E7D4F", "ймовірно": "#2F6DA8", "гіпотеза": "#8A5A12"}.get(level, "#A23B32")
    return f'<font color="{colour}"><b>{escape(level)}</b></font>' if level else ""


def _paras(text, style):
    from reportlab.platypus import Paragraph
    return [Paragraph(escape(p.strip()), style) for p in str(text).split("\n") if p.strip()]


def _image(path, width, height):
    from reportlab.platypus import Image
    from reportlab.lib.utils import ImageReader
    try:
        w, h = ImageReader(path).getSize()
        k = min(width / w, height / h, 1)
        return Image(path, w * k, h * k, hAlign="LEFT")
    except Exception:                              # not a picture, or a damaged one
        return None


def _close_people(rep) -> set:
    """The root, the ancestors to the third generation, the partner and the children."""
    out, layer = {rep.root}, {rep.root}
    for _ in range(3):
        layer = {q for p in layer for q, _ in rep.parents.get(p, ())}
        out |= layer
    out |= {q for q, _ in rep.spouses.get(rep.root, ())} | {q for q, _ in rep.children.get(rep.root, ())}
    return out


def _overview(rep, tree, width, height):
    """The whole tree when it stays readable on the page, else the close family."""
    from reportlab.platypus import Flowable
    small, whole = tree, True
    if min(width / tree.width, height / tree.height) < 0.5:
        small, whole = Tree(rep, _close_people(rep)), False
    k = min(width / small.width, height / small.height, 1)

    class Drawing(Flowable):
        def __init__(self):
            super().__init__()
            self.width, self.height = small.width * k, small.height * k

        def wrap(self, *_):
            return self.width, self.height

        def draw(self):
            self.canv.saveState()
            self.canv.scale(k, k)
            paint(self.canv, small)
            self.canv.restoreState()

    class Key(Flowable):
        def wrap(self, *_):
            return width, 22

        def draw(self):
            _legend(self.canv, 0, 6)

    return Drawing(), Key(), whole


def write_report(rep, tree, path, fonts) -> str:
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, NextPageTemplate, PageBreak, PageTemplate,
                                    Paragraph, Spacer)
    from reportlab.platypus.tableofcontents import TableOfContents
    st = _styles()
    P = lambda text, s="body": Paragraph(text, st[s])                    # noqa: E731
    title = rep.settings.get("Назва") or "Родинний звіт"
    margin = 56
    wide, tall = landscape(A4)

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("RegularF", 9)
        canvas.setFillGray(0.4)
        right = canvas._pagesize[0] - margin
        canvas.drawString(margin, 30, title[:90])
        canvas.drawRightString(right, 30, str(canvas.getPageNumber()))
        canvas.restoreState()

    class Doc(BaseDocTemplate):
        def afterFlowable(self, flowable):
            level = {"h1": 0, "h2": 1}.get(getattr(getattr(flowable, "style", None), "name", ""))
            if level is not None:
                key = f"h{id(flowable)}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(flowable.getPlainText(), key, level, closed=level > 0)
                if level == 0:
                    self.notify("TOCEntry", (0, flowable.getPlainText(), self.page, key))

    doc = Doc(path, pagesize=A4, title=title, author=rep.settings.get("Уклав") or "", leftMargin=margin,
              rightMargin=margin, topMargin=margin, bottomMargin=margin)
    doc.addPageTemplates([
        PageTemplate("page", [Frame(margin, margin, A4[0] - 2 * margin, A4[1] - 2 * margin, 0, 0, 0, 0)],
                     onPage=footer, pagesize=A4),
        PageTemplate("wide", [Frame(36, 48, wide - 72, tall - 84, 0, 0, 0, 0)], onPage=footer, pagesize=(wide, tall)),
    ])
    body_w = A4[0] - 2 * margin
    stories, evidence = rep.shown_stories(), rep.used_evidence()
    gen = rep.generations()
    link_count = {lv: sum(l["level"] == lv for l in rep.links) for lv in LEVEL_STYLE}

    # first page
    flow = [Spacer(1, 70), P(escape(title), "title")]
    if rep.settings.get("Підзаголовок"):
        flow.append(P(escape(rep.settings["Підзаголовок"]), "sub"))
    flow += _paras(rep.settings.get("Вступ", ""), st["body"])
    flow.append(P(f"Людей у звіті: {len(rep.people)}, поколінь: {max(gen.values()) - min(gen.values()) + 1}, "
                  f"родинних зв'язків: {len(rep.links)} ("
                  + ", ".join(f"{_level(k)}: {v}" for k, v in link_count.items()) + ")."))
    flow.append(P(escape(RATINGS_NOTE), "small"))
    if any(p["protected"] for p in rep.people.values()) and rep.living != "full":
        flow.append(P("Про людей, які живі або можуть бути живі, відомостей тут немає.", "small"))
    by = f"Уклад: {escape(rep.settings['Уклав'])}. " if rep.settings.get("Уклав") else ""
    flow.append(P(by + "Стан на " + dt.date.today().strftime("%d.%m.%Y") + ".", "small"))
    toc = TableOfContents(levelStyles=[st["toc"]], dotsMinLevel=0)
    flow += [Spacer(1, 18), toc]

    # overview
    drawing, key, whole = _overview(rep, tree, wide - 74, tall - 84 - 74)
    flow += [NextPageTemplate("wide"), PageBreak(),
             P("Родинне дерево" if whole else "Найближчі предки", "h1"), key, drawing]
    if not whole:
        flow.append(P("Повне дерево — в окремому файлі «велике-дерево.pdf» і на сторінці HTML.", "small"))
    flow += [NextPageTemplate("page"), PageBreak()]

    if stories:
        flow.append(P("Розповіді", "h1"))
        for s in stories:
            flow.append(P(escape(s["title"]), "h2"))
            if not s["evidence_ids"]:
                flow.append(P("Родинний переказ, документами не підкріплено.", "small"))
            flow += _paras(s["text"], st["body"])
            if s["evidence_ids"]:
                flow.append(P("Докази: " + _refs(s["evidence_ids"]), "small"))
        flow.append(PageBreak())

    # people
    flow.append(P("Люди за поколіннями", "h1"))
    for label, ids in grouped(rep):
        for pid in ids:
            p = rep.people[pid]
            head = escape(rep.shown_name(pid))
            if p["maiden"] and rep.details(pid):
                head += f" (дівоче {escape(p['maiden'])})"
            block = ([P(escape(label), "h2")] if pid == ids[0] else []) + [P(head, "h3")]
            photo = rep.file_of(p["photo"]) if rep.details(pid) else None
            if photo and _image(photo, 130, 160):
                block.append(_image(photo, 130, 160))
            for f in facts(rep, pid):
                mark = _level(f["level"]) or ("без доказу" if f["dated"] else "")
                block.append(P(f"{escape(f['what'])}: {escape(f['text'])}" + (f" ({mark})" if mark else ""), "fact"))
            for r in kin(rep, pid):
                if r["role"].startswith(("Брат", "Сестра")):
                    continue
                proof = f", {_refs(r['evidence'])}" if r["evidence"] else ""
                block.append(P(f"{escape(r['role'])}: {escape(rep.shown_name(r['id']))} ({_level(r['level'])}{proof})",
                               "fact"))
            if not rep.details(pid):
                block.append(P("Можливо, ця людина жива, тому відомості не показано.", "small"))
            flow.append(KeepTogether(block))
            if p["bio"] and rep.details(pid):
                flow += _paras(p["bio"], st["body"])

    flow += _open_questions(rep, evidence, P)

    if evidence:
        flow += [PageBreak(), P("Документи й докази", "h1"),
                 P("E — рядок реєстру доказів, M — згадка в розшифрованому документі.", "small")]
        for eid in evidence:
            c = rep.card(eid)
            block = [Paragraph(f'<a name="{eid}"/>{eid}. {escape(c["title"])} — {_level(c["level"])}', st["h3"])]
            place = ", ".join(x for x in (c["date"], c["place"]) if x)
            rows = [("Джерело", c["source"]), ("Знімок", c["image"]), ("Коли й де", place),
                    ("Походження", c["origin"])] + list(c["ratings"]) + [
                    ("Інші кандидати", c["candidates"]),
                    ("За текстом" if eid[0] == "M" else "Обґрунтування", c["reasoning"]), ("Перевірив", c["checked"])]
            block += [P(f'<font color="{MUTED}">{escape(k)}:</font> {escape(v)}', "fact") for k, v in rows if v]
            if c["link"].startswith(("http://", "https://")):
                block.append(P(f'<a href="{escape(c["link"], True)}" color="#214E42"><u>Відкрити скан</u></a>', "fact"))
            flow.append(KeepTogether(block))
            if c["transcript"]:
                flow += _paras(c["transcript"], st["quote"])
            shot = _image(c["file"], body_w, 330) if c["file"] else None
            if shot:
                flow += [shot, Spacer(1, 8)]
    doc.multiBuild(flow)
    return path


def _refs(ids) -> str:
    return ", ".join(f'<a href="#{i}" color="#214E42">{i}</a>' for i in ids)


def _open_questions(rep, evidence, P):
    weak = [l for l in rep.links if l["level"] == "гіпотеза"]
    lost = [r for r in rep.ledger.values() if r["level"] == "не знайдено"]
    if not weak and not lost:
        return []
    out = [P("Що ще треба з'ясувати", "h1")]
    if weak:
        out.append(P("Зв'язки, які поки лишаються припущенням", "h2"))
        for l in weak:
            why = f" {escape(l['note'])}" if l["note"] and rep.details(l["person"]) and rep.details(l["relative"]) else ""
            out.append(P(f"{escape(rep.shown_name(l['person']))}: {l['relation']} — "
                         f"{escape(rep.shown_name(l['relative']))}.{why}", "fact"))
    if lost:
        out.append(P("Шукали й не знайшли", "h2"))
        for r in lost:
            out.append(P(f"{escape(r['person'])}: {escape(r['claim'])}. Де шукали: {escape(r['source'])}", "fact"))
    return out


if __name__ == "__main__":
    print("Допоміжний модуль: запускайте family_report.py build …")
