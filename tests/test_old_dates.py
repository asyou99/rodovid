"""Feasts, the two calendars and Cyrillic numerals."""
import datetime as dt

import pytest

import old_dates as od
from conftest import run


def test_new_style_and_weekday_agree_with_the_standard_library():
    for day in ((1700, 2, 29), (1765, 9, 14), (1800, 3, 1), (1900, 2, 29), (1918, 1, 31)):
        new = dt.date(*od.to_new(day))
        assert od.to_old((new.year, new.month, new.day)) == day
        assert od.WEEKDAYS[new.weekday()] == od.weekday(day)
    assert od.to_new((1918, 1, 31)) == (1918, 2, 13)            # the last old-style day of the civil calendar


@pytest.mark.parametrize("year, new", [(1917, (4, 15)), (1933, (4, 16)), (2024, (5, 5)), (2026, (4, 12))])
def test_easter(year, new):
    day = od.easter(year)
    assert od.to_new(day)[1:] == new and od.weekday(day) == "неділя"


def test_easter_is_always_a_sunday():
    assert all(od.weekday(od.easter(y)) == "неділя" and (3, 22) <= od.easter(y)[1:] <= (4, 25)
               for y in range(1650, 1960))


@pytest.mark.parametrize("name, year, day", [
    ("Покрова", 1893, (1893, 10, 1)), ("на Покрову", 1893, (1893, 10, 1)), ("Покровъ".rstrip("ъ"), 1893, (1893, 10, 1)),
    ("Зелені свята", 1931, (1931, 5, 18)), ("третій день Великодня", 1907, (1907, 4, 24)),
    ("другий день Різдва", 1890, (1890, 12, 26)), ("Кузьми й Дем'яна", 1900, (1900, 11, 1))])
def test_feasts_by_the_names_people_use(name, year, day):
    assert [d for _, d in od.feast(name, year)] == [day]


def test_a_fast_has_two_ends():
    (_, first), (_, last) = od.feast("Петрівка", 1883)
    assert first == (1883, 6, 13) and last == (1883, 6, 28)


def test_christmas_of_a_new_style_year_is_named():
    p = run("old_dates.py", "feast", "Різдво", "1919")
    assert "25 грудня 1919 ст. ст. = 7 січня 1920 н. ст." in p.out and "у 1919 році це свято — 7 січня 1919" in p.out


@pytest.mark.parametrize("letters, value", [
    ("҂аѱѯє", 1765), ("҂а҃ѱ.л҃в", 1732), ("аі", 11), ("ѳі", 19), ("к҃е".replace("е", "є"), 25), ("рк҃г", 123), ("н", 50), ("и", 8)])
def test_letter_numerals(letters, value):
    assert od.number(letters) == value


@pytest.mark.parametrize("args, why", [
    (("number", "ии"), "одного розряду"), (("number", "вк"), "більший розряд"), (("number", "щ"), "не буквене число"),
    (("number", "҂"), "немає буквеного числа"), (("feast", "День кооперації", "1925"), "немає в переліку"),
    (("feast", "Покрова"), "Додайте рік"), (("convert", "вересень 1893"), "потрібні день"),
    (("convert", "29.02.1900", "--from", "new"), "29 лютого 1900 року немає")])
def test_user_errors_are_one_line(args, why):
    p = run("old_dates.py", *args)
    assert p.returncode == 2 and why in p.err and "Traceback" not in p.err and len(p.err.strip().splitlines()) == 1


def test_both_ways():
    assert "13 жовтня 1893 н. ст., п'ятниця" in run("old_dates.py", "convert", "01.10.1893").out
    assert run("old_dates.py", "convert", "13.10.1893", "--from", "new").out.startswith("1 жовтня 1893 ст. ст.")
