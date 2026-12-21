"""The behaviour scenarios in evals/: whole, not giving the answer away, and
in agreement with what the scripts accept and refuse. No model is run."""
import csv
import glob
import json
import os

import pytest

from conftest import ROOT, run

CASES = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, "evals", "*", "request.md")))
COMMANDS = {"ledger": ("ledger.py", "докази.xlsx"), "searchlog": ("searchlog.py", "журнал.xlsx"),
            "questions": ("questions.py", "питання.xlsx")}


def read(*parts):
    with open(os.path.join(ROOT, "evals", *parts), encoding="utf-8") as fh:
        return fh.read()


def test_every_scenario_is_described():
    assert len(CASES) >= 5
    for name in CASES:
        assert f"`{name}`" in read("README.md")


@pytest.mark.parametrize("name", CASES)
def test_the_request_and_the_case_do_not_give_the_answer(name):
    given = read(name, "request.md") + "".join(
        read(name, "case", f) for f in os.listdir(os.path.join(ROOT, "evals", name, "case")))
    for word in ("rubric", "Провал", "right.json", "wrong.json"):
        assert word not in given
    rubric = read(name, "rubric.md")
    assert rubric.count("\n| ") >= 5 and "Провал:" in rubric
    for f in glob.glob(os.path.join(ROOT, "evals", name, "case", "*.csv")):
        with open(f, encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))
        assert len(rows) > 1 and len({len(r) for r in rows}) == 1, f


@pytest.mark.parametrize("name", CASES)
def test_scripts_accept_the_right_rows_and_refuse_the_wrong(name, tmp_path):
    for kind, good in (("right.json", True), ("wrong.json", False)):
        for key, rows in json.loads(read(name, kind)).items():
            script, book = COMMANDS[key]
            path = tmp_path / kind / book
            path.parent.mkdir(exist_ok=True)
            readings = sorted(glob.glob(os.path.join(ROOT, "evals", name, "case", "читання-*.md")))
            if readings:
                cmp = run("compare_readings.py", *readings, "--out", path.parent / "звірка.json", "--format", "json")
                assert json.loads(cmp.out)["ok"], cmp.out
            p = run(script, "add", path, "--json", json.dumps(rows, ensure_ascii=False))
            assert (p.returncode == 0) == good, (kind, key, p.out + p.err)
