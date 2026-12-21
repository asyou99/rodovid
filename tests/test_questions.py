"""Questions for relatives: open, and nothing of our own in the copy."""
import json

from conftest import run

ASK = {"question": "Як звали батька вашого діда Степана?", "priority": 1, "topic": "Діди", "whom": "тітка Олена",
       "why": "розрізнити двох Гнатів", "hint": "Гнат"}


def add(book, *rows):
    return run("questions.py", "add", book, "--json", json.dumps(list(rows), ensure_ascii=False))


def test_a_question_that_gives_the_answer_is_refused(tmp_path):
    book = tmp_path / "п.xlsx"
    for bad in ({"question": "Прадіда звали Гнатом?", "hint": "Гнат"}, {"question": "Це було в 1933-му, так?"},
                {"question": "Правда, що він служив?"}, {"question": "Дід помер у 1944-му?", "hint": "1944"}):
        assert add(book, bad).returncode == 2, bad
    assert not book.exists()
    assert add(book, {"question": "Чи не залишилося листів?"}).returncode == 0


def test_the_copy_for_the_relative_has_only_questions(tmp_path):
    book, sheet = tmp_path / "п.xlsx", tmp_path / "для-тітки.md"
    add(book, dict(ASK, priority=2), {"question": "Хто були сусіди?", "priority": 1, "why": "СЕКРЕТ"},
        {"question": "Де служив дядько?", "whom": "дядько Іван"})
    p = run("questions.py", "sheet", book, "--whom", "тітка Олена", "--out", sheet)
    assert p.returncode == 0, p.err
    text = sheet.read_text(encoding="utf-8")
    assert text.index("Хто були сусіди?") < text.index("Як звали батька")
    for hidden in ("Гнат", "СЕКРЕТ", "дядько", "Навіщо"):
        assert hidden not in text
    p = run("questions.py", "sheet", book, "--whom", "тітка Олена", "--out", sheet, "--limit", "1")
    assert "лишилося 1" in p.out


def test_an_answer_says_how_it_is_known(tmp_path):
    book = tmp_path / "п.xlsx"
    add(book, ASK)
    say = lambda **kw: run("questions.py", "answer", book, "--id", "1", "--json", json.dumps(kw, ensure_ascii=False))  # noqa: E731
    assert say(answer="Гнат").returncode == 2
    assert "від кого саме" in say(answer="Гнат", knows="чув від інших").err
    p = say(answer="Гнат", knows="чув від інших", from_whom="від матері", date="2026-12-01")
    assert p.returncode == 0 and "спогад: переповідає" in p.out
    p = say(answer="Гнат Федорович", knows="здогад")
    assert "спогад: невідомо" in p.out
    p = run("questions.py", "list", book, "--all")
    assert "Гнат" in p.out and "Гнат Федорович" in p.out and "відповіли: 1" in p.out


def test_closed_and_repeated_questions(tmp_path):
    book = tmp_path / "п.xlsx"
    add(book, ASK)
    assert add(book, ASK).returncode == 2
    run("questions.py", "close", book, "--id", "1", "--why", "відповів документ E012")
    p = run("questions.py", "sheet", book, "--out", tmp_path / "x.md")
    assert p.returncode == 2 and "немає" in p.err
    assert run("questions.py", "close", book, "--id", "9", "--why", "x").returncode == 2
