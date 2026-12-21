"""An invented family for the report tests and for a sample report:

  python3 tests/report_fixtures.py FOLDER      # writes the ledger and the report workbook

Nobody here existed; the places are real, the records are not.
"""
from __future__ import annotations

import json
import os
import sys

import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conftest import KIN, make_compare, run  # noqa: E402

SCAN = "https://www.familysearch.org/ark:/61903/3:1:TEST-"


def read(n, **kw):
    """A row whose reading was confirmed by two models."""
    row = {"source": "ф. 000, оп. 1, спр. 7, метрична книга", "image": f"зн. {n}", "link": f"{SCAN}{n}",
           "read_by": "scan-reader", "read_model": "Alpha", "checked_by": "evidence-verifier",
           "checked_model": "Beta", "compare_file": "cmp.json", "origin": "оригінал", "level": "confirmed"}
    row.update(kw)
    return row


def ledger_rows():
    return [
        read(12, person="Степан Вербовий", claim="син Гната Вербового і Мотрі", event="хрещення", date="1888-03-14",
             place="Котельва", transcript="Марта 14 крещенъ Стефанъ, родители: козакъ Игнатій Ѳедоровъ Вербовый "
                                          "и законная жена его Матрона", fragment="фрагменти/E001.png", **KIN),
        read(40, person="Гнат Вербовий", claim="син Федора Вербового", event="шлюб", date="1882-10-20",
             place="Котельва", transcript="женихъ козакъ Игнатій Ѳедоровъ Вербовый, 24 л.",
             reasoning="по батькові названо в записі, але в парафії був ще один Гнат Федорович", origin="оригінал",
             identity="ймовірно", kinship="підтверджено", candidates="Гнат Федорів Вербовий, міщанин, 1855 р. н.",
             reading="підтверджено", level="probable"),
        {"person": "Федір Вербовий", "claim": "брат Лук'яна Вербового", "source": "сповідний розпис 1846",
         "level": "hypothesis", "reasoning": "один двір у розписі, спорідненість не названо", "origin": "оригінал",
         "kinship": "гіпотеза"},
        read(77, person="Параска Сокирко", claim="дочка Омеляна Сокирка", event="хрещення", date="1891-10-28",
             place="Опішня", transcript="крещена Параскева, отецъ козакъ Емиліанъ Ивановъ Сокирко", **KIN),
        {"person": "Степан Вербовий", "claim": "помер у 1944 році", "event": "смерть", "date": "1944",
         "place": "Котельва", "source": "спогади онуки, с. 12", "level": "probable", "origin": "спогад: переповідає"},
        {"person": "Мотря Вербова", "claim": "дівоче прізвище", "source": "метрики 1880–1884, повні (coverage)",
         "level": "not_found"},
        read(90, person="Степан Вербовий", claim="шлюб із Параскою Сокирко", event="шлюб", date="1912-02-05",
             place="Опішня", **KIN),
    ]


PEOPLE = [
    # id, name, maiden, sex, birth, place, death, place, living, evidence
    ("P001", "Ганна Степанівна Вербова", "", "ж", "1914", "Котельва", "1989", "Полтава", "ні", "M001"),
    ("P002", "Степан Гнатович Вербовий", "", "ч", "1888-03-14", "Котельва", "1944", "Котельва", "", "E001, E005"),
    ("P003", "Параска Омелянівна Вербова", "Сокирко", "ж", "1891-10-28", "Опішня", "1933", "", "", "E004"),
    ("P004", "Гнат Федорович Вербовий", "", "ч", "1858", "Котельва", "1919", "Котельва", "", "E002"),
    ("P005", "Мотря Вербова", "", "ж", "1862", "", "", "", "ні", ""),
    ("P006", "Омелян Іванович Сокирко", "", "ч", "1860", "Опішня", "", "", "", "E004"),
    ("P007", "Федір Вербовий", "", "ч", "1830", "Котельва", "1891", "", "", "E003"),
    ("P008", "Лук'ян Вербовий", "", "ч", "1826", "Котельва", "", "", "", "E003"),
    ("P009", "Іван Степанович Вербовий", "", "ч", "1920", "Котельва", "1943", "", "", "M002"),
    ("P010", "Петро Якович Тарапата", "", "ч", "1910", "Диканька", "1975", "Полтава", "", ""),
    ("P011", "Олена Петрівна Тарапата", "", "ж", "1946", "Полтава", "", "", "так", ""),
    ("P012", "Микола Петрович Тарапата", "", "ч", "1950", "Полтава", "", "", "", ""),
    ("P013", "Горпина Вербова", "Лободенко", "ж", "1870", "", "", "", "ні", ""),
    ("P014", "Яким Гнатович Вербовий", "", "ч", "1896", "Котельва", "1930", "", "", ""),
    ("P015", "Яків Тарапата", "", "ч", "1880", "Диканька", "", "", "", ""),
]
LINKS = [
    ("P001", "батько", "P002", "", "M001"), ("P001", "мати", "P003", "", "M001"),
    ("P002", "батько", "P004", "рідний", "E001"), ("P002", "мати", "P005", "рідний", "E001"),
    ("P004", "батько", "P007", "", "E002"), ("P003", "батько", "P006", "", "E004"),
    ("P002", "подружжя", "P003", "", "E007"), ("P004", "подружжя", "P005", "", "E001"),
    ("P004", "подружжя", "P013", "", ""), ("P009", "батько", "P002", "", "M002"), ("P009", "мати", "P003", "", "M002"),
    ("P001", "подружжя", "P010", "", ""), ("P011", "мати", "P001", "", "M001"), ("P011", "батько", "P010", "", ""),
    ("P012", "мати", "P001", "", ""), ("P012", "батько", "P010", "", ""), ("P014", "батько", "P004", "", ""),
    ("P014", "мати", "P013", "", ""), ("P010", "батько", "P015", "", ""),
]
STORIES = [
    {"order": 1, "title": "Двір біля ярмаркового майдану", "people": "P002, P004", "evidence": "E001, E002",
     "text": "Гнат Вербовий записаний козаком Котельви. У 1888 році в нього і Мотрі народився син Степан.\n"
             "По батькові Гната прочитано надійно, але в тій самій парафії жив ще один Гнат Федорович, тож зв'язок "
             "із Федором поки ймовірний."},
    {"order": 2, "title": "Дорога до Диканьки", "people": "P011", "evidence": "",
     "text": "Олена переказує, що родина їздила до Диканьки двома возами."},
]


