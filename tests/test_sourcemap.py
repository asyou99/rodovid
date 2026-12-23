"""N5: sourcemap.py — the source map as data with a gate on «онлайн немає → запит»."""
import datetime as dt
import json

import pytest
import sourcemap as sm

from conftest import run

TODAY = dt.date.today()


def d(days_ago):
    return (TODAY - dt.timedelta(days=days_ago)).isoformat()


def rows():
    return [
        {"record": "Метрики Троицкой церкви", "years": "1880–1890", "archive": "ТЕСТ-архів", "ref": "1-1-1",
         "online": "DGS 000000001", "our_place": "так", "status": "прочитано"},
        {"record": "Ревізька казка", "years": "1858", "archive": "ТЕСТ-архів", "ref": "2-2-2",
         "status": "онлайн немає → запит", "fs_checked": d(3), "duck_checked": d(3), "archive_checked": d(2)},
        {"джерело": "Сповідні розписи", "роки": "1800–1810", "архів": "ТЕСТ-архів", "шифр": "3-3-3",
         "статус": "не відкривали"},
    ]


def add(f, data, *extra):
    return run("sourcemap.py", "add", f, "--json", json.dumps(data, ensure_ascii=False), *extra)


def test_add_and_export(tmp_path):
    f = tmp_path / "map.xlsx"
    p = add(f, rows())
    assert p.returncode == 0, p.err
    p = run("sourcemap.py", "export-md", f)
    assert p.returncode == 0 and "| Ревізька казка | 1858 | ТЕСТ-архів 2-2-2 |" in p.out, p.out


def test_request_needs_three_checks(tmp_path):
    f = tmp_path / "map.xlsx"
    bad = dict(rows()[1], ref="9-9-9")
    del bad["duck_checked"]
    p = add(f, bad)
    assert p.returncode != 0 and "Duck Inspector" in p.err
    p = add(f, dict(rows()[1], ref="9-9-9", status="онлайн немає -> запит"))
    assert p.returncode == 0, p.err


def test_future_date_and_bad_status_refused(tmp_path):
    f = tmp_path / "map.xlsx"
    p = add(f, dict(rows()[1], fs_checked=(TODAY + dt.timedelta(days=5)).isoformat()))
    assert p.returncode != 0
    p = add(f, dict(rows()[0], status="майже прочитано"))
    assert p.returncode != 0 and "не з переліку" in p.err
    p = add(f, dict(rows()[0], status="частково (зн. 12–40)"))
    assert p.returncode == 0, p.err


def test_unknown_key_and_duplicate(tmp_path):
    f = tmp_path / "map.xlsx"
    assert add(f, dict(rows()[0], stattus="прочитано")).returncode != 0
    assert add(f, rows()).returncode == 0
    p = add(f, rows()[:1])
    assert p.returncode != 0 and "вже є" in p.err


def test_update_goes_through_the_gate(tmp_path):
    f = tmp_path / "map.xlsx"
    add(f, rows())
    p = run("sourcemap.py", "update", f, "--ref", "3-3-3", "--status", "онлайн немає → запит")
    assert p.returncode != 0
    p = run("sourcemap.py", "update", f, "--ref", "3-3-3", "--status", "онлайн немає → запит",
            "--fs-checked", d(1), "--duck-checked", d(1), "--archive-checked", d(1))
    assert p.returncode == 0, p.err


def test_summary_shows_old_checks(tmp_path):
    f = tmp_path / "map.xlsx"
    add(f, rows() + [{"record": "Ревізія 1850", "archive": "ТЕСТ-архів", "ref": "4-4-4",
                      "status": "онлайн немає → запит", "fs_checked": d(90), "duck_checked": d(3),
                      "archive_checked": d(3)}])
    p = run("sourcemap.py", "summary", f, "--older-than", "30")
    assert p.returncode == 0, p.err
    assert "4-4-4" in p.out and "каталог FamilySearch" in p.out and "Ще не відкривали" in p.out
    assert "2-2-2" not in p.out.split("старші за", 1)[1].split("Ще не", 1)[0]


def test_archive_request_lists_cases_and_flags_old_checks(tmp_path):
    f = tmp_path / "map.xlsx"
    add(f, rows())
    p = run("sourcemap.py", "archive-request", f)
    assert p.returncode == 0 and "2-2-2" in p.out and "1-1-1" not in p.out, p.out
    p = run("sourcemap.py", "archive-request", f, "--older-than", "1")
    assert p.returncode == 1 and "повторіть" in p.out


