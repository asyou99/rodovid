"""The family report: levels come from the ledger, living people are
protected, and the three files are written."""
import json
import re

import openpyxl
import pytest

import family_report as fr
import report_tree
from conftest import ROOT, run
from report_fixtures import make_case


@pytest.fixture(scope="module")
def case(tmp_path_factory):
    return make_case(tmp_path_factory.mktemp("звіт"))


@pytest.fixture
def copy(case, tmp_path):
    """The case again, for a test that changes it."""
    import os
    import shutil
    shutil.copytree(os.path.dirname(case), tmp_path / "c")
    return str(tmp_path / "c" / os.path.basename(case))


def link(rep, person, relative):
    return next(l for l in rep.links if (l["person"], l["relative"]) == (person, relative))


def page_data(path):
    text = path.read_text(encoding="utf-8")
    return json.loads(re.search(r'<script id="data"[^>]*>(.*?)</script>', text, re.S).group(1)), text


def html(case, out, *args):
    p = run("family_report.py", "build", case, "--out", out, "--only", "html", *args)
    assert p.returncode == 0, p.err
    return page_data(out / "родинне-дерево.html") + (p.out,)


# ------------------------------------------------------------------ levels
def test_link_levels_come_from_the_ledger(case):
    rep = fr.Report(case)
    assert not rep.problems, rep.problems
    assert link(rep, "P002", "P004")["level"] == "підтверджено"        # E001, every rating given
    assert link(rep, "P004", "P007")["level"] == "ймовірно"            # E002, a namesake is possible
    assert link(rep, "P001", "P002")["level"] == "ймовірно"            # a mention in a transcription
    assert link(rep, "P010", "P015")["level"] == "гіпотеза"            # no evidence


def set_cell(book, sheet, row, head, value):
    wb = openpyxl.load_workbook(book)
    ws = wb[sheet]
    ws.cell(row=row, column={c.value: c.column for c in ws[1]}[head]).value = value
    wb.save(book)


def test_confirmed_without_ratings_is_shown_as_probable(copy):
    led = copy.replace("звіт.xlsx", "докази.xlsx")
    set_cell(led, "Докази", 2, "Тотожність", None)
    rep = fr.Report(copy)
    assert link(rep, "P002", "P004")["level"] == "ймовірно"
    assert any("E001" in n and "гейт" in n for n in rep.notes)


def test_row_about_something_else_does_not_prove_kinship(copy):
    set_cell(copy, "Зв'язки", 4, "Докази", "E005")                     # E005: he died in 1944
    rep = fr.Report(copy)
    assert link(rep, "P002", "P004")["level"] == "гіпотеза"


def test_childs_baptism_does_not_prove_the_fathers_birth(case):
    rep = fr.Report(case)
    assert rep.people["P002"]["birth_level"] == "підтверджено"
    assert rep.people["P002"]["death_level"] == "ймовірно"
    assert rep.people["P006"]["birth_level"] == ""


def test_row_that_does_not_name_the_two_people_is_noted(copy):
    set_cell(copy, "Зв'язки", 2, "Докази", "E004")
    rep = fr.Report(copy)
    assert any("E004" in n and "не називає обох" in n for n in rep.notes)


# ------------------------------------------------------------------ living
def test_living_people_show_only_the_name(case, tmp_path):
    data, text, out = html(case, tmp_path / "a")
    for pid in ("P011", "P012"):                                      # said to be living; not known
        p = data["people"][pid]
        assert p["protected"] and p["name"] and not p["facts"] and not p["evidence"] and not p["years"]
        assert all(not k["evidence"] for k in p["kin"])
    assert "1946" not in text and "1950" not in text
    assert "P011" in out and "P012" in out


def test_hide_leaves_out_names_and_stories(case, tmp_path):
    data, text, out = html(case, tmp_path / "b", "--living", "hide")
    assert data["people"]["P011"]["name"] == "Жива людина"
    assert "Олена Петрівна" not in text and "двома возами" not in text
    assert "пропущено: 1" in out


