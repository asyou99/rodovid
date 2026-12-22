"""Two different scans are never taken for one: the image id in agent notes."""
import json

import pytest

import agent_notes
from conftest import run
from notes_fixtures import write

ARK = "https://www.familysearch.org/ark:/61903/"


@pytest.mark.parametrize("text,image", [
    ("293", 293), ("зн. 293", 293), ("Знімок №293", 293), ("Снимок 293", 293), ("020.png", 20),
    ("/tmp/plik/020.png", 20), ("5/226", 5), ("5 з 226", 5), ("121–122", 121),
    ("https://www.familysearch.org/search/film/000000001?i=292&cat=1", 293),
    ("3:1:TEST-A1", "3:1:TEST-A1"), (ARK + "3:1:TEST-A1?i=4&cc=1", "3:1:TEST-A1"),
    ("293 (3:1:test-a1)", "3:1:TEST-A1"), ("a1.jpg", "a1.jpg"), ("`/tmp/plik/b1.jpg`", "b1.jpg"),
    ("книга.pdf, с. 12", "книга.pdf, с. 12"), ("12 зв.", "12 зв."), ("1949, акт 5", "1949, акт 5"),
    ("9999-1-10", "9999-1-10"), ("1:1:TEST-001", "1:1:TEST-001"), ("", ""),
])
def test_image_id(text, image):
    assert agent_notes.image_id(text) == image


def test_ranges_keep_codes_and_file_names():
    assert agent_notes.expand_ranges("294–296, 299") == [294, 295, 296, 299]
    assert agent_notes.expand_ranges("3:1:TEST-A1, b2.jpg; 7 (спр. 10)") == ["3:1:TEST-A1", "b2.jpg", 7]
    assert agent_notes.expand_ranges("3 (3:1:TEST-A1, 3:1:TEST-B1) і сусідні, разом до 20") == ["3:1:TEST-A1", "3:1:TEST-B1"]
    assert agent_notes.expand_ranges("немає") == []


def notes(images, fields, kind="перше читання", model="alpha-model", planned="", left=""):
    text = (f"- Джерело: тестовий архів, спр. 1\n- Знімки: {planned}\n- Вид читання: {kind}\n- Модель: {model}\n\n"
            "## Знімки\n| Знімок | Стан | Знайдено |\n|---|---|---|\n")
    text += "".join(f"| {i} | {status} | — |\n" for i, status in images)
    text += "\n## Поля\n| Знімок | Запис | Поле | Прочитання | Що заважало читати |\n|---|---|---|---|---|\n"
    text += "".join(f"| {i} | {e} | {f} | {v} | — |\n" for i, e, f, v in fields)
    return text + (f"\nЛишилося: {left}\n" if left else "")


def compared(tmp_path, first, second):
    a = write(tmp_path / "a.md", notes([], first))
    b = write(tmp_path / "b.md", notes([], second, "сліпе друге читання", "beta-model"))
    p = run("compare_readings.py", a, b, "--format", "json")
    assert p.returncode == 0, p.err
    return json.loads(p.out)


@pytest.mark.parametrize("one,two", [("3:1:TEST-A1", "3:1:TEST-B1"), ("a1.jpg", "b1.jpg")])
def test_disagreement_on_one_of_two_scans_is_not_lost(tmp_path, one, two):
    second = [(one, "5", "Отец", "Петр"), (two, "5", "Отец", "Иван")]
    res = compared(tmp_path, [(one, "5", "Отец", "Павел"), (two, "5", "Отец", "Иван")], second)
    assert [(d["image"], d["first"], d["second"]) for d in res["disagreements"]] == [(one, "Павел", "Петр")]
    assert len(res["agreed"]) == 1 and not res["ok"]


def test_same_scan_by_link_and_by_code(tmp_path):
    res = compared(tmp_path, [(ARK + "3:1:TEST-A1?i=4", "5", "Отец", "Иван")], [("3:1:TEST-A1", "5", "Отец", "Иван")])
    assert res["ok"] and res["agreed"][0]["image"] == "3:1:TEST-A1"


def test_field_in_two_rows_is_compared_whole(tmp_path):
    first = [("7", "5", "Восприемники", "Петр Бугай"), ("7", "5", "Восприемники", "Анна Шульга")]
    second = [("7", "5", "Восприемники", "Павел Бугай"), ("7", "5", "Восприемники", "Анна Шульга")]
    res = compared(tmp_path, first, second)
    assert res["disagreements"] and not res["ok"]
    assert compared(tmp_path, first, first)["ok"]


def summary(tmp_path, text):
    p = run("readlog.py", "summary", write(tmp_path / "n.md", text), "--format", "json")
    assert p.returncode == 0, p.err
    return json.loads(p.out)


def test_readlog_counts_every_scan(tmp_path):
    codes = [f"3:1:TEST-{c}1" for c in "ABCDE"]
    res = summary(tmp_path, notes([(c, "не прочитано") for c in codes] + [("121", "прочитано")], []))
    assert res["sources"][0]["left"] == codes
    assert "зн. 121)" in res["sources"][0]["line_first"]


def test_readlog_file_names_and_page_sides(tmp_path):
    images = [("a1.jpg", "прочитано"), ("b1.jpg", "частково"), ("c1.jpg", "не прочитано")]
    f = summary(tmp_path, notes(images, [], left="c1.jpg, c2.jpg"))["files"][0]
    assert (f["read"], f["partly"], f["left"]) == (["a1.jpg"], ["b1.jpg"], ["c1.jpg", "c2.jpg"])
    f = summary(tmp_path, notes([("121 (ліва сторінка)", "прочитано"), ("122", "прочитано")], [], planned="121–123"))
    assert f["files"][0]["left"] == [123]