def picture(path, lines):
    from PIL import Image, ImageDraw, ImageFont
    font = next((f for f in ("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
                             "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf") if os.path.exists(f)), None)
    im = Image.new("RGB", (1300, 90 + 70 * len(lines)), "#E9DFC8")
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(font, 42) if font else ImageFont.load_default()
    for n, line in enumerate(lines):
        d.text((40, 40 + 70 * n), line if font else "test", fill="#3A2B1C", font=f)
    im.save(path)


def transcription_book(path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Особи"
    ws.append(["Особа (як написано)", "Прізвище", "Ім'я", "По батькові", "Хто це за текстом", "Дати", "Місця",
               "Документ", "Сторінка (файл)", "Рівень", "Примітка"])
    ws.append(["Ганна Вербова", "Вербова", "Ганна", "", "авторка, дочка Степана й Параски", "1914", "Котельва",
               "Спогади Ганни", "с. 3 (003.jpg)", "ймовірно", None])
    ws.append(["брат Іван", None, "Іван", "", "брат авторки, син Степана", "1920; 1943", None,
               "Спогади Ганни", "с. 5 (005.jpg)", "ймовірно", None])
    ws.append(["Прокіп Дзюба", "Дзюба", "Прокіп", "", "сусід", None, None, "Спогади Ганни", "с. 6 (006.jpg)",
               "ймовірно", None])
    wb.save(path)


def make_case(folder):
    """The whole case in `folder`; returns the path of the report workbook."""
    folder = str(folder)
    os.makedirs(os.path.join(folder, "фрагменти"), exist_ok=True)
    from pathlib import Path
    make_compare(Path(folder))
    try:
        picture(os.path.join(folder, "фрагменти", "E001.png"),
                ["Марта 14 крещенъ Стефанъ, родители:", "козакъ Игнатій Ѳедоровъ Вербовый", "и законная жена его Матрона"])
    except ImportError:
        pass
    led, book = os.path.join(folder, "вербові-докази.xlsx"), os.path.join(folder, "вербові-звіт.xlsx")
    trans = os.path.join(folder, "Спогади — особи, місця, розбіжності.xlsx")

    def ok(p):
        assert p.returncode == 0, p.out + p.err
        return p

    dump = lambda x: json.dumps(x, ensure_ascii=False)                                  # noqa: E731
    ok(run("ledger.py", "add", led, "--json", dump(ledger_rows())))
    transcription_book(trans)
    ok(run("family_report.py", "init", book, "--ledger", "вербові-докази.xlsx", "--title", "Рід Вербових із Котельви"))
    ok(run("family_report.py", "import-mentions", book, trans, "--surname", "Вербов", "--surname", "Степана"))
    keys = ("id", "name", "maiden", "sex", "birth", "birth_place", "death", "death_place", "living", "evidence")
    ok(run("family_report.py", "add", book, "--sheet", "people", "--json", dump(
        [dict(zip(keys, p)) for p in PEOPLE])))
    ok(run("family_report.py", "add", book, "--sheet", "links", "--json", dump(
        [dict(zip(("person", "relation", "relative", "nature", "evidence"), x)) for x in LINKS])))
    ok(run("family_report.py", "add", book, "--sheet", "stories", "--json", dump(STORIES)))
    ok(run("family_report.py", "add", book, "--sheet", "settings", "--json", dump([
        {"field": "Початкова особа", "value": "P001"}, {"field": "Підзаголовок", "value": "Вигадана родина для зразка"},
        {"field": "Вступ", "value": "Цей зразок показує, як виглядає родинний звіт. Усі люди й записи вигадані."}])))
    ok(run("family_report.py", "assign", book, "--person", "P001", "--mentions", "M001"))
    ok(run("family_report.py", "assign", book, "--person", "P009", "--mentions", "M002"))
    return book


if __name__ == "__main__":
    print(make_case(sys.argv[1]))
