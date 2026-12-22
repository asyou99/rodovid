"""One date reader for the comparison, the family report and GEDCOM."""
import pytest
from conftest import run

import compare_readings as cr
import family_report as fr
import gedcom_export as ge
import record_dates as rd

FEB = ("", (1930, 2, 25), None)


@pytest.mark.parametrize("text", [
    "25 февраля 1930", "25/II февраля 1930 года", "25/II 1930", "25.02.1930", "25.II.1930 г.", "1930-02-25",
    "25 лютого 1930", "25-го лютого 1930 року", "25 февр. 1930 г.".replace("февр", "фев"), "Февраля 25, 1930",
    "25/ІІ 1930", "25\u00a0февраля 1930"])
def test_one_day_in_many_spellings(text):
    assert tuple(rd.parse(text)) == FEB


@pytest.mark.parametrize("text,kind,first,last", [
    ("березень 1945", "", (1945, 3, 0), None), ("січень 1980", "", (1980, 1, 0), None),
    ("у 1930 році", "", (1930, 0, 0), None), ("3–4.05.1938", "BET", (1938, 5, 3), (1938, 5, 4)),
    ("між 1930 і 1933", "BET", (1930, 0, 0), (1933, 0, 0)), ("1930-1933 рр.", "BET", (1930, 0, 0), (1933, 0, 0)),
    ("близько 1993", "ABT", (1993, 0, 0), None), ("не раніше 1930", "AFT", (1930, 0, 0), None),
    ("до лютого 1918 року", "BEF", (1918, 2, 0), None), ("29.02.1900", "", (1900, 2, 29), None)])
def test_other_dates(text, kind, first, last):
    assert tuple(rd.parse(text)) == (kind, first, last)


@pytest.mark.parametrize("text", ["31.02.1930", "25/III февраля 1930", "24", "24 л.", "5/226", "весна 1933",
                                  "1933-1930", "3:1:ABCD-1", "", None, "Бугай", "13.13.1930"])
def test_nothing_is_made_up(text):
    assert rd.parse(text) is None


@pytest.mark.parametrize("a,b", [
    ("25 февраля 1930", "25/II февраля 1930 года"), ("5 мая 1949 г.", "5 мая 1949"), ("25.02.1930", "25 лютого 1930"),
    ("14 марта", "14/III"), ("Марта 14", "14 марта"), ("близько 1870", "бл. 1870")])
def test_two_readings_of_one_date_agree(a, b):
    assert cr.form_only(a, b, "Дата") and cr.form_only(b, a, "Дата")


@pytest.mark.parametrize("a,b", [
    ("25 февраля 1930", "26 февраля 1930"), ("25 февраля 1930", "25 марта 1930"), ("25 февраля 1930", "февраль 1930"),
    ("14 марта", "14 мая"), ("5/226", "5.226"), ("близько 1870", "1870"), ("1870", "1871")])
def test_different_dates_stay_a_disagreement(a, b):
    assert not cr.form_only(a, b, "Дата")


@pytest.mark.parametrize("text,date", [
    ("близько 1993", "ABT 1993"), ("приблизно 1993", "ABT 1993"), ("8 лютого 1930", "8 FEB 1930"),
    ("березень 1945", "MAR 1945"), ("3–4.05.1938", "BET 3 MAY 1938 AND 4 MAY 1938"),
    ("між 1930 і 1933", "BET 1930 AND 1933"), ("8 лютого 1930 року", "8 FEB 1930")])
def test_gedcom_dates_in_words(text, date):
    assert ge.gedcom_date(text)[0] == date


@pytest.mark.parametrize("text,birth,death", [
    ("народився 1870 року; заарештований 1930", True, False), ("родилася", True, False), ("розстріл", False, True),
    ("розстріляний 9 травня 1938", False, True), ("загинув", False, True), ("загибель на фронті", False, True),
    ("страчений", False, True), ("убитъ въ бою", False, True), ("засуджений до розстрілу", False, False),
    ("приговорен к расстрелу", False, False), ("народила сина", False, False), ("арешт", False, False)])
def test_words_of_birth_and_death(text, birth, death):
    assert (rd.is_birth(text), rd.is_death(text)) == (birth, death)


# ------------------------------------------------------- the report and the ledger
def make(tmp_path, rows):
    led, rep = tmp_path / "докази.xlsx", tmp_path / "звіт.xlsx"
    import json
    run("ledger.py", "init", led)
    p = run("ledger.py", "add", led, "--json", json.dumps(rows, ensure_ascii=False))
    assert p.returncode == 0, p.err
    if not rep.exists():
        assert run("family_report.py", "init", rep, "--ledger", led).returncode == 0
    return led, rep


