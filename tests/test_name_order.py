"""Names in every order and with a word of kinship (invented people)."""
import json

import pytest

from conftest import run, write_book
from rodovid_common import (KNOWN_GIVEN, canon_patronymic, match_surname, nominative_given, person_checked,
                            person_parts, split_persons)


@pytest.mark.parametrize("cell,parts", [
    ("Шевченко Петро Іванович", ("Петро", "Іванович", "Шевченко")),
    ("Петро Іванович Шевченко", ("Петро", "Іванович", "Шевченко")),
    ("Шевченко Ольга Матвіївна", ("Ольга", "Матвіївна", "Шевченко")),
    ("Ольга Матвіївна", ("Ольга", "Матвіївна", "")),
    ("Бугай Дмитро Кузьмич", ("Дмитро", "Кузьмич", "Бугай")),
    ("Козаченко Петро Іванович", ("Петро", "Іванович", "Козаченко")),
    ("Вдовиченко Марія Іванівна", ("Марія", "Іванівна", "Вдовиченко")),
    ("Попович Петро Іванович", ("Петро", "Іванович", "Попович")),
    ("Гнат Степан Петрович", ("Степан", "Петрович", "Гнат")),
    ("Шевченко Любомир Іванович", ("Любомир", "Іванович", "Шевченко")),     # a name not in the dictionary
    ("Марія Пшенична", ("Марія", "", "Пшенична")),
    ("Вдова Мария Ивановна", ("Мария", "Ивановна", "")),
    ("Мещанин Петр Иванович", ("Петр", "Иванович", "")),
    ("Мария дочь Ивана", ("Мария", "Ивана", "")),
    ("Марія Іванова дочка", ("Марія", "Іванова", "")),
    ("Марія дочка Іванова", ("Марія", "Іванова", "")),
    ("Петра Бугая сн Федор", ("Федор", "Петра", "Бугая")),
    ("Петра Бугая сн҃ъ Федоръ", ("Федоръ", "Петра", "Бугая")),
    ("Федор Петров сын Бугай", ("Федор", "Петров", "Бугай")),
    ("девицу Марію Ивана Сороки дочь", ("Марію", "Ивана", "Сороки")),
    ("вдова Мария Ивана Сороки жена", ("Мария", "", "Сороки")),
])
def test_plain_order(cell, parts):
    assert person_parts(cell) == parts and not person_checked(cell).unsure


@pytest.mark.parametrize("cell,parts", [
    ("Третьяк Яков Антониев", ("Яков", "Антониев", "Третьяк")),
    ("Петро Шевченко Іванович", ("Петро", "Іванович", "Шевченко")),
    ("Козак Петро Іванович", ("Петро", "Іванович", "Козак")),
    ("Гнат Степан", ("Гнат", "", "Степан")),
    ("Петро Попович", ("Петро", "", "Попович")),
    ("Марія Ковалівна", ("Марія", "Ковалівна", "")),
])
def test_order_that_allows_another_reading_is_marked(cell, parts):
    assert person_parts(cell) == parts and person_checked(cell).unsure


PAIRS = """Іванівна Ивановна|Матвіївна Матвеевна|Яківна Яковлевна|Якович Яковлевич|Миколаївна Николаевна
Миколівна Николаевна|Андріївна Андреевна|Сергіївна Сергеевна|Василівна Васильевна|Григорівна Григорьевна
Іллівна Ильинична|Кузьмівна Кузьминична|Хомівна Фоминична|Савівна Саввична|Микитівна Никитична|Луківна Лукинична
Павлівна Павловна|Федорівна Федоровна|Гнатівна Игнатьевна|Михайлівна Михайловна|Юхимівна Ефимовна
Кирилівна Кирилловна|Захарівна Захаровна|Гордіївна Гордеевна|Мусіївна Моисеевна|Кіндратівна Кондратьевна
Костянтинівна Константиновна|Никифорівна Никифоровна|Якимівна Акимовна|Омелянівна Емельяновна|Левівна Львовна
Юріївна Юрьевна|Дмитрівна Дмитриевна|Панасівна Афанасьевна|Йосипівна Иосифовна|Йванівна Ивановна
Кузьмович Кузьмич|Хомич Фомич|Ілліч Ильич|Лукович Лукич|Савович Саввич|Миколич Николаевич
Іванувна Ивановна|Івановна Ивановна|Иванна Ивановна|Степанна Степановна|Иваныч Иванович|Никитишна Микитівна
Кузьминишна Кузьмівна|Николавна Николаевна|Сергевна Сергеевна|Алексевна Алексеевна|Пална Павловна|Палыч Павлович
Іванівни Ивановны|Іванівну Ивановну|Іванівною Ивановной|Івановича Ивановича|Івана Иванова"""


