"""The sheet «Документи», the documents in the HTML page and the book for relatives."""
import json
import os

import openpyxl
import pytest

import family_report as fr
from conftest import run
from report_fixtures import make_case
from test_family_report import html


@pytest.fixture
def case(tmp_path):
    return make_case(tmp_path / "звіт")


def add(book, rows):
    return run("family_report.py", "add", book, "--sheet", "documents", "--json", json.dumps(rows, ensure_ascii=False))


CARD = {"title": "Картка робітника", "date": "1943", "people": ["P009"], "what": "Де працював.",
        "ref": "Архів, документ 7", "link": ["Лице https://example.org/7?p=1", "https://example.org/7?p=2"],
        "state": "видно на сайті", "pictures": ["фрагменти/E001.png | Верх картки"], "evidence": "", "todo": "Хто підписав?"}


def test_a_document_goes_to_its_person(case, tmp_path):
    p = add(case, CARD)
    assert p.returncode == 0 and "Д01" in p.out, p.err
    data, text, _ = html(case, tmp_path / "o")
    d = data["docs"][0]
    assert (d["id"], d["people"], d["state"], d["original"]) == ("Д01", ["P009"], "видно на сайті", False)
    assert d["links"] == [{"t": "Лице", "u": "https://example.org/7?p=1"},
                          {"t": "Відкрити оригінал", "u": "https://example.org/7?p=2"}]
    if os.path.exists(os.path.join(os.path.dirname(case), "фрагменти", "E001.png")):
        assert d["pics"][0]["cap"] == "Верх картки" and d["pics"][0]["src"].startswith("data:image/")
    assert 'data-v="docs"' in text


def test_mistakes_in_documents_are_named_and_nothing_is_written(case):
    for bad, word in ((dict(CARD, state="є"), "Як отримати"), (dict(CARD, people="P999"), "P999"),
                      (dict(CARD, link="дивись на сайті"), "https"), (dict(CARD, id="7"), "Д01"), ({"what": "?"}, "title")):
        p = add(case, bad)
        assert p.returncode == 2 and word in p.err, bad
    assert fr._rows(fr._open(case), "documents") == []


def test_an_original_with_the_number_becomes_the_first_picture(case, tmp_path):
    pil = pytest.importorskip("PIL.Image")
    add(case, [CARD, dict(CARD, title="Інша")])
    own = os.path.join(os.path.dirname(case), "оригінали")
    os.makedirs(own)
    pil.new("RGB", (30, 20), "red").save(os.path.join(own, "D01 лице.jpg"))         # Latin D
    pil.new("RGB", (30, 20), "red").save(os.path.join(own, "Д011.jpg"))
    pil.new("RGB", (30, 20), "red").save(os.path.join(own, "фото.jpg"))
    rep = fr.Report(case)
    assert rep.documents[0]["original"] and rep.documents[0]["shots"][0][1] == "Оригінал"
    assert not rep.documents[1]["original"]
    assert "Д011.jpg, фото.jpg" in run("family_report.py", "check", case).out
    data, _, _ = html(case, tmp_path / "o")
    assert [p["cap"] for p in data["docs"][0]["pics"]] == ["Оригінал", "Верх картки"]


def test_living_people_in_documents(case, tmp_path):
    add(case, [CARD, dict(CARD, title="Лише жива", people="P011"), dict(CARD, title="Разом", people="P009, P011")])
    titles = lambda *more: [d["title"] for d in html(case, tmp_path / "o", *more)[0]["docs"]]            # noqa: E731
    assert titles() == ["Картка робітника", "Разом"]
    assert titles("--living", "hide") == ["Картка робітника"]
    assert len(titles("--living", "full")) == 3
    out = run("family_report.py", "check", case).out
    assert "Д03: серед людей є жива" in out
    assert "пропущено: 1" in html(case, tmp_path / "o")[2]


def test_scans_of_the_ledger_become_documents_once(case):
    p = run("family_report.py", "documents", case)
    assert p.returncode == 0, p.err
    docs = fr._rows(fr._open(case), "documents")
    first = next(d for d in docs if "E001" in d["evidence"])
    assert first["id"] == "Д01" and "P002" in first["people"] and first["link"].startswith("https://")
    assert first["title"].startswith("Хрещення") and "спр. 7" in first["ref"]
    assert all("E006" not in d["evidence"] for d in docs)                            # «не знайдено»
    assert "Додано документів: 0" in run("family_report.py", "documents", case).out
    assert "не заповнено «Як отримати»" in run("family_report.py", "check", case).out


def test_a_workbook_from_an_older_version(case, tmp_path):
    wb = openpyxl.load_workbook(case)
    del wb["Документи"]
    wb.save(case)
    data, _, _ = html(case, tmp_path / "o")
    assert data["docs"] == [] and run("family_report.py", "check", case).returncode == 0
    assert add(case, CARD).returncode == 0
    assert "Документи" in openpyxl.load_workbook(case).sheetnames


def pdf_text(path):
    reader = pytest.importorskip("pypdf").PdfReader(str(path))
    return [p.extract_text() for p in reader.pages]


def test_the_book_for_relatives(case, tmp_path):
    pytest.importorskip("reportlab")
    import report_pdf
    if not any(a in report_pdf.font_files() and b in report_pdf.font_files() for a, b, _ in report_pdf.FAMILIES):
        pytest.skip("no font with Cyrillic here")
    add(case, CARD)
    p = run("family_report.py", "build", case, "--out", tmp_path, "--only", "pdf", "--for", "relatives")
    assert p.returncode == 0, p.err
    for name in ("родинний-звіт.pdf", "докази.pdf"):
        assert (tmp_path / name).read_bytes().startswith(b"%PDF")
    pages = pdf_text(tmp_path / "родинний-звіт.pdf")
    assert not any("Обґрунтування" in t for t in pages) and any("Картка робітника" in t for t in pages)
    assert any("Обґрунтування" in t for t in pdf_text(tmp_path / "докази.pdf"))
    p = run("family_report.py", "build", case, "--out", tmp_path / "r", "--only", "pdf")
    assert not (tmp_path / "r" / "докази.pdf").exists()
    assert any("Перелік документів" in t for t in pdf_text(tmp_path / "r" / "родинний-звіт.pdf"))


def test_the_tree_of_the_book_has_every_ancestor_of_both(case):
    pytest.importorskip("reportlab")
    import report_pdf
    rep = fr.Report(case)
    everyone = report_pdf._close_people(rep, None)
    up, layer = set(), {rep.root} | {q for q, _ in rep.spouses.get(rep.root, ())}
    while layer:
        up |= layer
        layer = {q for p in layer for q, _ in rep.parents.get(p, ())} - up
    assert up <= everyone and "P015" in everyone                                   # the husband's father
    assert "P015" not in report_pdf._close_people(rep)