def row(person, event, date, place="", **kw):
    return dict({"person": person, "claim": f"{event} {date}", "event": event, "date": date, "place": place,
                 "source": "книга пам'яті, с. 7", "level": "probable", "origin": "звіт"}, **kw)


def people(rep):
    return {p["name"]: p for p in fr._rows(fr._open(str(rep)), "people")}


def add(led, rows):
    import json
    p = run("ledger.py", "add", led, "--json", json.dumps(rows, ensure_ascii=False))
    assert p.returncode == 0, p.err


def test_shooting_is_a_death_and_he_was_born_is_a_birth(tmp_path):
    led, rep = make(tmp_path, [row("Петро Сорока", "народився", "1895", "Котельва"),
                               row("Петро Сорока", "розстріл", "9 травня 1938", "Полтава")])
    run("family_report.py", "from-ledger", rep)
    p = people(rep)["Петро Сорока"]
    assert (p["birth"], p["birth_place"], p["death"], p["death_place"]) == ("1895", "Котельва", "9 травня 1938", "Полтава")
    run("family_report.py", "add", rep, "--sheet", "settings", "--json", '{"field": "Початкова особа", "value": "P001"}')
    assert "без доказу" not in run("family_report.py", "check", rep).out
    run("gedcom_export.py", "build", rep, "--out", tmp_path / "a.ged")
    ged = (tmp_path / "a.ged").read_text(encoding="utf-8")
    assert "1 BIRT\n2 DATE 1895" in ged.replace("\r", "") and "1 DEAT\n2 DATE 9 MAY 1938" in ged.replace("\r", "")


def test_new_dates_reach_a_person_who_is_already_there(tmp_path):
    led, rep = make(tmp_path, [row("Петро Сорока", "народження", "1895")])
    run("family_report.py", "from-ledger", rep)
    add(led, [row("Петро Сорока", "смерть", "1938", "Полтава"), row("Петро Сорока", "хрещення", "12.06.1896")])
    run("family_report.py", "add", rep, "--sheet", "settings", "--json", '{"field": "Початкова особа", "value": "P001"}')
    assert "є дати, яких немає у звіті" in run("family_report.py", "check", rep).out
    out = run("family_report.py", "from-ledger", rep).out
    p = people(rep)["Петро Сорока"]
    assert (p["birth"], p["death"], p["death_place"], p["evidence"]) == ("1895", "1938", "Полтава", "E001, E002")
    assert "Дописано порожні поля (1)" in out and "людей: 0" in out
    assert "є дати, яких немає" not in run("family_report.py", "check", rep).out


def test_a_date_of_the_person_is_never_overwritten(tmp_path):
    led, rep = make(tmp_path, [row("Петро Сорока", "народження", "1895")])
    run("family_report.py", "from-ledger", rep)
    wb = fr._open(str(rep))
    ws = wb["Люди"]
    ws.cell(row=2, column=5, value="14 березня 1896")
    wb.save(rep)
    out = run("family_report.py", "from-ledger", rep).out
    assert people(rep)["Петро Сорока"]["birth"] == "14 березня 1896"
    assert "Дати різняться" in out and "«14 березня 1896»" in out and "«1895»" in out


def test_people_taken_out_of_the_report_stay_out(tmp_path):
    led, rep = make(tmp_path, [row("Петро Сорока", "народження", "1895"), row("Іван Бугай", "арешт", "1930")])
    run("family_report.py", "from-ledger", rep)
    wb = fr._open(str(rep))
    ws = wb["Люди"]
    ws.cell(row=2, column=2, value="Петро Іванович Сорока")           # the full name now
    ws.delete_rows(3)                                                 # not a relative
    wb.save(rep)
    run("family_report.py", "add", rep, "--sheet", "settings", "--json",
        '{"field": "Не додавати з реєстру", "value": "Іван Бугай"}')
    out = run("family_report.py", "from-ledger", rep).out
    assert set(people(rep)) == {"Петро Іванович Сорока"}
    assert "людей: 0" in out and "ці докази вже стоять у P001 Петро Іванович Сорока" in out


def test_two_events_in_one_row_are_named(tmp_path):
    led, rep = make(tmp_path, [row("Петро Сорока", "арешт, розстріл", "1938")])
    out = run("family_report.py", "from-ledger", rep).out
    assert people(rep)["Петро Сорока"]["death"] == "" and "Кілька подій в одному рядку" in out
