"""The log of searches: «не знайдено» only with its limits."""
import json

import openpyxl

from conftest import run

EMPTY = {"goal": "хрещення Степана Вербового", "source": "покажчик Котельви", "query": "Вербовий Степан",
         "filters": "1885–1890", "roles": "дитина, батьки", "reviewed": "14 із 14 рядків",
         "control": "знайдено: Сокирко Параска, 1891", "limits": "поручителі", "result": "не знайдено"}


def add(book, row, *more):
    return run("searchlog.py", "add", book, "--json", json.dumps(row, ensure_ascii=False), *more)


def test_not_found_needs_its_limits_and_a_control_search(tmp_path):
    book = tmp_path / "журнал.xlsx"
    for key in ("filters", "roles", "reviewed", "limits", "control"):
        p = add(book, {k: v for k, v in EMPTY.items() if k != key})
        assert p.returncode == 2 and not book.exists(), key
    p = add(book, dict(EMPTY, control="не знайдено: Сокирко Параска"))
    assert p.returncode == 2 and "не вдалося" in p.err
    assert add(book, EMPTY).returncode == 0


def test_found_needs_a_link(tmp_path):
    p = add(tmp_path / "ж.xlsx", {"goal": "a", "source": "b", "query": "c", "result": "знайдено"})
    assert p.returncode == 2 and "без посилання" in p.err


def test_the_same_search_needs_a_new_ground(tmp_path):
    book = tmp_path / "журнал.xlsx"
    add(book, EMPTY)
    p = add(book, EMPTY)
    assert p.returncode == 2 and "№ 1" in p.err
    p = add(book, EMPTY, "--again", "у покажчик додали 1889 рік")
    assert p.returncode == 0
    ws = openpyxl.load_workbook(book)["Журнал пошуків"]
    assert ws.max_row == 3 and "повторно: у покажчик додали" in str([c.value for c in ws[3]])


def test_a_failed_search_may_be_repeated(tmp_path):
    book = tmp_path / "журнал.xlsx"
    row = {"goal": "a", "source": "b", "query": "c", "result": "не вдалося", "limits": "сайт не відповів"}
    assert add(book, row).returncode == 0 and add(book, row).returncode == 0


def test_a_corrected_name_reopens_the_searches(tmp_path):
    book = tmp_path / "журнал.xlsx"
    add(book, EMPTY)
    add(book, dict(EMPTY, goal="шлюб Дзюби", query="Дзюба"))
    p = run("searchlog.py", "redo", book, "--text", "вербовий", "--why", "у книзі Вербовой")
    assert "(1)" in p.out
    p = run("searchlog.py", "summary", book)
    assert "повторити: 1" in p.out and "було: не знайдено" in p.out and p.returncode == 0
    assert add(book, EMPTY).returncode == 0          # after `redo` the same words are allowed


def test_the_log_lives_in_the_source_map(tmp_path):
    book = tmp_path / "карта.xlsx"
    run("sourcemap.py", "init", book)
    assert add(book, EMPTY).returncode == 0
    assert openpyxl.load_workbook(book).sheetnames == ["Карта джерел", "Статуси", "Журнал пошуків"]
    assert run("sourcemap.py", "summary", book).returncode == 0


def test_hand_edits_are_noticed(tmp_path):
    book = tmp_path / "журнал.xlsx"
    add(book, EMPTY)
    wb = openpyxl.load_workbook(book)
    ws = wb["Журнал пошуків"]
    ws.cell(row=2, column=[c.value for c in ws[1]].index("Чого це не охоплює") + 1).value = None
    wb.save(book)
    p = run("searchlog.py", "summary", book)
    assert p.returncode == 1 and "Чого це не охоплює" in p.out


def test_ukrainian_titles_and_unknown_fields(tmp_path):
    book = tmp_path / "ж.xlsx"
    p = add(book, {"Кого чи що шукали": "a", "Де": "b", "Запит дослівно": "c", "Результат": "не вдалося"})
    assert p.returncode == 0, p.err
    assert add(book, {"goal": "a", "хто": "b", "колір": "c"}).returncode == 2