def test_reconcile_lists(tmp_path):
    fs = tmp_path / "fs.txt"
    fs.write_text("# FamilySearch\n1011-1-10\tМетрики DGS 1\nф. 1011, оп. 1, спр. 11–12 | DGS 2\n"
                  "Р-2020-1-5 суд\n745-1-063\n", encoding="utf-8")
    ar = tmp_path / "ar.txt"
    ar.write_text("ф.1011 оп.1 спр.10 Метрична книга\n1011/1/12\n"
                  "1011-1-13 Метрична книга, 1890 https://example.org/inventories/1/\n"
                  "2020-1-5\n745-1-63\nбез шифру\n1011-1-20..15\n", encoding="utf-8")
    out = tmp_path / "new.json"
    p = run("sourcemap.py", "reconcile", fs, ar, "--archive-name", "ТЕСТ-архів", "--json-out", out)
    assert p.returncode == 0, p.err
    assert "Є в обох: 3." in p.out, p.out
    only_ar = p.out.split("Лише в архіві")[1].split("Лише у FamilySearch")[0]
    assert "1011-1-13" in only_ar and "1011-1-12" not in only_ar, p.out
    assert "1011-1-11 — DGS 2" in p.out.split("Лише у FamilySearch")[1], p.out
    assert "архів 2020-1-5 = FamilySearch Р-2020-1-5" in p.out, p.out
    assert "без шифру" in p.out and "Незрозумілий діапазон" in p.out, p.out
    rows = json.loads(out.read_text(encoding="utf-8"))
    assert rows == [{"record": "Метрична книга, 1890", "ref": "1011-1-13", "status": "не відкривали",
                     "note": f"немає у списку FamilySearch (звірка {TODAY.isoformat()})",
                     "archive": "ТЕСТ-архів", "online": "https://example.org/inventories/1/"}]
    f = tmp_path / "map.xlsx"
    p = run("sourcemap.py", "add", f, "--from", out)
    assert p.returncode == 0, p.err


@pytest.mark.parametrize("line,cases,desc", [
    ("ф. Р-9126 оп. 32 спр. 33, 34, 35", "33 34 35", ""),
    ("ф. 1011, оп. 1, спр. 2, 5–7 метричні книги", "2 5 6 7", "метричні книги"),
    ("1011-1-33, 34 і 36", "33 34 36", ""), ("ф. 1011 оп. 1 спр. 12а, спр. 13", "12а 13", ""),
    ("ф. 1011, оп. 1, спр. 5, 1890–1895, шлюби", "5", "1890–1895, шлюби"),
    ("ф. 1011, оп. 1, спр. 1890, 1891", "1890 1891", ""), ("ф. 1011 оп. 1 спр. 33, 34 арк.", "33", "34 арк."),
    ("ф. 1011 оп. 1 спр. 5, 12 квітня 1890", "5", "12 квітня 1890"),
    ("ф. 1011 оп. 1 спр. 5, 12.04.1890", "5", "12.04.1890"), ("1011-1-5, 1882 рік", "5", "1882 рік")])
def test_lists_of_cases(line, cases, desc):
    refs, text = sm.parse_ref_line(line)
    assert " ".join(r[3] for r in refs) == cases and text == desc


def test_a_second_reference_in_one_line_is_not_lost_silently(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("ф. 1011 оп. 1 спр. 5; ф. 1011 оп. 2 спр. 7\n", encoding="utf-8")
    cases, skipped = sm.read_case_list(str(f))
    assert len(cases) == 1 and "ще один шифр" in skipped[0]


def test_a_case_only_the_person_can_open_needs_its_address(tmp_path):
    f = tmp_path / "map.xlsx"
    row = {"record": "Газета, 1937", "ref": "5-5-5", "status": "Онлайн, потрібен вхід чи оплата"}
    p = add(f, row)
    assert p.returncode != 0 and "точну адресу" in p.err
    assert add(f, dict(row, online="https://example.org/5")).returncode == 0
    p = run("sourcemap.py", "summary", f)
    assert "Відкрити може лише людина" in p.out and "https://example.org/5" in p.out
    p = run("sourcemap.py", "archive-request", f)
    assert "5-5-5" not in p.out                          # it is online: nothing to order
