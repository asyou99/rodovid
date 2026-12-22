"""0.9.0: reading, identity and kinship are rated separately; a well-read
record does not by itself confirm who the parents are."""
import json

import openpyxl
import pytest

import ledger
from conftest import KIN, make_compare, run

SCAN = "https://www.familysearch.org/ark:/61903/3:1:TEST-SCAN"


def claim(**kw):
    c = {"person": "Тихон Шульга", "claim": "син Николая", "source": "книга 1888", "image": "зн. 293",
         "link": SCAN, "level": "confirmed", "read_by": "scan-reader", "read_model": "Alpha",
         "checked_by": "evidence-verifier", "checked_model": "Beta", "compare_file": "cmp.json", **KIN}
    c.update(kw)
    return {k: v for k, v in c.items() if v is not None}


def add(tmp_path, *claims):
    make_compare(tmp_path)
    return run("ledger.py", "add", tmp_path / "led.xlsx", "--json", json.dumps(list(claims), ensure_ascii=False))


def rows(tmp_path):
    return ledger._rows(str(tmp_path / "led.xlsx"))


@pytest.mark.parametrize("text", ["син Николая", "дочка Івана", "дружина Петра", "батько — Прокіп",
                                  "мати Ганна", "рідний брат Діомида", "онук Семена", "вдова Якова",
                                  "сын Николая", "son of Mykola", "троє дітей: Іван, Петро, Анна"])
def test_kinship_words(text):
    assert ledger.is_kinship({"claim": text})


@pytest.mark.parametrize("text", ["народився 1880", "помер до 1900", "хрещений батько Іван Бугай",
                                  "крестная мать Анна", "поручитель на шлюбі 1888", "козак, 45 років",
                                  "синельник у Борзні", "член братства"])
def test_not_kinship(text):
    assert not ledger.is_kinship({"claim": text})


@pytest.mark.parametrize("field", ["identity", "kinship", "candidates", "origin", "reasoning"])
def test_confirmed_kinship_needs_every_field(tmp_path, field):
    p = add(tmp_path, claim(**{field: None}))
    assert p.returncode != 0 and field in p.err, p.err


def test_confirmed_kinship_with_ratings_passes_and_fills_the_reading(tmp_path):
    p = add(tmp_path, claim())
    assert p.returncode == 0, p.err
    r = rows(tmp_path)[0]
    assert (r["level"], r["reading"], r["identity"], r["kinship"]) == ("підтверджено",) * 4


@pytest.mark.parametrize("empty", ["немає", "ні", "-", " нема. "])
def test_bare_no_is_not_an_answer_about_candidates(tmp_path, empty):
    p = add(tmp_path, claim(candidates=empty))
    assert p.returncode != 0 and "candidates" in p.err


@pytest.mark.parametrize("field", ["identity", "kinship"])
def test_level_is_capped_by_the_weakest_rating(tmp_path, field):
    p = add(tmp_path, claim(**{field: "ймовірно"}))
    assert p.returncode != 0 and "найслабшу" in p.err
    p = add(tmp_path, claim(**{field: "ймовірно"}, level="probable", reading="підтверджено"))
    assert p.returncode == 0, p.err
    out = run("ledger.py", "summary", tmp_path / "led.xlsx").out
    assert "ще не доведені" in out and "E001" in out


def test_reading_rating_goes_through_the_reading_gate(tmp_path):
    p = add(tmp_path, claim(level="probable", reading="підтверджено", checked_by=None))
    assert p.returncode != 0 and "незалежної перевірки" in p.err


def test_word_that_only_looks_like_kinship(tmp_path):
    extra = dict(identity=None, candidates=None, origin=None, reasoning=None)
    p = add(tmp_path, claim(claim="записаний як син козака", **{**extra, "kinship": None}))
    assert p.returncode != 0 and "не стосується" in p.err
    p = add(tmp_path, claim(claim="записаний як син козака", **{**extra, "kinship": "не стосується"}))
    assert p.returncode == 0, p.err


