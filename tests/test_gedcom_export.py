"""The tree as GEDCOM: no hypotheses, sources with every link, the living by name."""
import json
import re

import pytest

import gedcom_export as ge
from conftest import run
from report_fixtures import make_case


@pytest.fixture(scope="module")
def case(tmp_path_factory):
    return make_case(tmp_path_factory.mktemp("рід"))


def build(case, tmp_path, *args):
    out = tmp_path / "рід.ged"
    p = run("gedcom_export.py", "build", case, "--out", out, *args)
    assert p.returncode == 0, p.err
    raw = out.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf0 HEAD\r\n") and raw.endswith(b"0 TRLR\r\n")
    return p, raw.decode("utf-8-sig").replace("\r\n", "\n")


def record(text, name):
    return next(r for r in re.split(r"\n(?=0 )", text) if f"1 NAME {name}" in r)


def test_hypotheses_stay_out(case, tmp_path):
    p, text = build(case, tmp_path)
    for name in ("Горпина", "Лук'ян", "Тарапата/\n1 SEX M"):
        assert name not in text
    assert "P013 Горпина Вербова" in p.out and "гіпотеза" not in text.lower().replace("гіпотез у файлі немає", "")


def test_links_and_facts_carry_their_sources(case, tmp_path):
    _, text = build(case, tmp_path)
    r = record(text, "Степан Гнатович /Вербовий/")
    assert "2 DATE 14 MAR 1888" in r and "за старим стилем" in r
    assert "3 PAGE зн. 12, рядок E001" in r and "3 QUAY 3" in r
    assert "4 TEXT Марта 14 крещенъ Стефанъ" in r
    assert "батько: підтверджено (E001); мати: підтверджено (E001)" in r
    fam = next(x for x in re.split(r"\n(?=0 )", text) if "1 MARR" in x)
    assert "2 DATE 5 FEB 1912" in fam and "2 PLAC Опішня" in fam


def test_dates_without_evidence(case, tmp_path):
    p, text = build(case, tmp_path)
    assert "2 DATE 1858" not in text and "P004 Гнат Федорович Вербовий — дата народження: 1858" in p.out
    _, text = build(case, tmp_path, "--with-unsourced")
    assert "2 DATE 1858" in text and "Без доказу в реєстрі." in text


def test_living_people(case, tmp_path):
    p, text = build(case, tmp_path)
    r = record(text, "Олена Петрівна /Тарапата/")
    assert "1 RESN confidential" in r
    for tag in ("BIRT", "SOUR", "NOTE", "PLAC", "1946"):
        assert tag not in r
    _, text = build(case, tmp_path, "--living", "hide")
    assert "Олена" not in text and "1 NAME Жива людина //" in text


def test_only_confirmed(case, tmp_path):
    p, text = build(case, tmp_path, "--only-confirmed")
    assert "рівень: ймовірно" not in text and text.count(" INDI") == 1


def test_names_of_married_women(case, tmp_path):
    _, text = build(case, tmp_path)
    assert "1 NAME Параска Омелянівна /Сокирко/\n2 TYPE birth\n1 NAME Параска Омелянівна /Вербова/\n2 TYPE married" in text
    assert "1 NAME Мотря /Вербова/\n2 TYPE married" in text


@pytest.mark.parametrize("text,date", [
    ("1888-03-14", "14 MAR 1888"), ("14.03.1888", "14 MAR 1888"), ("1888-03", "MAR 1888"), ("03.1888", "MAR 1888"),
    ("1888", "1888"), ("бл. 1858", "ABT 1858"), ("≈1858", "ABT 1858"), ("до 1891", "BEF 1891"),
    ("після 1891", "AFT 1891"), ("1858–1860", "BET 1858 AND 1860"), ("1858 або 1860", "BET 1858 AND 1860"),
    ("навесні 1891", "(навесні 1891)"), ("1888-13-40", "(1888-13-40)"), ("29.02.1900", "29 FEB 1900"), ("", None)])
def test_dates(text, date):
    assert ge.gedcom_date(text)[0] == date


def test_old_style_can_be_marked():
    assert ge.gedcom_date("1888-03-14", julian=True) == ("@#DJULIAN@ 14 MAR 1888", True)
    assert ge.gedcom_date("1918-02-14", julian=True) == ("14 FEB 1918", False)
    assert ge.gedcom_date("1888", julian=True) == ("1888", False)


