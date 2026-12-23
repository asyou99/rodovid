"""The catalogue of sources: the table itself and the search in it."""
import argparse
import datetime as dt
import json

import sources
from conftest import run

DAY = dt.date(2026, 12, 23)


def ids(rows):
    return [r["id"] for r in rows]


def test_the_table_is_in_order():
    rows = sources.load()
    assert len(rows) >= 70
    assert sources.problems(rows, DAY) == []


def test_the_table_names_no_unread_page_as_read():
    for r in sources.load():
        assert (r["стан"] == "не відкрито") == (not r["перевірено"]), r["id"]


def test_place_is_found_by_any_form_of_its_name():
    assert sources.same_place("Полтава", "Полтавська губернія")
    assert sources.same_place("Лубни", "Лубенська округа")
    assert sources.same_place("Котельви", "Котельва")
    assert sources.same_place("Полтавська область", "Полтавська губернія")
    assert not sources.same_place("Полтава", "Полонне")
    assert not sources.same_place("Харків", "Полтавська область")


def test_kotelva_metric_books_come_from_the_old_governorate():
    near, wide = sources.select(sources.load(), ["Котельва"], (1880, 1900), sources.parse_types(["метрики"]))
    assert {"daho-40", "daso-745", "dapo-1011-14"} <= set(ids(near))        # split between the archives by years
    assert "dapo-r9126-32" not in ids(near)          # Soviet years only
    assert all("україна" in sources.parts(r["місця"]) for r in wide)


def test_soviet_registers_by_raion():
    near, _ = sources.select(sources.load(), ["Котельва"], (1944, 1944), sources.parse_types(["ЗАГС"]))
    assert "dapo-r9126-32" in ids(near)


def test_a_village_alone_is_reminded_of_its_oblast():
    p = run("sources.py", "find", "--place", "Котельва", "--type", "ЗАГС")
    assert "на всю область" in p.out and "[B] Книги актів цивільного стану Полтавщини" not in p.out
    p = run("sources.py", "find", "--place", "Котельва", "--place", "Полтавська область", "--type", "ЗАГС")
    assert "на всю область" not in p.out and "Книги актів цивільного стану Полтавщини" in p.out


def test_an_unknown_place_says_what_to_do_and_an_empty_answer_has_its_limits():
    p = run("sources.py", "find", "--place", "Неіснуючий")
    assert p.returncode == 0 and "немає місця: Неіснуючий" in p.out and "губернію" in p.out
    p = run("sources.py", "find", "--place", "Котельва", "--years", "1500", "--class", "C")
    assert "межа каталогу" in p.out


def test_wrong_words_are_named():
    assert "Невідомий вид запису" in run("sources.py", "find", "--type", "паспорти").err
    assert run("sources.py", "find", "--years", "1920-1880").returncode == 2
    assert run("sources.py", "find", "--extra", "нема.tsv").returncode == 2


def test_rows_go_into_the_source_map(tmp_path):
    out, book = tmp_path / "нові.json", tmp_path / "карта.xlsx"
    p = run("sources.py", "find", "--place", "Котельва", "--type", "метрики", "--to-map", out)
    assert p.returncode == 0, p.err
    rows = json.loads(out.read_text(encoding="utf-8"))
    assert rows and all(r["status"] == "не відкривали" and r["ref"] for r in rows)
    p = run("sourcemap.py", "add", book, "--from", out)
    assert p.returncode == 0, p.err


def test_own_table_and_its_mistakes(tmp_path):
    good = ["moje", "B", "Мій покажчик", "", "", "https://example.org/x", "Котельва", "1900", "1910", "шлюби", "так",
            "2026-12-01", "прочитано", ""]
    own = tmp_path / "мої.tsv"
    own.write_text("\n".join("\t".join(x) for x in (sources.HEAD, good)) + "\n", encoding="utf-8")
    p = run("sources.py", "find", "--place", "Котельва", "--years", "1905", "--extra", own)
    assert "Мій покажчик" in p.out
    bad = good[:]
    bad[1], bad[7], bad[8], bad[9], bad[11] = "Z", "1910", "1900", "весілля", "2099-01-01"
    own.write_text("\n".join("\t".join(x) for x in (sources.HEAD, bad)) + "\n", encoding="utf-8")
    p = run("sources.py", "check", "--extra", own)
    assert p.returncode == 1
    for word in ("клас «Z»", "роки навпаки", "види весілля", "ще не настала"):
        assert word in p.out, (word, p.out)


def test_pages_opened_long_ago_are_listed(capsys):
    args = argparse.Namespace(extra=None, older_than=180)
    assert sources.check(args, today=dt.date(2027, 12, 1)) == 0
    assert "понад 180 дн. тому" in capsys.readouterr().out


def test_poltava_inventories_and_restored_births_are_offered():
    def near(years, kind):
        return ids(sources.select(sources.load(), ["Полтавська область"], years, sources.parse_types([kind]))[0])
    assert {"dapo-r9126-ponovleni", "commons-dapo-opysy"} <= set(near((1890, 1910), "народження"))
    assert "dapo-r9106" in near((1945, 1946), "остарбайтер")