def test_birth_needs_no_kinship_rating(tmp_path):
    p = add(tmp_path, claim(claim="народився 1880", **{k: None for k in KIN}))
    assert p.returncode == 0, p.err


@pytest.mark.parametrize("origin,level,ok", [
    ("індекс", "confirmed", False), ("спогад: бачив сам", "confirmed", False), ("звіт", "confirmed", False),
    ("спогад: переповідає", "probable", True), ("спогад", "probable", True),
    ("чуже дерево", "probable", False), ("чуже дерево", "hypothesis", True), ("копія", "confirmed", True),
    ("слова у справі", "confirmed", True), ("допит", "probable", True), ("анкета", "probable", True)])
def test_origin_sets_a_ceiling(tmp_path, origin, level, ok):
    p = add(tmp_path, claim(origin=origin, level=level))
    assert (p.returncode == 0) == ok, p.err
    if not ok:
        assert "щонайбільше" in p.err


def test_a_conclusion_names_the_rows_it_is_drawn_from(tmp_path):
    p = add(tmp_path, claim(origin="висновок", level="probable"))
    assert p.returncode == 1 and "Спирається на" in p.err
    assert add(tmp_path, claim(level="probable")).returncode == 0
    p = add(tmp_path, claim(origin="висновок", level="probable", claim="той самий чоловік", based_on="E001"))
    assert p.returncode == 0, p.err


def test_unknown_words_are_refused(tmp_path):
    assert "Походження" in add(tmp_path, claim(origin="хтось казав")).err
    assert "Тотожність" in add(tmp_path, claim(identity="майже")).err
    p = add(tmp_path, claim(level="probable", origin="спогад", identity="probable"))
    assert p.returncode == 0, p.err
    assert rows(tmp_path)[0]["origin"] == "спогад: невідомо" and rows(tmp_path)[0]["identity"] == "ймовірно"


def test_copies_of_one_act_are_one_piece_of_evidence(tmp_path):
    base = dict(level="probable", person="Тихон Шульга")
    p = add(tmp_path,
            claim(**base, claim="шлюб 1888, оригінал", act="шлюб 1888 № 5"),
            claim(**base, claim="шлюб 1888, консисторська копія", act="Шлюб 1888  № 5", origin="копія"),
            claim(**base, claim="сповідний розпис 1880", act="розпис 1880, двір 12"),
            claim(**base, based_on="E001, E002, E003"))
    assert p.returncode == 0, p.err
    out = run("ledger.py", "summary", tmp_path / "led.xlsx").out
    assert "один доказ" in out and "окремих актів: 2" in out


def test_row_confirmed_before_090_is_named_but_not_lowered(tmp_path):
    f = tmp_path / "led.xlsx"
    assert add(tmp_path, claim()).returncode == 0
    wb = openpyxl.load_workbook(f)
    ws = wb["Докази"]
    head = {c.value: c.column for c in ws[1]}
    for title in ("Прочитання", "Тотожність", "Спорідненість", "Інші кандидати", "Походження відомостей"):
        ws.cell(row=2, column=head[title]).value = None
    wb.save(f)
    p = run("ledger.py", "check", f)
    assert p.returncode == 1 and "рівень не змінено" in p.out
    p = run("ledger.py", "done", f)
    assert p.returncode == 1 and "лише прочитання" in p.out
    # a new link can still be written, the level stays and the row is named
    p = run("ledger.py", "update", f, "--id", "E001", "--link", SCAN + "-2")
    assert p.returncode == 0 and "⚠" in p.out, p.err
    assert rows(tmp_path)[0]["level"] == "підтверджено"
    p = run("ledger.py", "update", f, "--id", "E001", "--identity", "підтверджено", "--kinship", "підтверджено",
            "--candidates", "тезок у парафії немає: індекс 1860–1890", "--origin", "оригінал")
    assert p.returncode == 0, p.err
    assert run("ledger.py", "check", f).returncode == 0