def test_full_shows_everything_with_a_warning(case, tmp_path):
    data, text, out = html(case, tmp_path / "c", "--living", "full")
    assert "1946" in text and "лише для вас" in out


@pytest.mark.parametrize("row,living", [
    ({"living": "так", "death": "", "birth": "1880"}, True), ({"living": "", "death": "1944", "birth": ""}, False),
    ({"living": "", "death": "", "birth": "1880"}, False), ({"living": "", "death": "", "birth": "1950"}, True),
    ({"living": "", "death": "", "birth": ""}, True), ({"living": "ні", "death": "", "birth": "1950"}, False)])
def test_who_is_protected(row, living):
    assert fr.is_protected(row) == living


# -------------------------------------------------------------------- page
def test_page_is_one_offline_file(case, tmp_path):
    data, text, _ = html(case, tmp_path / "d")
    assert "%%" not in text.replace("100%%", "")
    assert not re.search(r'(src|href)="https?:', text) and "default-src 'none'" in text
    assert data["evidence"]["E001"]["picture"].startswith("data:image/jpeg")
    assert data["evidence"]["E001"]["ratings"][1] == ["Тотожність", "підтверджено"]
    roles = {(k["role"], k["id"]) for k in data["people"]["P002"]["kin"]}
    assert ("Батько", "P004") in roles and ("Дочка", "P001") in roles and ("Брат по батькові", "P014") in roles


def test_text_cannot_break_out_of_the_page(copy, tmp_path):
    evil = "</script><script>alert(1)</script> %%SVG%%"
    set_cell(copy, "Люди", 3, "Біографія", evil)
    set_cell(copy, "Люди", 3, "Повне ім'я", "Степан <b>Вербовий</b>")
    data, text, _ = html(copy, tmp_path / "e")
    assert data["people"]["P002"]["bio"] == evil
    assert text.count("<script>alert") == 0 and "<b>Вербовий" not in text


# -------------------------------------------------------------------- tree
def test_cards_do_not_overlap_and_older_generations_are_above(case):
    tree = report_tree.Tree(fr.Report(case))
    cards = list(tree.cards.values())
    assert "P008" not in tree.cards                                   # not joined to the root
    for n, a in enumerate(cards):
        for b in cards[n + 1:]:
            assert a["x"] + a["w"] <= b["x"] or b["x"] + b["w"] <= a["x"] or \
                a["y"] + a["h"] <= b["y"] or b["y"] + b["h"] <= a["y"], (a["id"], b["id"])
    assert tree.cards["P007"]["y"] < tree.cards["P004"]["y"] < tree.cards["P002"]["y"] < tree.cards["P001"]["y"]


def test_every_parent_link_is_drawn(case):
    rep = fr.Report(case)
    tree = report_tree.Tree(rep)
    for l in rep.links:
        if {l["person"], l["relative"]} <= set(tree.cards):
            assert any({l["person"], l["relative"]} <= set(e["people"]) and e["level"] == l["level"]
                       for e in tree.edges), l


def test_spread_keeps_order_and_distance():
    got = report_tree.spread([0, 0, 0, 100], [10, 10, 10])
    assert got == pytest.approx([-10, 0, 10, 100])


# --------------------------------------------------------------------- pdf
def test_pdf_files(case, tmp_path):
    pytest.importorskip("reportlab")
    import report_pdf
    if not any(a in report_pdf.font_files() and b in report_pdf.font_files() for a, b, _ in report_pdf.FAMILIES):
        pytest.skip("no font with Cyrillic here")
    p = run("family_report.py", "build", case, "--out", tmp_path, "--only", "pdf,tree")
    assert p.returncode == 0, p.err
    for name in ("родинний-звіт.pdf", "велике-дерево.pdf"):
        raw = (tmp_path / name).read_bytes()
        assert raw.startswith(b"%PDF") and len(raw) > 5000


