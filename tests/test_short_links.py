"""I5: short FamilySearch links from agent files are stored in full."""
import json

import openpyxl

from conftest import run

ARK = "https://www.familysearch.org/ark:/61903/"


def test_ledger_add_and_update_make_links_full(tmp_path):
    f = tmp_path / "led.xlsx"
    p = run("ledger.py", "add", f, "--json", json.dumps(
        {"person": "Анна", "claim": "дочка Николая", "source": "індекс", "link": "1:1:ABCD-123",
         "level": "probable"}, ensure_ascii=False))
    assert p.returncode == 0, p.err
    p = run("ledger.py", "update", f, "--id", "E001", "--link", "3:1:S3HY-6X", "--image", "зн. 4")
    assert p.returncode == 0, p.err
    ws = openpyxl.load_workbook(f)["Докази"]
    head = [c.value for c in ws[1]]
    assert ws.cell(row=2, column=head.index("Посилання на скан") + 1).value == ARK + "3:1:S3HY-6X"


def test_short_index_link_is_still_not_a_scan(tmp_path):
    p = run("ledger.py", "add", tmp_path / "led.xlsx", "--json", json.dumps(
        {"person": "Анна", "claim": "дочка", "source": "x", "link": "1:1:ABCD-123", "image": "індекс",
         "level": "confirmed", "read_by": "scan-reader", "checked_by": "Олена", "checked_kind": "людина", "fragment": "ф.png"},
        ensure_ascii=False))
    assert p.returncode != 0 and "індекс" in p.err


def test_index_writer_update_makes_links_full(tmp_path):
    f = tmp_path / "x.xlsx"
    row = {"Город/Село": "с. Тест", "Церковь": "Тестова", "№ (м)": 1, "Имя": "Иван", "Файл": "індекс: 1:1:ABCD-123"}
    assert run("index_writer.py", "add", f, "--sheet", "birth", "--json", json.dumps(row, ensure_ascii=False)).returncode == 0
    p = run("index_writer.py", "update", f, "--sheet", "birth", "--name", "Иван", "--set", json.dumps({"Файл": "3:1:S3HY-6X"}))
    assert p.returncode == 0, p.err
    ws = openpyxl.load_workbook(f)["Рождения"]
    head = [c.value for c in ws[1]]
    assert ws.cell(row=2, column=head.index("Файл") + 1).value == ARK + "3:1:S3HY-6X"