@pytest.mark.parametrize("name,parts", [
    ("Степан Гнатович Вербовий", ("Степан Гнатович", "Вербовий")),
    ("Вербовий Степан Гнатович", ("Степан Гнатович", "Вербовий")),
    ("Мотря Вербова", ("Мотря", "Вербова")), ("Яків", ("Яків", ""))])
def test_name_parts(name, parts):
    assert ge.split_name(name) == parts


def test_long_text_is_cut_without_loss():
    g = ge.Gedcom.__new__(ge.Gedcom)
    g.lines = []
    text = "слово @ та ще " * 60 + "край\nдругий рядок"
    g.put(3, "NOTE", text)
    assert all(len(x) <= ge.MAX_LINE for x in g.lines)
    back = re.sub(r"^3 NOTE ", "", "\n".join(g.lines))
    back = back.replace("\n4 CONC ", "").replace("\n4 CONT ", "\n").replace("@@", "@")
    assert back == text


def test_check_finds_a_broken_file(case, tmp_path):
    _, text = build(case, tmp_path)
    assert ge.problems(text) == []
    assert ge.problems(text.replace("1 CHIL @I1@\n", "", 1))
    assert ge.problems(text.replace("0 @S1@ SOUR", "0 @S99@ SOUR"))
    assert ge.problems(text.replace("0 TRLR", ""))
    bad = tmp_path / "bad.ged"
    bad.write_text(text.replace("1 CHIL @I1@\n", "", 1), encoding="utf-8")
    p = run("gedcom_export.py", "check", bad)
    assert p.returncode == 1 and "зворотного" in p.out


def test_a_workbook_with_mistakes_is_refused(tmp_path):
    book = tmp_path / "звіт.xlsx"
    run("family_report.py", "init", book)
    p = run("gedcom_export.py", "build", book, "--out", tmp_path / "x.ged")
    assert p.returncode == 2 and not (tmp_path / "x.ged").exists()


# ---------------------------------------------------------------- the living and their parents (0.11.0)
def chain(tmp_path, known):
    """Five generations; the two nearest links are known to the family or have no ledger row."""
    def js(rows):
        return json.dumps(rows, ensure_ascii=False)
    led, rep = tmp_path / "докази.xlsx", tmp_path / "рід-звіт.xlsx"
    names = ["Остап", "Іван", "Семен", "Андрій", "Данило"]
    rows = [{"person": f"{a} Гайовий", "claim": f"син: батько {b} Гайовий", "source": "зі слів Остапа",
             "reasoning": "жили в одному дворі", "origin": "знає родина", "level": "confirmed"}
            for a, b in (names[:2], names[1:3])] if known else []
    rows += [{"person": f"{a} Гайовий", "claim": f"син: батько {b} Гайовий", "source": "спогади, с. 1",
              "origin": "спогад: бачив сам", "level": "probable"} for a, b in (names[2:4], names[3:5])]
    assert run("ledger.py", "add", led, "--json", js(rows)).returncode == 0
    assert run("family_report.py", "init", rep, "--ledger", led, "--title", "Рід").returncode == 0
    people = [{"id": f"P{i}", "name": f"{n} Гайовий", "sex": "ч", "living": "так" if i < 3 else "ні"}
              for i, n in enumerate(names, 1)]
    links = [{"person": f"P{i}", "relation": "батько", "relative": f"P{i + 1}"} for i in range(1, 5)]
    for link, row in zip(reversed(links), range(len(rows), 0, -1)):
        link["evidence"] = f"E{row:03d}"
    for sheet, data in (("people", people), ("links", links),
                        ("settings", [{"field": "Початкова особа", "value": "P1"}])):
        p = run("family_report.py", "add", rep, "--sheet", sheet, "--json", js(data))
        assert p.returncode == 0, p.err
    return rep, names


def test_family_knowledge_keeps_the_tree_whole(tmp_path):
    rep, names = chain(tmp_path, known=True)
    p, text = build(rep, tmp_path)
    assert all(f"1 NAME {n}" in text for n in names) and "обривається" not in p.out


def test_a_cut_tree_says_what_to_ask(tmp_path):
    rep, names = chain(tmp_path, known=False)
    p, text = build(rep, tmp_path)
    assert "Дерево обривається тут" in p.out and "знає родина" in p.out
    assert f"1 NAME {names[4]}" not in text