def test_html_does_not_need_reportlab(case, tmp_path):
    import subprocess
    import sys
    from conftest import SCRIPTS
    code = ("import runpy, sys; sys.modules['reportlab'] = None; "
            f"sys.argv = [{SCRIPTS['family_report.py']!r}, 'build', {case!r}, '--out', {str(tmp_path)!r}, '--only', X]; "
            f"runpy.run_path({SCRIPTS['family_report.py']!r}, run_name='__main__')")
    p = subprocess.run([sys.executable, "-c", code.replace("X", "'html'")], capture_output=True)
    assert p.returncode == 0, p.stderr.decode("utf-8", "replace")
    p = subprocess.run([sys.executable, "-c", code.replace("X", "'pdf'")], capture_output=True)
    err = p.stderr.decode("utf-8", "replace")
    assert p.returncode == 2 and "pip install" in err and "reportlab" in err and "Traceback" not in err


# ----------------------------------------------------------------- workbook
def test_people_from_the_ledger(copy, tmp_path):
    f = tmp_path / "новий.xlsx"
    led = copy.replace("звіт.xlsx", "докази.xlsx")
    assert run("family_report.py", "init", f, "--ledger", led).returncode == 0
    p = run("family_report.py", "from-ledger", f)
    assert p.returncode == 0, p.err
    people = fr._rows(fr._open(str(f)), "people")
    stepan = next(r for r in people if r["name"] == "Степан Вербовий")
    assert (stepan["birth"], stepan["death"], stepan["evidence"]) == ("1888-03-14", "1944", "E001, E005, E007")
    assert "E001 [підтверджено]" in p.out                             # kinship claims to turn into links
    assert "людей: 0" in run("family_report.py", "from-ledger", f).out


def test_mentions_are_imported_once(copy):
    import glob
    import os
    trans = glob.glob(os.path.join(os.path.dirname(copy), "Спогади*.xlsx"))[0]
    assert "згадок: 0" in run("family_report.py", "import-mentions", copy, trans, "--surname", "Вербов",
                              "--surname", "Степана").out
    assert "згадок: 1" in run("family_report.py", "import-mentions", copy, trans).out     # the neighbour
    out = run("family_report.py", "mentions", copy).out
    assert "Прокіп Дзюба" in out and "без людини: 1" in out


@pytest.mark.parametrize("sheet,row,word", [
    ("links", {"person": "P001", "relation": "батько", "relative": "P099"}, "P099"),
    ("links", {"person": "P001", "relation": "кум", "relative": "P002"}, "кум"),
    ("people", {"name": "Хтось", "id": "P001"}, "зайнятий"), ("people", {"imja": "Хтось"}, "imja")])
def test_bad_rows_are_refused(copy, sheet, row, word):
    before = open(copy, "rb").read()
    p = run("family_report.py", "add", copy, "--sheet", sheet, "--json", json.dumps(row, ensure_ascii=False))
    assert p.returncode == 2 and word in p.err and "Traceback" not in p.err
    assert open(copy, "rb").read() == before


def test_check_names_what_is_wrong(copy):
    set_cell(copy, "Зв'язки", 6, "Хто це (ID)", "P001")                # P004's father is his granddaughter
    set_cell(copy, "Люди", 5, "Докази", "E099")
    p = run("family_report.py", "check", copy)
    assert p.returncode == 1 and "предком самої себе" in p.out and "E099" in p.out
    p = run("family_report.py", "build", copy, "--out", copy + "-out")
    assert p.returncode == 2 and "Traceback" not in p.err


def test_child_older_than_the_father_is_noted(copy):
    set_cell(copy, "Люди", 5, "Народження", "1885")                    # P004, his son was born in 1888
    assert "різниця років" in run("family_report.py", "check", copy).out


def test_user_errors_are_one_line(tmp_path):
    for args in (["check", tmp_path / "немає.xlsx"], ["build", tmp_path / "немає.xlsx", "--out", tmp_path]):
        p = run("family_report.py", *args)
        assert p.returncode == 2 and "Не знайдено" in p.err and len(p.err.strip().splitlines()) == 1


def test_third_party_notice_names_the_kit():
    import os
    with open(os.path.join(ROOT, "THIRD-PARTY-NOTICES.md"), encoding="utf-8") as fh:
        text = fh.read()
    assert "genealogy-kit" in text and "MIT" in text