@pytest.mark.parametrize("pair", PAIRS.replace("\n", "|").split("|"))
def test_ukrainian_russian_and_spoken_patronymics_are_one(pair):
    a, b = map(canon_patronymic, pair.split())
    assert a == b and a in KNOWN_GIVEN, (pair, a, b)


@pytest.mark.parametrize("cell,child,father", [
    ("Марія дочка Івана", "мария", "иоанн"), ("Мария Ивана Сороки дочь", "мария", "иоанн"),
    ("Петра Бугая сн Федор", "феодор", "петр"), ("Федор сын Петра Бугая", "феодор", "петр"),
    ("Ивана Сороки дщерь Анна", "анна", "иоанн"), ("Козака Петра Бугая жена Анна дочь Мария", "мария", "петр"),
])
def test_child_and_father_are_not_exchanged(cell, child, father):
    text, head, rel = split_persons(cell)[-1]
    assert rel in ("сын", "дочь")
    assert (nominative_given(person_parts(text)[0]), nominative_given(person_parts(head)[0])) == (child, father)


def test_wife_with_husband_and_father():
    rows = split_persons("Ивана Бугая жена Мария Петра Сороки дочь")
    assert ("Мария", "Ивана Бугая", "жена") in rows and ("Мария", "Петра Сороки", "дочь") in rows


def test_unmarried_daughters_form_of_a_surname():
    for form, surname in (("Шульжівна", "Шульга"), ("Бугаївна", "Бугай"), ("Саєнківна", "Саєнко")):
        assert match_surname(f"Марія {form}", surname, "exact").how == "exact"


@pytest.fixture
def book(tmp_path):
    def birth(n, name, father, mother):
        return {"Город/Село": "с. Вигадане", "Церковь": "Троицкая", "№ (м)": n, "Дата рождения": f"1892-01-0{n}",
                "Имя": name, "Пол": "М", "Отец": father, "Мать": mother, "Файл": f"00{n}.png"}
    write_book(tmp_path / "Вигаданий повіт 1892 рік метрики.xlsx", {
        "birth": [birth(1, "Павел", "Шевченко Петро Іванович", "Ольга Матвіївна"),
                  birth(2, "Яков", "Петр Иванович Шевченко", "Ольга Матвеевна"),
                  birth(3, "Марко", "Гнат Степан", "Анна Петрова"),
                  birth(4, "Лука", "Третьяк Яков Антониев", "Анна Петрова")],
        "marriage": [{"Город/Село": "с. Вигадане", "Церковь": "Троицкая", "№": 1, "Дата": "1892-02-01",
                      "Жених": "Петра Бугая сн Федор, понял себе девицу Марію Ивана Сороки дочь, первым браком",
                      "Невеста": "Марія Ивана Сороки дочь", "Файл": "005.png"}]})
    return tmp_path


def found(*args):
    p = run("search_index.py", *args, "--format", "json")
    assert p.returncode == 0, p.err
    return json.loads(p.out)


def test_one_family_in_two_languages_and_orders(book):
    p = run("families.py", book, "--surname", "Шевченко", "--format", "json")
    res = json.loads(p.out)
    assert len(res["families"]) == 1 and len(res["families"][0]["children"]) == 2, p.out
    assert len(res["families"][0]["mothers"]) == 1 and not res["unsure_names"]
    p = run("families.py", book, "--surname", "Третьяк")
    assert "Порядок слів в імені непевний" in p.out and "прізвище Третьяк (?)" in p.out


def test_marriage_formula_is_searchable(book):
    assert found(book, "--surname", "Сорока", "--given", "Мария", "--patronymic", "Иван")[0]["how"] == "exact"
    assert found(book, "--surname", "Бугай", "--given", "Федор", "--patronymic", "Петр")[0]["how"] == "exact"
    assert not found(book, "--surname", "Бугай", "--given", "Мария")


def test_words_in_another_order_are_a_lead(book):
    rows = found(book, "--surname", "Гнат", "--given", "Степан")
    assert [r["how"] for r in rows] == ["reordered"] and rows[0]["score"] < 1
    assert "з перестановкою слів" in run("search_index.py", book, "--surname", "Гнат", "--given", "Степан").out


def test_running_text_in_another_order(tmp_path):
    (tmp_path / "спогади.md").write_text("Прийшов Степан Вербовий.\n\nБув і Вербовий Степан.\n", encoding="utf-8")
    p = run("search_texts.py", tmp_path, "--term", "Вербовий Степан", "--format", "json")
    hits = json.loads(p.out)["hits"]
    assert [bool(h["reordered"]) for h in hits] == [False, True]
    assert "з перестановкою слів" in run("search_texts.py", tmp_path, "--term", "Вербовий Степан").out
