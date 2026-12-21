"""0.11.0: what is confirmed without a scan of its own (family knowledge, a
conclusion from confirmed rows), certificates, and «не знайдено» with a control."""
import json

import pytest

from conftest import KIN, make_compare, run
from ledger import has_control

FATHER = {"person": "Остап Гайовий", "claim": "син Івана Гайового", "origin": "знає родина",
          "source": "зі слів Остапа Гайового, 21.12.2026", "reasoning": "його батько", "level": "confirmed"}


def add(path, *claims):
    return run("ledger.py", "add", path, "--json", json.dumps(list(claims), ensure_ascii=False))


@pytest.fixture
def book(tmp_path):
    make_compare(tmp_path)
    return tmp_path / "докази.xlsx"


def scanned(person, claim, **kw):
    return {"person": person, "claim": claim, "source": "тестова книга", "image": "зн. 5", "transcript": "…",
            "read_by": "scan-reader", "read_model": "Alpha", "checked_by": "evidence-verifier",
            "checked_model": "Beta", "compare_file": "cmp.json", "level": "confirmed", **KIN, **kw}


def test_a_link_the_teller_knows_is_confirmed_without_a_scan(book):
    p = add(book, FATHER)
    assert p.returncode == 0, p.err
    assert run("ledger.py", "check", book).returncode == 0
    p = run("ledger.py", "done", book)
    assert p.returncode == 0, p.out
    assert "без посилання" not in run("ledger.py", "summary", book).out


@pytest.mark.parametrize("change,word", [
    ({"claim": "народився в Опішні"}, "родинний зв'язок"),
    ({"date": "1955"}, "окремим рядком"),
    ({"source": ""}, "хто це каже"),
    ({"reasoning": ""}, "звідки знає"),
    ({"origin": "спогад: переповідає"}, "знає родина"),
])
def test_family_knowledge_has_its_limits(book, change, word):
    p = add(book, {**FATHER, **change})
    assert p.returncode != 0 and word in p.out + p.err


def test_a_date_from_the_family_is_probable(book):
    assert add(book, {**FATHER, "claim": "народився 1955 року", "date": "1955", "level": "probable"}).returncode == 0


def test_an_official_certificate_has_no_ceiling(book):
    paper = {"person": "Іван Гайовий", "claim": "син Семена Гайового", "source": "свідоцтво про народження, 1955",
             "image": "фото 1", "read_by": "scan-reader", "checked_by": "людина", "checked_kind": "людина",
             "fragment": "фото-1.jpg", "level": "confirmed", **KIN}
    p = add(book, {**paper, "origin": "довідка"})
    assert p.returncode != 0 and "витяг" in p.out + p.err
    p = add(book, {**paper, "origin": "довідка ЗАГС"})
    assert p.returncode == 0, p.err


def conclusion(**kw):
    return {"person": "Семен Гайовий", "claim": "брат Марії Гайової", "source": "E001 і E002", "origin": "висновок",
            "based_on": "E001, E002", "identity": "підтверджено", "kinship": "підтверджено",
            "candidates": "інших сімей із такими батьками в парафії немає", "reasoning": "ті самі батьки",
            "level": "confirmed", **kw}


def test_a_conclusion_is_as_firm_as_its_rows(book):
    rows = [scanned("Семен Гайовий", "син Андрія й Параски"), scanned("Марія Гайова", "дочка Андрія й Параски")]
    p = add(book, *rows, conclusion())
    assert p.returncode == 0, p.err
    assert run("ledger.py", "check", book).returncode == 0
    # one of the rows is lowered later: the conclusion no longer passes
    assert run("ledger.py", "update", book, "--id", "E002", "--level", "probable",
               "--reason", "друге читання інше").returncode == 0
    p = run("ledger.py", "check", book)
    assert p.returncode == 1 and "E002" in p.out and "E003" in p.out


@pytest.mark.parametrize("based_on", ["E001", "E001, E004", "E001, E003"])
def test_a_conclusion_needs_two_confirmed_rows_of_others(book, based_on):
    rows = [scanned("Семен Гайовий", "син Андрія й Параски"), scanned("Марія Гайова", "дочка Андрія й Параски")]
    assert add(book, *rows, conclusion(based_on=based_on)).returncode != 0


def test_two_conclusions_cannot_hold_each_other(book):
    a = conclusion(id="E001", based_on="E002, E003")
    b = conclusion(id="E002", claim="брат Петра Гайового", based_on="E001, E003")
    assert add(book, a, b, scanned("Марія Гайова", "дочка Андрія", id="E003")).returncode != 0


@pytest.mark.parametrize("text,ok", [
    ("контроль: знайдено шлюб 1889 року тим самим пошуком", True),
    ("суцільне читання: зн. 1–38", True),
    ("coverage 1890–1892: усі місяці", True),
    ("журнал № 3", True),
    ("журнал пошуків, № 12", True),
    ("контроль:", False),
    ("в індексі немає", False),
    ("", False),
])
def test_not_found_names_its_control(book, text, ok):
    assert has_control({"reasoning": text}) == ok
    p = add(book, {"person": "Параска Сокирко", "claim": "хрещення 1890–1892", "source": "Михайлівська церква",
                   "reasoning": text, "level": "not_found"})
    assert (p.returncode == 0) == ok, p.out + p.err


def test_lowering_to_not_found_is_never_refused_but_named(book):
    assert add(book, {"person": "Параска Сокирко", "claim": "хрещена 1890", "source": "індекс",
                      "level": "probable"}).returncode == 0
    p = run("ledger.py", "update", book, "--id", "E001", "--level", "not_found")
    assert p.returncode == 0, p.err
    p = run("ledger.py", "done", book)
    assert p.returncode == 0 and "не бачили" in p.out


def test_a_probable_row_does_not_stop_the_search(book):
    assert add(book, scanned("Семен Гайовий", "син Андрія", level="probable", checked_by="", checked_model="",
                             compare_file="", identity="ймовірно", kinship="ймовірно")).returncode == 0
    p = run("ledger.py", "done", book)
    assert p.returncode == 0 and "не зупиняє пошуку" in p.out
