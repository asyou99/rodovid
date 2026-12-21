"""0.11.0: a different way of writing the same is no disagreement, a
different letter, number, person or place is."""
import json

import pytest

from compare_readings import form_only, same
from conftest import run
from notes_fixtures import FIRST, SECOND, write


@pytest.mark.parametrize("first,second,field", [
    ("24 л.", "24", "Возраст"),
    ("24 года", "24 лѣтъ", "Возраст"),
    ("дер. Вибли", "Вибли", "Город/Село"),
    ("с. Опішня", "село Опішня", "Місце"),
    ("мещ. Иванъ Петровъ", "мѣщанинъ Иван Петров", "Отец"),
    ("Николай Прокофьевъ Шульга", "Шульга Николай Прокофиев", "Отец"),
    ("козакъ Игнатій Ѳедоровъ Вербовый", "козак Вербовый Игнатий Федоров", "Отец"),
    ("законная жена его Матрона Иванова", "Матрона Иванова", "Мать"),
])
def test_the_same_written_another_way(first, second, field):
    assert same(first, second) or form_only(first, second, field)


@pytest.mark.parametrize("first,second,field", [
    ("24", "21", "Возраст"),
    ("дер. Вибли", "хут. Вибли", "Город/Село"),
    ("с. Петровка", "Петровка Іванъ", "Отец"),
    ("Бугай", "Бугаев", "Восприемники"),
    ("Агафія", "Агрипина", "Мать"),
    ("Иванъ Петровъ", "Петръ Ивановъ", "Отец"),
    ("козакъ Иванъ Петровъ", "мѣщанинъ Иванъ Петровъ", "Отец"),
    ("Иванъ Бугай, Петръ Малый", "Петръ Бугай, Иванъ Малый", "Восприемники"),
    ("жена его Матрона", "вдова Матрона", "Восприемники"),
    ("жена его Матрона", "Матрона", "Восприемники"),
    ("1888-03-05", "1888-05-03", "Дата рождения"),
])
def test_another_person_number_or_place(first, second, field):
    assert not same(first, second) and not form_only(first, second, field)


def test_way_of_writing_is_listed_apart_and_does_not_block(tmp_path):
    a = write(tmp_path / "a.md", FIRST.replace("| 293 | 6 | Пол | Ж | — |", "| 293 | 6 | Возраст | 24 л. | — |"))
    b = write(tmp_path / "b.md", SECOND + "| 293 | 6 | Возраст | 24 | — |\n")
    res = json.loads(run("compare_readings.py", a, b, "--decisive", "Возраст", "--format", "json").out)
    assert res["ok"] and [f["field"] for f in res["form_only"]] == ["Возраст"]
    assert "Різниться лише спосіб запису" in run("compare_readings.py", a, b).out
