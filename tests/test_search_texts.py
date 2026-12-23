"""Names in our own transcriptions, however they were written."""
import json
import zipfile

import openpyxl
import pytest

import search_texts as st
from conftest import run

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


@pytest.fixture()
def texts(tmp_path):
    d = tmp_path / "Розшифровки"
    (d / "сповідні").mkdir(parents=True)
    (d / "метрика.txt").write_text("Марта 14 крещенъ Стефанъ, родители: козакъ Игнатій Ѳедоровъ Верб-\nовый и жена его\n"
                                   "Іюля 2 умеръ Прокопій Дзюба\n", encoding="utf-8")
    (d / "спогади.md").write_text("У Вербового була пасіка.\n\nВерба над ставом.\n", encoding="utf-8")
    (d / "сповідні" / "сторінка.xml").write_text(
        '<PcGts xmlns="http://schema.primaresearch.org/PAGE/gts/pagecontent/2019-07-15"><Page><TextRegion><TextLine>'
        '<TextEquiv><Unicode>Матрона Вербовая 23</Unicode></TextEquiv></TextLine></TextRegion></Page></PcGts>',
        encoding="utf-8")
    wb = openpyxl.Workbook()
    wb.active.title = "Особи"
    wb.active.append(["Особа", "Хто"])
    wb.active.append(["Вербова Мотря", "дружина Гната"])
    wb.save(d / "особи.xlsx")
    with zipfile.ZipFile(d / "лист.docx", "w") as z:
        z.writestr("word/document.xml", f'<w:document {W}><w:body><w:p><w:r><w:t>Приїхав Вербо</w:t></w:r><w:r><w:t>вий '
                   'Степан</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>Сокирко</w:t></w:r></w:p></w:tc><w:tc><w:p>'
                   '<w:r><w:t>Параска</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>')
    return d


def hits(folder, *args):
    p = run("search_texts.py", folder, "--format", "json", *args)
    return p, json.loads(p.out)


def test_every_format_and_every_form(texts):
    p, got = hits(texts, "--term", "Вербовий", "--edits", "0")
    assert p.returncode == 0 and got["files"] == 5
    assert {h["file"].replace("\\", "/").rsplit("/", 1)[-1] for h in got["hits"]} == \
        {"метрика.txt", "спогади.md", "сторінка.xml", "особи.xlsx", "лист.docx"}
    assert not any("Верба над" in h["text"] for h in got["hits"])


def test_word_broken_at_the_end_of_a_line(texts):
    _, got = hits(texts / "метрика.txt", "--term", "Вербовий")
    assert len(got["hits"]) == 1 and "Верб- / овый" in got["hits"][0]["text"]


def test_misread_letters_only_as_many_as_asked(texts):
    (texts / "x.txt").write_text("козакъ Вирбовый\n", encoding="utf-8")
    _, got = hits(texts / "x.txt", "--term", "Вербовий")
    assert got["hits"][0]["terms"]["Вербовий"] == 1
    _, got = hits(texts / "x.txt", "--term", "Вербовий", "--edits", "0")
    assert got["hits"] == []


def test_two_people_together(texts):
    _, got = hits(texts, "--term", "Вербовий", "--term", "Гнат|Игнатій", "--near", "2")
    places = {h["file"].replace("\\", "/").rsplit("/", 1)[-1] for h in got["hits"]}
    assert places == {"метрика.txt", "особи.xlsx"}


def test_table_rows_of_a_document_stay_together(texts):
    _, got = hits(texts / "лист.docx", "--term", "Сокирко Параска|Параска")
    assert "Сокирко | Параска" in got["hits"][0]["text"]


def test_unreadable_files_are_listed_and_empty_answers_have_limits(texts):
    (texts / "зіпсований.docx").write_text("x", encoding="utf-8")
    p = run("search_texts.py", texts, "--term", "Неіснуючий")
    assert p.returncode == 1 and "зіпсований.docx" in p.out and "лише в цих файлах" in p.out


def test_xml_with_a_doctype_is_not_read(texts):
    (texts / "зле.xml").write_text('<!DOCTYPE a [<!ENTITY x "y">]><PcGts/>', encoding="utf-8")
    _, got = hits(texts, "--term", "Вербовий")
    assert [u["file"].endswith("зле.xml") for u in got["unread"]] == [True]


def test_wrong_arguments(texts):
    assert run("search_texts.py", texts, "--term", "ab").returncode == 2
    assert run("search_texts.py", texts, "--term", "Вербовий", "--near", "2").returncode == 2
    assert run("search_texts.py", texts / "нема", "--term", "Вербовий").returncode == 2


def test_stems():
    forms = ["Вербовий", "Вербового", "Вербовому", "Вербовый", "Вербовая", "Вербова", "Вербової", "Вербовыхъ"]
    assert len({st.stem(w) for w in forms}) == 1, {w: st.stem(w) for w in forms}
    assert st.stem("Верба") != st.stem("Вербовий")


def test_tables_saved_as_text(texts):
    (texts / "сповідка.csv").write_text('№,Ім\'я,Місце\n1,"Вербовий, Степан",сл. Котельва\n\n2,Дзюба,\n', encoding="utf-8")
    (texts / "ревізія.tsv").write_text("двір\tголова\n12\tГнат Вербовий\n", encoding="utf-8")
    (texts / "крапка.csv").write_text("село;прізвище\nРублівка;Вербовий\n", encoding="utf-8")
    p, got = hits(texts, "--term", "Вербовий", "--edits", "0")
    rows = {h["file"].replace("\\", "/").rsplit("/", 1)[-1]: (h["place"], h["text"]) for h in got["hits"]}
    assert p.returncode == 0
    assert rows["сповідка.csv"] == ("рядок 2", "1 | Вербовий, Степан | сл. Котельва")
    assert rows["ревізія.tsv"] == ("рядок 2", "12 | Гнат Вербовий")
    assert rows["крапка.csv"] == ("рядок 2", "Рублівка | Вербовий")
