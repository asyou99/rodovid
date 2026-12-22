"""The log of searches: «не знайдено» only with its limits."""
import json

import openpyxl

from conftest import run

EMPTY = {"goal": "хрещення Степана Вербового", "source": "покажчик Котельви", "query": "Вербовий Степан",
         "filters": "1885–1890", "roles": "дитина, батьки", "reviewed": "14 із 14 рядків",
         "control": "знайдено: Сокирко Параска, 1891", "limits": "поручителі", "result": "не знайдено",
         "place_covered": "так: 214 рядків із Котельви"}


def add(book, row, *more):
    return run("searchlog.py", "add", book, "--json", json.dumps(row, ensure_ascii=False), *more)


def test_not_found_needs_its_limits_and_a_control_search(tmp_path):
    book = tmp_path / "журнал.xlsx"
    for key in ("filters", "roles", "reviewed", "limits", "control", "place_covered"):
        p = add(book, {k: v for k, v in EMPTY.items() if k != key})
        assert p.returncode == 2 and not book.exists(), key
    p = add(book, dict(EMPTY, control="не знайдено: Сокирко Параска"))
    assert p.returncode == 2 and "не вдалося" in p.err
    assert add(book, EMPTY).returncode == 0


def test_pages_read_one_after_another_are_their_own_control(tmp_path):
    book = tmp_path / "ж.xlsx"
    p = add(book, dict(EMPTY, control="суцільне читання:"))
    assert p.returncode == 2
    assert add(book, dict(EMPTY, control="суцільне читання: номери 1–214 без пропусків")).returncode == 0


def test_a_reading_without_a_control_is_neither_found_nor_failed(tmp_path):
    book = tmp_path / "ж.xlsx"
    old = {"date": "не записано", "goal": "a", "source": "b", "query": "не записано", "reviewed": "зн. 1–38, усі",
           "limits": "не записано, хто читав", "result": "не бачили"}
    assert add(book, {k: v for k, v in old.items() if k != "limits"}).returncode == 2
    p = add(book, dict(old, control="не знайдено: Сокирко"))
    assert p.returncode == 2 and "не вдалося" in p.err
    assert add(book, old).returncode == 0
    assert add(book, old).returncode == 2                       # the same again needs a ground
    full = dict(old, date="2026-12-01", filters="1890", roles="дитина", control="знайдено: Дзюба", result="не знайдено",
                place_covered="так: Котельва є в переліку")
    assert add(book, dict(old, result="не знайдено")).returncode == 2
    assert add(book, full).returncode == 0
    p = run("searchlog.py", "summary", book)
    assert p.returncode == 0 and "контролю немає" in p.out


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


def test_a_source_without_the_village_has_not_answered(tmp_path):
    book = tmp_path / "ж.xlsx"
    p = add(book, dict(EMPTY, place_covered="ні"))
    assert p.returncode == 2 and "не бачили" in p.err and not book.exists()
    assert add(book, dict(EMPTY, place_covered="так")).returncode == 2             # says nothing about how it is known
    assert add(book, dict(EMPTY, place_covered="не за місцем")).returncode == 0
    assert add(book, dict(EMPTY, query="Вербовий", place_covered="ні", result="не бачили")).returncode == 0


def test_a_row_can_be_corrected_and_keeps_what_it_said(tmp_path):
    book = tmp_path / "ж.xlsx"
    add(book, EMPTY)
    fix = lambda obj, *more: run("searchlog.py", "update", book, "--id", "1", "--json",             # noqa: E731
                                 json.dumps(obj, ensure_ascii=False), *more)
    assert fix({"result": "не бачили"}).returncode == 2                                            # why?
    assert fix({"result": "знайдено"}, "--why", "є").returncode == 2                               # no link
    assert fix({"result": "повторити"}, "--why", "є").returncode == 2
    p = fix({"result": "не бачили", "place_covered": "ні"}, "--why", "Котельви в покажчику немає")
    assert p.returncode == 0, p.err
    ws = openpyxl.load_workbook(book)["Журнал пошуків"]
    row = dict(zip([c.value for c in ws[1]], [c.value for c in ws[2]]))
    assert row["Результат"] == "не бачили" and row["Чи є в джерелі це місце"] == "ні"
    assert "Котельви в покажчику немає" in row["Коли повторити"] and "«не знайдено»" in row["Коли повторити"]
    assert ws.max_row == 2 and "нічого не змінено" in fix({"result": "не бачили"}, "--why", "є").out
    p = run("searchlog.py", "update", book, "--id", "9", "--json", "{}", "--why", "є")
    assert p.returncode == 2 and "немає рядка" in p.err


def test_a_log_from_an_older_version_goes_on_working(tmp_path):
    book = tmp_path / "ж.xlsx"
    add(book, EMPTY)
    wb = openpyxl.load_workbook(book)
    ws = wb["Журнал пошуків"]
    ws.delete_cols([c.value for c in ws[1]].index("Чи є в джерелі це місце") + 1)
    wb.save(book)
    assert run("searchlog.py", "summary", book).returncode == 0
    assert "№ 1" in run("searchlog.py", "find", book, "--text", "Вербов").out
    assert add(book, dict(EMPTY, query="Вербова")).returncode == 0
    ws = openpyxl.load_workbook(book)["Журнал пошуків"]
    col = [c.value for c in ws[1]].index("Чи є в джерелі це місце") + 1
    assert ws.cell(2, col).value is None and ws.cell(3, col).value.startswith("так")
