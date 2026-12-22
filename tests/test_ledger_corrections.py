"""0.9.0: a correction keeps the old value and the reason, takes
«підтверджено» off, and names the conclusions that rest on the row."""
import json

import openpyxl
import pytest

import ledger
from conftest import KIN, make_compare, run

SCAN = "https://www.familysearch.org/ark:/61903/3:1:TEST-SCAN"


@pytest.fixture
def led(tmp_path):
    make_compare(tmp_path)
    f = tmp_path / "led.xlsx"
    done = {"source": "книга 1888", "image": "зн. 293", "link": SCAN, "level": "confirmed",
            "read_by": "scan-reader", "read_model": "Alpha", "checked_by": "evidence-verifier",
            "checked_model": "Beta", "compare_file": "cmp.json", **KIN}
    p = run("ledger.py", "add", f, "--json", json.dumps([
        {"person": "Тихон Шульга", "claim": "син Николая", "transcript": "Тихонъ Николаевъ", **done},
        {"person": "Анна Шульга", "claim": "сестра Тихона", "source": "висновок", "level": "probable",
         "based_on": "E001"},
        {"person": "Діомид Шульга", "claim": "дядько Анни", "source": "висновок", "level": "hypothesis",
         "based_on": "E002"},
        {"person": "Петро Бугай", "claim": "поручитель 1888", "source": "книга 1888", "level": "probable"},
    ], ensure_ascii=False))
    assert p.returncode == 0, p.err
    return f


def row(f, cid):
    return next(r for r in ledger._rows(str(f)) if r["id"] == cid)


def journal(f):
    wb = openpyxl.load_workbook(f)
    return ledger._journal_rows(wb)


def up(f, cid, *args):
    return run("ledger.py", "update", f, "--id", cid, *args)


def test_correction_needs_a_reason(led):
    p = up(led, "E001", "--claim", "син Петра")
    assert p.returncode != 0 and "--reason" in p.err
    assert row(led, "E001")["claim"] == "син Николая" and journal(led) == []


def test_changed_claim_loses_confirmed_and_keeps_the_old_value(led):
    p = up(led, "E001", "--claim", "син Петра", "--reason", "по батькові прочитано інакше")
    assert p.returncode == 0, p.err
    r = row(led, "E001")
    assert r["level"] == "ймовірно" and not r["identity"] and not r["kinship"] and not r["candidates"]
    assert r["reading"] == "підтверджено"                      # the words were not read anew
    e = next(e for e in journal(led) if e["field"] == "Твердження")
    assert (e["old"], e["new"], e["reason"], e["kind"]) == (
        "син Николая", "син Петра", "по батькові прочитано інакше", "виправлення")
    assert e["review"] == "E002, E003"
    assert any(e["field"] == "Рівень" and e["old"] == "підтверджено" for e in journal(led))


def test_changed_transcript_clears_the_check(led):
    p = up(led, "E001", "--transcript", "Тихонъ Никитинъ", "--reason", "повторне читання")
    assert p.returncode == 0, p.err
    r = row(led, "E001")
    assert not r["checked_by"] and not r["compare_file"] and not r["reading"] and r["level"] == "ймовірно"
    assert any(e["field"] == "Файл звірки" and e["old"] == "cmp.json" for e in journal(led))


def test_wording_only_keeps_the_level(led):
    p = up(led, "E001", "--claim", "син Николая Шульги", "--wording-only", "--reason", "дописано прізвище")
    assert p.returncode == 0, p.err
    assert row(led, "E001")["level"] == "підтверджено"
    assert [e["kind"] for e in journal(led)] == ["зміна"]
    assert run("ledger.py", "affected", led).returncode == 0


def test_new_claim_can_be_confirmed_at_once_with_new_ratings(led):
    p = up(led, "E001", "--claim", "син Петра", "--reason", "виправлено", "--level", "confirmed")
    assert p.returncode != 0 and "identity" in p.err
    p = up(led, "E001", "--claim", "син Петра", "--reason", "виправлено", "--level", "confirmed",
           "--identity", "підтверджено", "--kinship", "підтверджено", "--candidates", "Петро Іванов, помер 1870")
    assert p.returncode == 0, p.err
    assert row(led, "E001")["level"] == "підтверджено"


def test_affected_review_and_done(led):
    assert run("ledger.py", "affected", led).returncode == 0
    p = run("ledger.py", "affected", led, "--id", "E001")
    assert p.returncode == 0 and "E002" in p.out and "E003" in p.out and "E004" not in p.out
    assert up(led, "E001", "--claim", "син Петра", "--reason", "інше читання").returncode == 0
    p = run("ledger.py", "affected", led)
    assert p.returncode == 1 and "E002" in p.out and "E003" in p.out
    p = run("ledger.py", "done", led)
    assert p.returncode == 1 and "E002" in p.out and "перегляньте висновок" in p.out
    assert "E002" in run("ledger.py", "summary", led).out
    p = run("ledger.py", "review", led, "--id", "E002", "--reason", "сестринство видно з розпису 1880")
    assert p.returncode == 0, p.err
    p = up(led, "E003", "--level", "not_found", "--reason", "висновок відпав")
    assert p.returncode == 0, p.err
    p = run("ledger.py", "affected", led)
    assert p.returncode == 0, p.out
    # a later correction opens them again
    assert up(led, "E001", "--claim", "син Семена", "--reason", "ще раз").returncode == 0
    assert run("ledger.py", "affected", led).returncode == 1


def test_filling_in_an_empty_field_is_not_a_correction(led):
    p = up(led, "E004", "--date", "1888-02-03")
    assert p.returncode == 0, p.err
    assert journal(led) == []


@pytest.mark.parametrize("value,word", [("E099", "немає рядків"), ("E002", "сам на себе"), ("усі", "потрібні ID")])
def test_based_on_is_checked(led, value, word):
    p = up(led, "E002", "--based-on", value)
    assert p.returncode != 0 and word in p.err


def test_circle_of_conclusions_does_not_hang(led):
    assert up(led, "E001", "--based-on", "E003").returncode == 0
    p = run("ledger.py", "affected", led, "--id", "E001")
    assert p.returncode == 0 and "E003" in p.out


def test_review_needs_a_reason_and_a_row(led):
    assert run("ledger.py", "review", led, "--id", "E002", "--reason", " ").returncode != 0
    assert run("ledger.py", "review", led, "--id", "E099", "--reason", "так").returncode != 0


def test_a_conclusion_written_after_the_correction_does_not_wait(led):
    run("ledger.py", "update", led, "--id", "E004", "--claim", "хрещений батько 1888", "--reason", "графа інша")
    run("ledger.py", "add", led, "--json", json.dumps(
        {"person": "Петро Бугай", "claim": "сусід Тихона", "source": "висновок", "level": "hypothesis",
         "based_on": "E001, E004"}, ensure_ascii=False))
    p = run("ledger.py", "affected", led)
    assert p.returncode == 0, p.out                                  # E005 was drawn from the corrected row
    run("ledger.py", "update", led, "--id", "E004", "--claim", "поручитель 1889", "--reason", "інший рік")
    p = run("ledger.py", "affected", led)
    assert p.returncode == 1 and "E005" in p.out                      # the next correction does concern it
