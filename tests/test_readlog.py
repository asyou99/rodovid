"""N2: readlog.py — reading log from agent notes files, and run size."""
import json

from conftest import run
from notes_fixtures import FIRST, SECOND, write


def test_summary(tmp_path):
    a, b = write(tmp_path / "a.md", FIRST), write(tmp_path / "b.md", SECOND)
    p = run("readlog.py", "summary", a, b, "--format", "json")
    assert p.returncode == 0, p.err
    res = json.loads(p.out)
    fa = res["files"][0]
    assert fa["read"] == [290, 291, 293] and fa["partly"] == [292] and fa["left"] == [294, 295, 296]
    src = res["sources"][0]
    assert src["line_first"] == "Перше читання: alpha-model (зн. 290–293)"
    assert src["line_second"] == "Друге читання: beta-model (зн. 293)"
    assert src["left"] == [294, 295, 296] and src["partly"] == [292]
    p = run("readlog.py", "summary", a, b)
    assert "Лишилося прочитати: 294–296" in p.out and "Частково читається" in p.out


def test_same_model_is_flagged(tmp_path):
    a = write(tmp_path / "a.md", FIRST)
    b = write(tmp_path / "b.md", SECOND.replace("beta-model", "alpha-model"))
    p = run("readlog.py", "summary", a, b)
    assert "не незалежне" in p.out


def test_plan_over_30(tmp_path):
    res = json.loads(run("readlog.py", "plan", "--from", "121", "--to", "320", "--format", "json").out)
    assert res["images"] == 200 and res["blocks"] == 10 and res["over_limit"]
    assert res["ranges"][0] == "121–140" and res["ranges"][-1] == "301–320"
    p = run("readlog.py", "plan", "--from", "121", "--to", "320")
    assert "Понад 30" in p.out
    res = json.loads(run("readlog.py", "plan", "--from", "121", "--to", "320", "--kind", "headings",
                         "--format", "json").out)
    assert res["blocks"] == 4


def test_plan_small_run(tmp_path):
    res = json.loads(run("readlog.py", "plan", "--from", "5", "--to", "30", "--format", "json").out)
    assert res["images"] == 26 and not res["over_limit"] and res["blocks"] == 2


def test_missing_file_is_a_clear_error(tmp_path):
    p = run("readlog.py", "summary", tmp_path / "немає.md")
    assert p.returncode == 2 and "Traceback" not in p.err


def test_search_agent_files_do_not_break_the_reader_tools(tmp_path):
    from notes_fixtures import SEARCHER
    s = write(tmp_path / "s.md", SEARCHER)
    a = write(tmp_path / "a.md", FIRST)
    p = run("readlog.py", "summary", a, s)
    assert p.returncode == 0, p.err
    assert "файл пошуку" in p.out
    p = run("compare_readings.py", a, s)
    assert p.returncode == 2 and "Traceback" not in p.err
    p = run("index_writer.py", "add", tmp_path / "x.xlsx", "--sheet", "birth", "--from-agent-file", s)
    assert p.returncode == 2 and "Traceback" not in p.err


def test_plan_census_blocks_of_ten():
    res = json.loads(run("readlog.py", "plan", "--from", "121", "--to", "160", "--kind", "census",
                         "--format", "json").out)
    assert res["block"] == 10 and res["blocks"] == 4


NOTES = """# Нотатки агента
- Джерело: {source}
- DGS: {dgs}
- Знімки: {images}
- Вид читання: {kind}
- Модель: {model}
- Агент: scan-reader

## Знімки
| Знімок | Стан | Знайдено | Фрагмент |
|---|---|---|---|
| {images} | прочитано | акт | — |
"""


def two(tmp_path, first, second, images=("12", "12"), dgs=("—", "—")):
    a = write(tmp_path / "a.md", NOTES.format(source=first, dgs=dgs[0], images=images[0], kind="перше читання",
                                              model="alpha-model"))
    b = write(tmp_path / "b.md", NOTES.format(source=second, dgs=dgs[1], images=images[1], kind="друге читання",
                                              model="beta-model"))
    return json.loads(run("readlog.py", "summary", a, b, "--format", "json").out)["sources"]


def test_one_source_in_two_wordings_is_one_source(tmp_path):
    code = "3:1:3QHJ-TEST-ABC"
    for first, second, more in (
            ("ДАПО, ф. 1011, оп. 14; спр. 10, акт c", "ДАПО, ф. 1011 оп. 14 — спр. 10 — акт c", {}),
            ("ДАПО, ф. 1011, оп. 14, спр. 10", "ДАПО 1011-14-10, метрична книга", {}),
            ("метрична книга Котельви", "Котельва, народження 1888", {"dgs": ("007767513", "7767513")}),
            ("FamilySearch, картки", "картка працівника", {"images": (code, code)}),
            ("спр. 10, акт c", "спр. 10 — акт c", {})):
        src = two(tmp_path, first, second, **more)
        assert len(src) == 1, (first, second)
        assert "alpha-model" in src[0]["line_first"] and "beta-model" in src[0]["line_second"]


def test_other_files_of_one_fond_stay_apart(tmp_path):
    assert len(two(tmp_path, "ДАПО, ф. 1011, оп. 14, спр. 10", "ДАПО, ф. 1011, оп. 14, спр. 11")) == 2
    assert len(two(tmp_path, "Котельва", "Котельва", dgs=("007767513", "007767514"))) == 2
    assert len(two(tmp_path, "Котельва", "Опішня")) == 2
