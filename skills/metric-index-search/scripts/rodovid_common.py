"""Shared helpers for metric-book index scripts (rodovid-agent).

Index workbooks follow one schema: one workbook per year, sheets
«Рождения», «Браки», «Смерти» (see scan-transcribe/references/schema.md).
Older or third-party workbooks may differ slightly; headers are matched
by name, not by column position.
"""
from __future__ import annotations

import difflib
import glob
import itertools
import json
import os
import re
import signal
import sys
from dataclasses import dataclass, field
from typing import NamedTuple


def setup_console():
    """UTF-8 output on any console (Windows cp1252/cp866 included) and quiet
    exit on a closed pipe where the platform has SIGPIPE (not on Windows)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)


setup_console()


def fail(message: str, code: int = 2):
    """A user error: one line in Ukrainian, no traceback, exit code 2."""
    print(" ".join(str(message).split()), file=sys.stderr)
    raise SystemExit(code)


try:
    import openpyxl
    from openpyxl.utils.exceptions import InvalidFileException
except ImportError:
    fail("Потрібен пакет openpyxl: встановіть його командою «pip install openpyxl» "
         "(або «python3 -m pip install openpyxl») і запустіть скрипт ще раз.")

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- normalising
_TRANS = str.maketrans({
    "ё": "е", "є": "е", "э": "е", "ѣ": "е",
    "і": "и", "ї": "и", "ы": "и", "ѵ": "и",
    "ґ": "г", "ѳ": "ф", "ѡ": "о",
    "ъ": "", "ь": "", "'": "", "’": "", "ʼ": "", "`": "",
})

# Latin letters that look like Cyrillic ones and slip into transcriptions
# («Семeн» with a Latin «e»); folded only inside words that also contain
# Cyrillic letters, so Latin words (file names, links) are left alone
_LATIN_UPPER = str.maketrans("ABCEHKMOPTXYI", "АВСЕНКМОРТХУІ")
_LATIN_LOWER = str.maketrans("aceopxyik", "асеорхуік")
_CYR_RE = re.compile(r"[А-Яа-яЁёІіЇїЄєҐґѢѣѲѳѴѵ]")
_WORD_RE = re.compile(r"[^\W\d_]+(?:['’ʼ-][^\W\d_]+)*")


def _fold_latin(match):
    w = match.group(0)
    if _CYR_RE.search(w) and re.search(r"[A-Za-z]", w):
        return w.translate(_LATIN_UPPER).translate(_LATIN_LOWER)
    return w


def norm(text: str) -> str:
    """Lower-case, fold Ukrainian/Russian/pre-reform letters and Latin
    look-alikes, drop signs."""
    text = str(text)
    if re.search(r"[A-Za-z]", text):
        text = _WORD_RE.sub(_fold_latin, text)
    return text.lower().translate(_TRANS)

TOKEN_RE = re.compile(r"[A-Za-zА-Яа-яЁёІіЇїЄєҐґѢѣѲѳѴѵ'’ʼ-]+")

def tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(str(text))

# ---------------------------------------------------------------- surnames
# Surnames in the books appear in every case and as wives' and widows' forms:
# Шульга / Шульги / Шульге, Саенко / Саенка / Саенку, Бугай / Бугая / Бугаю,
# Третьяк / Третьякова / Третьячиха, Мисюра / Мисюрина, Лысый / Лысая.
# Instead of cutting one ending, every word gets the set of nominative forms
# it can be a case form of (by declension type); two words are the same
# surname when these sets meet. Derivational suffixes (-енко, -ин, -ов added
# to another surname) are never undone here, so Малый ≠ Малина and
# Дубина ≠ Дубов in exact mode; prefix and fuzzy modes find those as leads.

# consonant alternations before -иха and in Ukrainian dative/locative:
# Третьячиха ← Третьяк, Шульжиха ← Шульга, Шульзі ← Шульга
_ALT_BACK = {"ч": "к", "ж": "г", "ш": "х", "з": "г", "ц": "к", "с": "х"}

# (ending of the word, endings of the nominative forms it may come from,
#  apply alternation); "" = the bare stem (consonant type)
_SURNAME_RULES = [
    # noun type -а/-я: Шульга, Мисюра
    ("и", ("а", "я"), True), ("е", ("а", "я", "", "о"), False), ("у", ("а", "", "о"), False),
    ("ю", ("я", "", "й"), False), ("ой", ("а", "я"), False), ("ою", ("а", "я"), False),
    ("ей", ("я", "а"), False), ("ею", ("я", "а"), False),
    # consonant, -й, -ь and -о types: Третьяк, Бугай, Коваль, Саенко
    ("а", ("", "о", "ий"), False), ("я", ("", "й"), False), ("ом", ("", "о"), False),
    ("ем", ("", "й"), False), ("ови", ("", "о"), False), ("еви", ("", "й"), False),
    # wives / genitive of -ов, -ев, -ин: Третьякова, Ковалева, Мисюрина, Малина
    ("ова", ("", "ов", "о"), False), ("ева", ("", "й", "ев"), False),
    ("овой", ("", "ов", "о"), False), ("овою", ("", "ов"), False), ("ову", ("ов", ""), False),
    ("овим", ("ов",), False), ("евой", ("", "й", "ев"), False), ("еву", ("ев", "й"), False),
    ("евим", ("ев",), False),
    ("ина", ("ин", "а", "я"), False), ("иной", ("ин", "а", "я"), False),
    ("иною", ("ин", "а"), False), ("ину", ("ин", "а"), False), ("иним", ("ин",), False),
    # widows: Морозиха, Бугаиха, Шульжиха, Третьячиха
    ("иха", ("", "й", "а", "о"), True), ("ихи", ("", "й", "а", "о"), True),
    ("ихе", ("", "й", "а", "о"), True), ("иху", ("", "й", "а", "о"), True),
    ("ихой", ("", "й", "а", "о"), True),
    # unmarried daughters: Ковалівна, Бугаївна, Шульжівна, Саєнківна
    ("ивна", ("", "й", "а", "о"), True), ("ивни", ("", "й", "а", "о"), True),
    ("ивну", ("", "й", "а", "о"), True), ("ивною", ("", "й", "а", "о"), True),
    # adjective type: Лысый / Лысой / Лысая / Лысого / Лысому
    ("ий", ("ий", "ой"), False), ("ой", ("ий", "ой"), False), ("ая", ("ий", "ой"), False),
    ("яя", ("ий",), False), ("ого", ("ий", "ой"), False), ("его", ("ий",), False),
    ("ому", ("ий", "ой"), False), ("ему", ("ий",), False), ("им", ("ий", "ой"), False),
    ("ую", ("ий", "ой"), False),
]


def surname_lemmas(word: str) -> set:
    """All nominative forms (normalised) that `word` can be a case form of,
    including the word itself: 'Шульги' -> {'шулги', 'шулга', 'шулгя'}."""
    w = norm(word).strip("-")
    out = {w}
    for ending, bases, alt in _SURNAME_RULES:
        if not w.endswith(ending) or len(w) - len(ending) < 2:
            continue
        stem = w[: len(w) - len(ending)]
        stems = [stem]
        if alt and stem[-1] in _ALT_BACK:
            stems.append(stem[:-1] + _ALT_BACK[stem[-1]])
        for st in stems:
            for b in bases:
                out.add(st + b)
    return out


def same_surname(a: str, b: str) -> bool:
    """True when two written forms can be the same surname (exact mode)."""
    if not a or not b:
        return False
    return bool(surname_lemmas(a) & surname_lemmas(b))


def surname_key(tok: str) -> str:
    """Grouping key for a surname written in the nominative (father's cell)."""
    return norm(tok).strip("-")


def surname_core(tok: str) -> str:
    """Stem used by prefix mode: the nominative without its final vowel or -й
    ('Бугай' -> 'буга', 'Шульга' -> 'шулг', 'Третьяк' -> 'третяк')."""
    t = norm(tok).strip("-")
    for end in ("ий", "ой", "а", "я", "о", "й"):
        if t.endswith(end) and len(t) - len(end) >= 3:
            return t[: -len(end)]
    return t


# ---------------------------------------------------------------- months
_MONTH_FORMS = [
    # Russian nominative and genitive (pre-reform letters are folded by norm),
    # Ukrainian nominative and genitive, old «генварь»
    ("январь", "января", "генварь", "генваря", "січень", "січня"),
    ("февраль", "февраля", "лютий", "лютого"),
    ("март", "марта", "березень", "березня"),
    ("апрель", "апреля", "квітень", "квітня"),
    ("май", "мая", "майя", "травень", "травня"),
    ("июнь", "июня", "червень", "червня"),
    ("июль", "июля", "липень", "липня"),
    ("август", "августа", "серпень", "серпня"),
    ("сентябрь", "сентября", "вересень", "вересня"),
    ("октябрь", "октября", "жовтень", "жовтня"),
    ("ноябрь", "ноября", "листопад", "листопада"),
    ("декабрь", "декабря", "грудень", "грудня"),
]
_MONTH_ABBR = [("янв", "генв", "січ"), ("фев", "лют"), ("мар", "бер"), ("апр", "квіт"),
               ("мая", "трав"), ("июн", "черв"), ("июл", "лип"), ("авг", "серп"),
               ("сен", "сент", "вер"), ("окт", "жовт"), ("ноя", "нояб", "лис", "листоп"),
               ("дек", "груд")]


_MONTH_LOOKUP = {}
_MONTH_ABBR_LOOKUP = {}


def _build_month_lookup():
    for i, forms in enumerate(_MONTH_FORMS, start=1):
        for f in forms:
            _MONTH_LOOKUP[norm(f)] = i
    for i, forms in enumerate(_MONTH_ABBR, start=1):
        for f in forms:
            _MONTH_ABBR_LOOKUP[norm(f)] = i


_build_month_lookup()


def month_number(value):
    """Month as 1–12 from a month cell: «Январь», «января», «Генварь»,
    «січень», «січня», «Мартъ», «янв.», 3 or "3". None if not a month."""
    if value is None or value == "":
        return None
    if isinstance(value, int) and not isinstance(value, bool):
        return value if 1 <= value <= 12 else None
    text = str(value).strip()
    if re.fullmatch(r"\d{1,2}(\.0)?", text):
        n = int(float(text))
        return n if 1 <= n <= 12 else None
    n = norm(text).strip(" .,")
    if n in _MONTH_LOOKUP:
        return _MONTH_LOOKUP[n]
    if str(value).strip().endswith(".") or len(n) <= 4:
        return _MONTH_ABBR_LOOKUP.get(n)
    return None


# ---------------------------------------------------------------- given names
def _load_name_groups() -> dict[str, str]:
    path = os.path.join(HERE, "given_names.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        groups = json.load(fh)
    canon = {}
    for group in groups:
        key = norm(group[0])
        for variant in group:
            canon[norm(variant)] = key
    return canon

NAME_CANON = _load_name_groups()
KNOWN_GIVEN = set(NAME_CANON.values())

def canon_given(name: str) -> str:
    n = norm(name)
    return NAME_CANON.get(n, n)

def _known(cands):
    for c in cands:
        if norm(c) in NAME_CANON:
            return NAME_CANON[norm(c)]
    return None

def _patronymic_endings():
    """(ending, kind), longest first; kind "a" = from a name in -а/-я
    (Ильич, Кузьминична, Никитин ← Илья, Кузьма, Никита). After norm(), so
    -івна and -ївна are «ивна», -ыч is «ич»."""
    fem = ("а", "и", "е", "у", "ою", "ой", "ию")
    masc = ("", "а", "у", "ем", "еви", "е", "и")
    out = [(f"{x}вн{c}", "") for x in "оеиу" for c in fem]               # Ивановна, Іванівна, Іванувна
    out += [(f"{x}{c}", "a") for x in ("иничн", "инишн", "ичн", "ишн") for c in fem]   # Ильинична, Никитишна
    out += [(f"{x}вич{c}", "") for x in "ое" for c in masc]
    out += [(f"ич{c}", "a") for c in masc]                              # Ильич, Лукич, Иваныч
    out += [(f"{x}в{c}", "") for x in "ое" for c in ("", "а", "у", "ой", "ою", "ои", "им")] + [("ив", "")]
    out += [(f"ин{c}", "a") for c in ("", "а", "у", "ой", "ою", "ои", "им")]
    out += [("ого", ""), ("ому", "")]
    out += [(f"вн{c}", "") for c in fem]                                # Николавна
    return sorted(out, key=lambda x: -len(x[0]))


_PATR_ENDINGS = _patronymic_endings()
_SHORT_PATR = {"палич": "Павел", "пална": "Павел"}
_VOWELS = "аеиоуюяй"


def canon_patronymic(patr: str) -> str:
    """'Феодорова' / 'Федоров' / 'Федорович' / 'Федорівна' -> canonical
    father's name 'феодор'. Handles the inserted «л» after a labial (Яковлев,
    Иевлев), a fleeting vowel (Павлов, Львов), the short forms -ич / -инична /
    -ин (Ильич, Кузьминична, Никитин), spoken forms (Николавна, Никитишна,
    Степанна, Иваныч) and the father's name itself («дочь Ивана»)."""
    n = norm(patr)
    if n in _SHORT_PATR:
        return canon_given(_SHORT_PATR[n])
    if re.search(r"[^аеиоуюя]на$", n) and n[:-2] in NAME_CANON:          # Степанна, Михална
        return NAME_CANON[n[:-2]]
    root, kind = n, ""
    for ending, k in _PATR_ENDINGS:
        if n.endswith(ending) and len(n) - len(ending) >= 2:
            root, kind = n[: len(n) - len(ending)], k
            break
    roots = [root]
    epenthetic = len(root) >= 3 and root[-1] == "л" and root[-2] in "вбпмф"
    if epenthetic:
        roots.insert(0, root[:-1])
    fleeting = None
    if len(root) >= 2 and root[-1] in "лрвн" and root[-2] not in _VOWELS:
        fleeting = root[:-1] + "е" + root[-1]
        roots.append(fleeting)
    cands = []
    for r in roots:
        if kind == "a":
            cands += [r + "а", r + "я", r + "ия"]
        cands += [r, r + "ий", r + "ей", r + "ай", r + "й", r + "а", r + "о", r + "ия", r + "я"]
    cands += [root + "ов", root + "ив"]                                 # Якович, Яківна
    found = _known(cands) or given_form(n)
    if found:
        return found
    # not in given_names.json: best guess at the nominative
    if kind == "a":
        return root + "а"
    if epenthetic:
        return root[:-1]
    if root[-1:] in "аеиоуюя":
        return root + "й"
    if fleeting and not any(c in _VOWELS for c in root):
        return fleeting
    return root


# case endings of given names -> endings of the nominative they may come from
_GIVEN_CASES = [
    ("ови", ("",)), ("еви", ("й",)), ("ом", ("",)), ("ем", ("й", "")), ("ою", ("а",)),
    ("ой", ("а",)), ("ею", ("я",)), ("ей", ("я",)),
    ("а", ("", "й")), ("я", ("й", "")), ("у", ("",)), ("ю", ("й", "я", "")),
    ("и", ("а", "я")), ("е", ("а", "я", "")),
]


def given_form(word: str):
    """Canonical given name if `word` is a known given name in any case
    (Якова, Николаю, Ильи, Павла, Іванові), else None. Patronymics and
    surnames (Петров, Иванова, Третьяка) are not taken for names."""
    n = norm(word).strip("-")
    if not n:
        return None
    if n in NAME_CANON:
        return NAME_CANON[n]
    for ending, bases in _GIVEN_CASES:
        if not n.endswith(ending) or len(n) - len(ending) < 2:
            continue
        stem = n[: len(n) - len(ending)]
        stems = [stem]
        # fleeting vowel: Павла -> Павел, Льва -> Лев
        if len(stem) >= 3 and stem[-1] in "лрвн" and stem[-2] not in "аеиоуюя":
            stems.append(stem[:-1] + "е" + stem[-1])
        for st in stems:
            for b in bases:
                if st + b in NAME_CANON:
                    return NAME_CANON[st + b]
    return None


_MALE_IN_A = {"илия", "никита", "савва", "косма", "фома", "лука", "сила", "захария"}
# women's names that look like the genitive of a man's name
_WOMAN_OR_GENITIVE = {norm(w) for w in ("Александра", "Олександра", "Феодора", "Федора", "Хведора", "Валентина",
                                        "Евгения", "Євгенія", "Зиновия", "Зіновія", "Устина", "Юстина", "Иустина",
                                        "Марина", "Кирила")}


def _gender(word: str) -> str:
    """'m', 'f' or '' (not a known given name, or it can be both)."""
    canon = given_form(word)
    if not canon or norm(word) in _WOMAN_OR_GENITIVE:
        return ""
    return "f" if (canon[-1] in "ая" and canon not in _MALE_IN_A) or canon == "любов" else "m"


def _is_nominative(word: str) -> bool:
    return norm(word) in NAME_CANON


def nominative_given(word: str) -> str:
    """Genitive/dative of a given name back to its canonical form: Михаила, Якову -> михаил, иаков."""
    return given_form(word) or norm(word)


def patronymic_prefix(father_name: str) -> str:
    """'Николай' -> 'никола', 'Тихон' -> 'тихон', 'Яков' -> 'яков'."""
    n = norm(father_name)
    n = re.sub(r"(ий|ей|ай|й|я|а|о)$", "", n)
    return n[: max(3, len(n))]

def patronymic_variants(father_name: str) -> set[str]:
    out = set()
    for variant, key in NAME_CANON.items():
        if key == canon_given(father_name):
            out.add(patronymic_prefix(variant))
    out.add(patronymic_prefix(father_name))
    return {p for p in out if len(p) >= 3}

# ---------------------------------------------------------------- matching
@dataclass
class Match:
    token: str
    score: float
    how: str

def match_surname(cell: str, query: str, mode: str = "fuzzy",
                  threshold: float = 0.82, same_start: bool = True) -> Match | None:
    """Best surname match of `query` among tokens of `cell`.

    exact  – the same surname in any case or as a wife's/widow's form
             (Шульга = Шульги = Шульжиха, Третьяк = Третяка = Третьякова);
             a different surname that only shares a stem is never exact
             (Малый ≠ Малина, Дубина ≠ Дубов)
    prefix – exact, or the word starts with the query stem (Бугай -> Бугаенко)
    fuzzy  – exact, prefix, or difflib ratio >= threshold (Грушак ~ Грушач);
             by default the first letter must agree (Грушак !~ Ушакова)
    Only exact matches get score 1.0.
    """
    qlemmas = surname_lemmas(query)
    qbase = norm(query).strip("-")
    qcore = surname_core(query)
    best = None
    for tok in tokens(cell):
        if len(tok) < 3:
            continue
        tlemmas = surname_lemmas(tok)
        if qlemmas & tlemmas:
            return Match(tok, 1.0, "exact")
        cand = None
        if mode in ("prefix", "fuzzy") and len(qcore) >= 4 and any(
                t.startswith(qcore) for t in tlemmas):
            cand = Match(tok, 0.95, "prefix")
        elif mode == "fuzzy":
            ratio = 0.0
            for t in tlemmas:
                if same_start and t[:1] != qbase[:1]:
                    continue
                ratio = max(ratio, difflib.SequenceMatcher(None, t, qbase).ratio())
            if ratio >= threshold:
                cand = Match(tok, min(round(ratio, 2), 0.99), "fuzzy")
        if cand and (best is None or cand.score > best.score):
            best = cand
    return best


def has_given(cell: str, given: str) -> bool:
    key = canon_given(given)
    return any(canon_given(t) == key for t in tokens(cell))

def has_patronymic(cell: str, father_name: str) -> bool:
    prefixes = patronymic_variants(father_name)
    for tok in tokens(cell):
        n = norm(tok)
        if any(n.startswith(p) and len(n) > len(p) for p in prefixes):
            return True
    return False

# ---------------------------------------------------------------- persons
PLACE_RE = re.compile(r"(?<!\w)(г\.|гор\.|города|села|с\.|деревни|хутора|из|уезда|губернии)\s+\S+", re.I)
UNCERTAIN_RE = re.compile(r"\(\?\)|\[[^\]]*\]")

# Estates and ranks (scan-transcribe/references/reading-guide.md, «Estates and
# ranks»), in every case and gender, as normalised word beginnings. They are
# dropped before the given name whatever the letter case: «Козак Яков Третьяк»
# is Яков. After the given name the same word is a surname («Иван Петров Козак»).
_ESTATE_STARTS = (
    "козак", "козач", "казак", "казач", "малоросс", "мещан", "мищан", "купец", "купц",
    "купч", "крестьян", "селян", "собственн", "казенн", "помещич", "государствен",
    "солдат", "рядов", "запасн", "отставн", "билетн", "бессрочн", "унтер", "офицер",
    "фелдфебел", "ефрейтор", "дворян", "почетн", "граждан", "корнетск", "внук",
    "однодвор", "вдов", "девиц", "дивиц", "девк", "дивк", "жена", "законн",
)
# «Козаченко», «Вдовиченко», «Солдатов» are surnames, not estates
_SURNAME_NOT_ESTATE = re.compile(r"(енк[оауи]|енком|ч?ук|ч?ука|ск[ио]й|ов|ев|ович|евич)$")
_FEM = "(а|и|е|у|ою|ой|ию)"                                                  # endings of -овна, -івна
_PATRONYMIC_END = re.compile(rf"([оеиу]вн{_FEM}|и[чш]н{_FEM}|[ое]вич(а|у|ем|еви)?|ич|[ое]в[ау]?|ив|ин[ау]?)$")
# after a given name these are patronymics; -ов, -ин and the like may be a surname as well
_PATRONYMIC_ONLY = re.compile(rf"([оеиу]вн{_FEM}|[ое]вич(а|у|ем|еви)?)$")
_PATRONYMIC_SHORT = re.compile(rf"(и[чш]н{_FEM}|ич|[^аеиоуюя]на)$")           # Ильич, Лукична, Степанна
# words of a marriage entry that are not names: «понял себе девицу …»
_FORMULA = {norm(w) for w in ("понял", "поял", "поняв", "взял", "взяв", "себе", "его", "ея", "сей", "оный", "венчан",
                              "повенчан", "женился", "первым", "вторым", "третьим", "браком", "первый", "второй")}


def is_estate_word(word: str) -> bool:
    n = norm(word).strip("-")
    if _SURNAME_NOT_ESTATE.search(n):
        return False
    return any(n.startswith(e) for e in _ESTATE_STARTS) or any(
        part and any(part.startswith(e) for e in _ESTATE_STARTS) for part in n.split("-")[:1])


def looks_like_patronymic(word: str) -> bool:
    return _surely_patronymic(word) or bool(_PATRONYMIC_END.search(norm(word)) and _known_father(word))


def _surely_patronymic(word: str) -> bool:
    """-ович, -овна, -івна; -ич, -ична only after a known name (Пшенична is a surname)."""
    n = norm(word)
    return bool(_PATRONYMIC_ONLY.search(n) or (_PATRONYMIC_SHORT.search(n) and _known_father(word)))


def _known_father(word: str) -> bool:
    return canon_patronymic(word) in KNOWN_GIVEN


# who the person is to the one named next to them; norm() of every written form
_RELATION_WORDS = {norm(w): rel for rel, words in {
    "сын": "сын сн син сына сина сыну синові сыном сином",
    "дочь": "дочь дочерь дочери дочерью дочка дочки дочку дочкою доч дч дщерь дщери дщи донька доньки донку доньку",
    "дитя": "дитя дитина дитини младенец младенца ребенок ребенка немовля",
    "жена": "жена жены жену женою жінка жінки жінку жона дружина дружини дружину",
    "вдова": "вдова вдва вдовы вдову вдови удова удовы вдовица",
}.items() for w in words.split()}
_CHILD_WORDS = {"сын", "дочь", "дитя"}
_TITLO = re.compile("[\u0483-\u0487]")                                      # сн҃ъ, дщ҃и


def _names(text, relations=False) -> list:
    """Capitalised words of one person's text, without places and formulas."""
    text = UNCERTAIN_RE.sub("", PLACE_RE.sub("", str(text or "")))
    words = [t.strip("-") for t in tokens(text)]
    return [w for w in words if len(w) > 1 and w[:1].isupper() and norm(w) not in _FORMULA
            and (relations or norm(w) not in _RELATION_WORDS)]


class Person(NamedTuple):
    given: str
    patronymic: str
    surname: str
    unsure: bool = False         # the order of the words allows another reading


def _parts(text) -> Person:
    """One person's text without a relation word -> given, patronymic, surname."""
    words = _names(text)
    first = next((i for i, w in enumerate(words) if given_form(w)), None)
    if first is None:
        # no known given name: the capitalised words, minus estates
        caps = list(words)
        while len(caps) > 1 and is_estate_word(caps[0]):
            caps = caps[1:]
        if len(caps) >= 3:
            if looks_like_patronymic(caps[-1]) and not looks_like_patronymic(caps[-2]):
                return Person(caps[-2], caps[-1], caps[-3], not _surely_patronymic(caps[-1]))
            return Person(caps[-3], caps[-2], caps[-1])
        if len(caps) == 2:
            if looks_like_patronymic(caps[1]):
                return Person(caps[0], caps[1], "")
            return Person(caps[0], "", caps[1])
        return Person(caps[0] if caps else "", "", "")
    unsure = False
    after = words[first + 1:]
    if after and _is_nominative(words[first]) and _is_nominative(after[0]) and not is_estate_word(after[0]):
        # two given names in a row, one of them is a surname: «Гнат Степан Петрович»
        unsure = True
        if len(after) > 1 and _surely_patronymic(after[1]):
            first += 1
            unsure = False
    given, lead, rest = words[first], words[:first], words[first + 1:]
    before = [w for w in lead if not is_estate_word(w)]
    patr, surname = "", ""
    if len(rest) > 1 and _surely_patronymic(rest[-1]) and _known_father(rest[-1]) and not _surely_patronymic(rest[0]):
        patr, rest, unsure = rest[-1], rest[:-1], True                   # «Петро Шевченко Іванович»
    elif rest and ((len(rest) > 1 and _PATRONYMIC_END.search(norm(rest[0]))) or looks_like_patronymic(rest[0])):
        patr, rest = rest[0], rest[1:]
        # «Шевченко Петро Іванович» is plain, «Третьяк Яков Антониев» may also be a man called Антониев
        unsure = unsure or bool(before and not rest and not _surely_patronymic(patr))
    if patr and not rest and not before and re.search(r"[ое]вич$", norm(patr)) and not _known_father(patr):
        patr, rest = "", [patr]                                          # «Петро Попович»
        unsure = True
    if rest:
        surname = rest[-1]
    elif before:
        surname = before[-1]
    elif lead and patr and _surely_patronymic(patr) and norm(lead[-1]) in ("козак", "казак"):
        surname, unsure = lead[-1], True                                 # «Козак Петро Іванович»: estate or surname
    elif patr and not _known_father(patr):
        unsure = True                                                    # «Марія Ковалівна»: daughter of Коваль?
    return Person(given, patr, surname, unsure)


def person_checked(cell: str) -> Person:
    """(given, patronymic, surname, unsure) as written, from one person's text:
    'козак города Борзны Яков Антониев Третьяк', 'Козак Яков Третьяк',
    'Третьяк Яков Антонович', 'Якова Третьяка сн Антон', 'Мария дочь Якова'.
    Estate and rank words before the given name are dropped whatever their
    case. With a father in the text and no patronymic of their own, a child
    gets the father's name as written («Якова»); a wife gets the husband's
    surname. `unsure`: the order of the words allows another reading."""
    rows = split_relation(cell)
    if not rows:
        return Person("", "", "")
    text = next((t for t, head, _ in reversed(rows) if head), rows[-1][0])
    given, patr, surname, unsure = _parts(text)
    for t, head, rel in rows:
        if t != text or not head:
            continue
        h = _parts(head)
        unsure = unsure or h.unsure
        if rel in _CHILD_WORDS and _gender(h.given) != "f":
            patr = patr or h.given
        surname = surname or h.surname
    return Person(given, patr, surname, unsure)


def person_parts(cell: str):
    """(given, patronymic, surname) of person_checked()."""
    return tuple(person_checked(cell)[:3])


_PERSON_SPLIT = re.compile(r";|,|\s+и\s+|\s+і\s+|\s+та\s+")


def _second_given(text):
    """Where the father's or husband's name begins in «Мария Якова Третьяка
    [дочь]», or None: «Мария Яковлева [дочь]»."""
    found = [m for m in TOKEN_RE.finditer(text) if m.group()[:1].isupper() and given_form(m.group())]
    if len(found) < 2:
        return None
    a, b = found[0].group(), found[1].group()
    if _is_nominative(b) and not (_gender(a) == "f" and _gender(b) == "m"):
        return None
    return found[1].start()


def _dependant_first(before, after, rel) -> str:
    """How two texts around a relation word are connected: 'head' («Якова
    Третьяка сын Антон»), 'dependant' («Антон сын Якова Третьяка») or 'same'
    («Антон Яковлев сын Третьяк», one person)."""
    left, right = _names(before), _names(after)
    a = next((w for w in left if given_form(w)), "")
    b = next((w for w in right if given_form(w)), "")
    ga, gb = _gender(a) if a else "", _gender(b) if b else ""
    woman = rel in ("дочь", "жена", "вдова")
    if not b:
        if not a or not (_is_nominative(a) or (woman and ga == "f")):
            return "head"
        if _PATRONYMIC_END.search(norm(left[-1] if len(left) > 1 else right[0])):
            return "same"
        return "dependant" if len(left) == 1 or (woman and ga == "f") else "head"
    if woman and "m" in (ga, gb):
        return "dependant" if gb == "m" and ga != "m" else "head"
    if rel == "сын" and "f" in (ga, gb):
        return "head" if ga == "f" else "dependant"
    return "dependant" if (not a or _is_nominative(a)) and not _is_nominative(b) else "head"


def split_relation(cell: str) -> list:
    """[(text, head, relation)] of a text about one family, in any order:
    «Козака Петра Бугая жена Анна», «Анна дочь Петра Бугая», «Анна Петра Бугая
    дочь» -> ('Анна', 'Козака Петра Бугая', 'жена' / 'дочь'), with the head as a
    person of its own; «Иван Петров сын Бугай» is one person."""
    cell = _TITLO.sub("", str(cell or ""))
    clean = lambda t: " ".join(t.split()).strip(" .:—–-")                                    # noqa: E731
    pieces, relations, end = [], [], 0
    for m in TOKEN_RE.finditer(cell):
        rel = _RELATION_WORDS.get(norm(m.group()))
        if rel:
            pieces.append(clean(cell[end:m.start()]))
            relations.append(rel)
            end = m.end()
    pieces.append(clean(cell[end:]))
    if not relations:
        return [(pieces[0], None, "")] if pieces[0] else []
    out = []
    cur, head, rel_to_head, written = pieces[0], None, "", False
    for rel, nxt in zip(relations, pieces[1:]):
        if not _names(cur):                                    # «вдова Мария …», «понял себе дочь …»
            cur, head, rel_to_head, written = nxt if _names(nxt) else f"{cur} {nxt}".strip(), None, "", False
            continue
        if not _names(nxt):                                    # the relation word stands last
            cut = _second_given(cur)
            if cut is not None:
                cur, father = clean(cur[:cut]), clean(cur[cut:])
                if head and not written:
                    out.append((cur, head, rel_to_head))
                out += [(father, None, ""), (cur, father, rel)]
                written = True
            continue
        how = _dependant_first(cur, nxt, rel)
        if how == "same":
            cur = f"{cur} {nxt}"
            continue
        if how == "dependant":
            if head and not written:
                out.append((cur, head, rel_to_head))
            out += [(nxt, None, ""), (cur, nxt, rel)]
            written = True
            continue
        if not written:
            out.append((cur, head, rel_to_head))
        base = cur
        if head and rel in _CHILD_WORDS and (rel_to_head not in _CHILD_WORDS or _is_nominative(_parts(cur).given)):
            base = head                                        # another child, or a child named after the mother
        elif head and rel_to_head in _CHILD_WORDS and not _parts(cur).surname:
            base = f"{cur} {_parts(head).surname}".strip()
        cur, head, rel_to_head, written = nxt, base, rel, False
    if not written and cur:
        out.append((cur, head, rel_to_head))
    return out


def split_persons(cell: str):
    """Split a cell into persons: «Иван Петров Бугай и девица Мария Иванова
    Шульга» -> two persons, each as split_relation() gives it."""
    return [row for part in _PERSON_SPLIT.split(str(cell or "")) for row in split_relation(part)]


def person_matches(text, head, relation, surnames, mode="exact", threshold=0.82,
                   same_start=True, given=None, patronymic=None):
    """Best surname Match if one person satisfies every condition, else None.
    The surname may stand on the person or on their head (a child or wife
    named after the father/husband); a child's patronymic is the head's
    given name."""
    best = None
    for q in surnames:
        for where in (text, head):
            if not where:
                continue
            m = match_surname(where, q, mode, threshold, same_start)
            if m and (best is None or m.score > best.score):
                best = m
    if not best:
        return None
    g, p, _ = person_parts(text)
    if _is_person(g, p, head, relation, given, patronymic):
        return best
    # the same words in another order: a lead to look at, not a match
    if _reordered(text, surnames, mode, threshold, same_start, given, patronymic):
        return Match(best.token, min(best.score, 0.9), "reordered")
    return None


def _is_person(g, p, head, relation, given, patronymic) -> bool:
    if given and (not g or nominative_given(g) != canon_given(given)):
        return False
    if not patronymic:
        return True
    have = canon_patronymic(p) if p else ""
    if not have and head and relation in _CHILD_WORDS:
        hg = person_parts(head)[0]
        have = nominative_given(hg) if hg else ""
    return have == _father_name(patronymic)


def _father_name(patronymic) -> str:
    return canon_patronymic(patronymic) if looks_like_patronymic(patronymic) else canon_given(patronymic)


def _reordered(text, surnames, mode, threshold, same_start, given, patronymic) -> bool:
    """Do different words of one person's text fit the surname, the given name
    and the patronymic, whatever their order? «Гнат Степан» is Степан Гнат."""
    words = [w for w in _names(text)]
    tests = [lambda w: any(match_surname(w, q, mode, threshold, same_start) for q in surnames)]
    if given:
        tests.append(lambda w: given_form(w) == canon_given(given))
    if patronymic:
        tests.append(lambda w: bool(_PATRONYMIC_END.search(norm(w)) and canon_patronymic(w) == _father_name(patronymic)))
    if len(words) > 6:
        return False
    return any(all(t(w) for t, w in zip(tests, order)) for order in itertools.permutations(words, len(tests)))


# ---------------------------------------------------------------- workbooks
SHEET_KIND = {"рождения": "birth", "браки": "marriage", "смерти": "death",
              "народження": "birth", "шлюби": "marriage", "смерть": "death",
              "смерті": "death", "двори": "household"}

# header -> role label (Ukrainian, for reports)
ROLE_COLUMNS = {
    "birth": {"Имя": "дитина", "Отец": "батько", "Мать": "мати",
              "Восприемники": "хрещені", "Примечания": "примітка"},
    "marriage": {"Жених": "наречений", "Невеста": "наречена",
                 "Поручители по женихе": "поручителі нареченого",
                 "Поручители по невесте": "поручителі нареченої",
                 "Примечания": "примітка"},
    "death": {"Умерший": "померлий", "Примечания": "примітка"},
    "household": {"Особа": "у дворі", "Примітка": "примітка"},
}

@dataclass
class Record:
    file: str
    year: str
    sheet: str
    kind: str
    row: int
    data: dict = field(default_factory=dict)
    file_year: str = "?"

    def get(self, *names, default=""):
        for n in names:
            v = self.data.get(n)
            if v not in (None, ""):
                return v
        return default

    @property
    def place(self) -> str:
        return str(self.get("Город/Село", "Место", "Місце")).strip()

    @property
    def household(self) -> str:
        return str(self.get("№ двору")).strip()

    @property
    def church_name(self) -> str:
        return str(self.get("Церковь", "Церква")).strip()

    @property
    def church_key(self) -> tuple:
        """Grouping key: churches of the same name in different places are
        different books (Троицкая in Борзна ≠ Троицкая in Оленовка)."""
        return (norm(self.place), norm(self.church_name))

    @property
    def church(self) -> str:
        """«place — church» for reports; one of them alone when the other is empty."""
        place, church = self.place, self.church_name
        if place and church:
            return f"{place} — {church}"
        return place or church

    @property
    def date(self):
        d = self.get("Дата рождения", "Дата", "Дата смерти")
        if d:
            return str(d)[:10]
        m, dd = self.get("Месяц"), self.get("День рожд.", "День", "День смерти")
        return f"{dd} {m}".strip()

    @property
    def number(self):
        parts = []
        for col, lab in (("№ (м)", "м"), ("№ (ж)", "ж"), ("№", "")):
            v = self.data.get(col)
            if v not in (None, ""):
                parts.append(f"{lab}{v}" if lab else str(v))
        return "/".join(parts)

    @property
    def image(self):
        return str(self.get("Файл"))

    @property
    def index_only(self) -> bool:
        """True when only an online index entry was seen, not the scan.
        Convention: «Файл» = "індекс: <link>" or a FamilySearch 1:1: link."""
        img = self.image.lower()
        return img.startswith(("індекс", "index")) or "/1:1:" in img

    @property
    def image_label(self) -> str:
        return f"{self.image} (лише індекс)" if self.index_only and not self.image.lower().startswith("індекс") else self.image

    def summary(self) -> str:
        d = self.data
        if self.kind == "birth":
            return (f"{d.get('Имя') or '?'} ({d.get('Пол') or '?'}); батько: "
                    f"{d.get('Звание отца') or ''} {d.get('Отец') or '—'}; мати: "
                    f"{d.get('Мать') or '—'}; хрещені: {d.get('Восприемники') or '—'}")
        if self.kind == "marriage":
            return (f"{d.get('Звание жениха') or ''} {d.get('Жених') or '?'} "
                    f"({d.get('Возраст жениха') or '?'}, {d.get('Браком (жених)') or '?'}) × "
                    f"{d.get('Звание невесты') or ''} {d.get('Невеста') or '?'} "
                    f"({d.get('Возраст невесты') or '?'}); поручителі: "
                    f"{d.get('Поручители по женихе') or '—'} | {d.get('Поручители по невесте') or '—'}")
        if self.kind == "death":
            return (f"{d.get('Умерший') or '?'}, {d.get('Возраст') or '?'} р., "
                    f"{d.get('Причина смерти') or ''}")
        if self.kind == "household":
            return (f"{d.get('Джерело') or '?'}, двір {d.get('№ двору') or '?'}: {d.get('Особа') or '?'} "
                    f"({d.get('Роль у дворі') or '?'}), {d.get('Вік') or '?'} р., {d.get('Стан') or ''}").strip(", ")
        return "; ".join(f"{k}: {v}" for k, v in d.items() if v)

YEAR_RE = re.compile(r"(1[6-9]\d\d)")

def year_of(path: str) -> str:
    m = YEAR_RE.findall(os.path.basename(path))
    return m[-1] if m else "?"

# book kinds as the person may write them (English, Russian, Ukrainian)
KIND_NAMES = {
    "birth": "birth", "births": "birth", "рождения": "birth", "рождение": "birth",
    "крещение": "birth", "народження": "birth", "хрещення": "birth",
    "marriage": "marriage", "marriages": "marriage", "браки": "marriage", "брак": "marriage",
    "бракосочетания": "marriage", "шлюби": "marriage", "шлюб": "marriage", "вінчання": "marriage",
    "death": "death", "deaths": "death", "смерти": "death", "смерть": "death", "смерті": "death",
    "умершие": "death", "погребение": "death", "поховання": "death",
    "household": "household", "двори": "household", "двір": "household", "дворы": "household",
}


def parse_kinds(values):
    """--kind values -> {'birth', 'marriage', 'death'}; None for all kinds."""
    if not values:
        return None
    out = set()
    for v in values:
        for part in str(v).split(","):
            key = part.strip().lower()
            if not key:
                continue
            if key not in KIND_NAMES:
                fail(f"Невідомий тип книги «{part.strip()}». Можна: народження / шлюби / смерті / двори "
                     "(або рождения / браки / смерти, birth / marriage / death / household).")
            out.add(KIND_NAMES[key])
    return out or None


def expand_paths(paths: list[str], require=True) -> list[str]:
    """Workbooks named by the arguments: files, globs or folders (searched
    recursively for .xlsx/.xlsm). A missing path, an old .xls file or a
    folder without workbooks is a user error."""
    out = []
    for p in paths:
        if os.path.isdir(p):
            found = sorted(glob.glob(os.path.join(p, "**", "*.xls*"), recursive=True))
            for f in found:
                if f.lower().endswith(".xls"):
                    print(f"Пропущено {f}: формат .xls (старий Excel) не читається — "
                          "збережіть файл як .xlsx.", file=sys.stderr)
            out += [f for f in found if f.lower().endswith((".xlsx", ".xlsm"))]
            continue
        matched = sorted(glob.glob(p)) if any(ch in p for ch in "*?[") else ([p] if os.path.exists(p) else [])
        if not matched:
            fail(f"Не знайдено: {p} — перевірте шлях до файлу або теки.")
        for f in matched:
            if f.lower().endswith(".xls"):
                fail(f"{f}: формат .xls (старий Excel) не читається — відкрийте файл в Excel "
                     "чи LibreOffice і збережіть як .xlsx.")
            if os.path.isdir(f):
                out += expand_paths([f], require=False)
            else:
                out.append(f)
    out = [p for p in out if not os.path.basename(p).startswith("~$")]
    if require and not out:
        fail(f"У {', '.join(paths)} немає жодного файлу .xlsx — нема в чому шукати.")
    return out


def open_workbook(path):
    try:
        return openpyxl.load_workbook(path, read_only=True, data_only=True)
    except (InvalidFileException, OSError, KeyError, ValueError) as e:
        fail(f"Не вдалося відкрити {path} як книгу Excel (.xlsx): {type(e).__name__}. "
             "Перевірте, що це справжній .xlsx, а не перейменований інший файл.")
    except Exception as e:  # zipfile.BadZipFile and the like
        fail(f"Не вдалося відкрити {path} як книгу Excel (.xlsx): {type(e).__name__}.")


def iter_records(paths: list[str], kinds: set[str] | None = None):
    for path in expand_paths(paths):
        wb = open_workbook(path)
        for ws in wb.worksheets:
            kind = SHEET_KIND.get(ws.title.strip().lower(), "other")
            if kinds and kind not in kinds:
                continue
            header = None
            for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
                if header is None:
                    if row and any(row):
                        header = [str(c).strip() if c is not None else f"col{j}"
                                  for j, c in enumerate(row)]
                    continue
                if not row or not any(c not in (None, "") for c in row):
                    continue
                data = {h: v for h, v in zip(header, row)}
                fy = year_of(path)
                # multi-year workbooks (e.g. imported online index) take the year
                # from the record's own date
                d = str(data.get("Дата рождения") or data.get("Дата") or data.get("Дата смерти")
                        or data.get("Рік") or "")
                year = d[:4] if YEAR_RE.fullmatch(d[:4] or "x") else fy
                yield Record(os.path.basename(path), year, ws.title,
                             kind, i, data, file_year=fy)
        wb.close()


def role_cells(rec: Record):
    cols = ROLE_COLUMNS.get(rec.kind)
    if not cols:
        for k, v in rec.data.items():
            if v:
                yield k, k, str(v)
        return
    for col, role in cols.items():
        v = rec.data.get(col)
        if v:
            yield col, role, str(v)
