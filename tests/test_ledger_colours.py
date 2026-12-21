"""I9: new level colours; old ledgers are repainted so yellow never means
two levels in one file."""
import json
import shutil
import subprocess
import sys

import openpyxl
import pytest

from conftest import ROOT, run

NEW = {"підтверджено": "E2EFDA", "ймовірно": "DDEBF7", "гіпотеза": "FFF2CC", "не знайдено": "F4CCCC"}


def colour(cell):
    return str(cell.fill.fgColor.rgb)[-6:]


def assert_painted(f):
    wb = openpyxl.load_workbook(f)
    ws = wb["Докази"]
    head = [c.value for c in ws[1]]
    lvl = head.index("Рівень")
    for row in ws.iter_rows(min_row=2):
        if row[0].value:
            assert colour(row[0]) == NEW[row[lvl].value], (row[0].value, row[lvl].value, colour(row[0]))
    legend = {r[0].value: colour(r[0]) for r in wb["Легенда"].iter_rows(min_row=2)}
    assert {k: v for k, v in legend.items() if k in NEW} == NEW, legend
    assert "Тотожність" in legend and "Спорідненість" in legend      # the ratings are explained there too


@pytest.fixture
def old_ledger(tmp_path):
    if not shutil.which("git"):
        pytest.skip("git is not available")
    p = subprocess.run(["git", "-C", ROOT, "show", "v0.6.0:skills/evidence-ledger/scripts/ledger.py"],
                       capture_output=True)
    if p.returncode:
        pytest.skip("tag v0.6.0 is not available")
    script = tmp_path / "ledger060.py"
    script.write_bytes(p.stdout)
    f = tmp_path / "old.xlsx"
    claims = [{"person": "А", "claim": "перше", "source": "x", "level": "probable"},
              {"person": "Б", "claim": "друге", "source": "x", "level": "hypothesis"},
              {"person": "В", "claim": "третє", "source": "x", "level": "not_found"}]
    r = subprocess.run([sys.executable, str(script), "add", str(f), "--json", json.dumps(claims, ensure_ascii=False)],
                       capture_output=True)
    assert r.returncode == 0, r.stderr
    return f


def test_new_ledger_uses_new_colours(tmp_path):
    f = tmp_path / "led.xlsx"
    assert run("ledger.py", "add", f, "--json", json.dumps(
        [{"person": "А", "claim": "перше", "source": "x", "level": "probable"},
         {"person": "Б", "claim": "друге", "source": "x", "level": "hypothesis"}], ensure_ascii=False)).returncode == 0
    assert_painted(f)


def test_repaint_command(old_ledger):
    p = run("ledger.py", "repaint", old_ledger)
    assert p.returncode == 0, p.err
    assert_painted(old_ledger)


def test_first_write_repaints_an_old_file(old_ledger):
    p = run("ledger.py", "add", old_ledger, "--json", json.dumps(
        {"person": "Г", "claim": "четверте", "source": "x", "level": "probable"}, ensure_ascii=False))
    assert p.returncode == 0, p.err
    assert_painted(old_ledger)
