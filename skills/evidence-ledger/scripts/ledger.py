#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.0"]
# ///
"""Evidence ledger: one row per claim, colour-coded by confidence.

  ledger.py init    ledger.xlsx
  ledger.py add     ledger.xlsx --from claims.json      # list of claim objects
  ledger.py add     ledger.xlsx --json '{"person": "...", "claim": "...", ...}'
  ledger.py set     ledger.xlsx --id E012 --level confirmed --checked-by "evidence-verifier" \
                    --compare-file звірка-E012.json [--read-model <model>] [--checked-model <model>]
  ledger.py update  ledger.xlsx --id E012 --tree "так, LXXX-123" [--link …] [--any-field …]
  ledger.py update  ledger.xlsx --id E012 --claim "…" --reason "чому змінено"   # a correction
  ledger.py affected ledger.xlsx [--id E012]              # conclusions to review after corrections
  ledger.py review  ledger.xlsx --id E020 --reason "що переглянуто і чому лишилося"
  ledger.py summary ledger.xlsx
  ledger.py export-md ledger.xlsx > table.md              # for the case note
  ledger.py repaint ledger.xlsx                           # level colours and legend of 0.7.0
  ledger.py check   ledger.xlsx                           # gate over every row (after Excel edits)
  ledger.py done    ledger.xlsx                           # Definition of done: what is open

Claim keys (Ukrainian or English accepted):
  person / особа, claim / твердження, event / подія, date / дата, place / місце,
  source / джерело (archive, fond-opys-sprava, book), image / зображення,
  link / посилання, transcript / транскрипція (verbatim, original spelling),
  level / рівень, reasoning / обґрунтування,
  read_by / прочитав (who read the scan), read_model / модель читання (the
  model of that reader, as passed when starting it), checked_by / перевірив
  (independent second reader: evidence-verifier agent, the person, or a
  printed edition), checked_model / модель перевірки, checked_kind / вид
  перевірки (агент / людина / друковане видання), tree / дерево,
  reading / прочитання, identity / тотожність, kinship / спорідненість (three
  separate ratings: підтверджено / ймовірно / гіпотеза / не стосується),
  candidates / інші кандидати (who else it could be and why not),
  origin / походження (оригінал / копія / витяг: official certificate of a
  ЗАГС or an archive / індекс / знає родина: the teller knew both people /
  спогад: бачив сам / спогад: переповідає / спогад: невідомо / слова у справі:
  what a person said in a questionnaire, protocol or autobiography of a file /
  чуже дерево /
  звіт / висновок: drawn by us from other rows, named in based_on),
  act / акт (one label for every copy, index row and extract of one act),
  based_on / спирається на (IDs of the rows a conclusion is drawn from)

Short FamilySearch links (1:1:XXXX-XXX, 3:1:XXXX-…, as agent files write
them) are stored in full. Unknown keys are rejected (a typo such as "imgae" would otherwise drop the
image silently); a claim with the same person + claim + link as an existing
row is refused unless --allow-duplicates (change the row with `update`).
IDs continue from the largest existing one. The check date is written only
together with checked_by.

Only four levels exist: confirmed, probable, hypothesis, not_found
(підтверджено, ймовірно, гіпотеза, не знайдено). "доведено" is accepted as
an alias of confirmed and goes through the same gate.

Gate for `confirmed`:
  * a scan image or a scan link (an index-only FamilySearch link ark:/61903/1:1:
    is not a scan: with it, «image» must be a real image number such as
    "зн. 293", not "індекс");
  * read_by is filled in;
  * checked_by is filled in and differs from read_by — the person who read the
    scan cannot be the one who confirms it;
  * a check by an agent needs read_model and checked_model, and they must be
    different models: a second reading by the same model is not independent
    (the model may also be given in brackets: "scan-reader (<model>)");
  * a check by an agent also needs compare_file: the comparison of the two
    readings written by scan-transcribe/scripts/compare_readings.py --out,
    without disagreements, uncertain or missing decisive fields, and with the
    same models as read_model / checked_model (taken from it when empty);
  * a check by the person or a printed edition needs no model; a check by
    the person needs `fragment` (the saved crop the person compared the
    transcription with) or --no-fragment "<reason>", which is kept in the row.
If the gate fails, the claim is refused with the reason; record it as
`probable` and run the verifier.

Three ratings (since 0.9.0). A well-read record may be about a namesake, and a
record about the right person may not say who the father is. So:
  * the level is never higher than the weakest of reading / identity / kinship
    that is filled in;
  * a kinship claim (син, дочка, батько, дружина, … in the text, or `kinship`
    filled in) becomes `confirmed` only with identity and kinship rated
    «підтверджено», the other candidates named, the reasoning written and the
    origin given. When a word only looks like kinship («син козака»), write
    kinship = «не стосується»;
  * the origin sets a ceiling: індекс, спогад and звіт — «ймовірно», чуже
    дерево — «гіпотеза». An official certificate (витяг) has none.

Two kinds of rows are confirmed without a scan of their own (since 0.11.0):
  * знає родина: a family link between people the teller knew personally
    («мій батько Семен»), with who says it in `source` and how they know it in
    `reasoning`; one row — one link, without a date. Dates and places from
    the same person stay «ймовірно»;
  * висновок: when at least two rows named in `based_on` are «підтверджено»
    themselves; identity, kinship and candidates are rated as usual.

«не знайдено» asks for the same as the search log: `reasoning` names the
control («контроль: …», «суцільне читання: …», «coverage: …») or the row of
the log («журнал № 3»). A search without a control is «не бачили» in the log.

Corrections. Changing the person, claim, event, date, place or transcript of
a row needs --reason; the old and new values go to the sheet «Виправлення»,
«підтверджено» is taken off, and ratings or checks made for the old text are
cleared. --wording-only keeps the level when only the spelling of our own text
changed. Rows that rest on the changed one (`based_on`) wait in `affected`
until they are changed or closed with `review`; `done` stays open meanwhile.

Colours: confirmed E2EFDA, probable DDEBF7, hypothesis FFF2CC, not_found F4CCCC.
A ledger made by an older version is repainted (rows by their level text,
and the «Легенда» sheet) on its first write, or with `repaint`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import signal
import sys
from collections import Counter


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
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
except ImportError:
    fail("Потрібен пакет openpyxl: встановіть його командою «pip install openpyxl» "
         "(або «python3 -m pip install openpyxl») і запустіть скрипт ще раз.")


def read_json_arg(text=None, path=None):
    """JSON from --json text, a --from file or stdin, with a clear error."""
    try:
        if path:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        if text is not None:
            return json.loads(text)
        return json.load(sys.stdin)
    except FileNotFoundError:
        fail(f"Не знайдено файл {path}.")
    except json.JSONDecodeError as e:
        fail(f"Не вдалося прочитати JSON ({'файл ' + path if path else 'текст'}): {e.msg}, "
             f"рядок {e.lineno}, позиція {e.colno}.")
    except OSError as e:
        fail(f"Не вдалося прочитати {path}: {e.strerror}.")


def require_file(path):
    if not os.path.exists(path):
        fail(f"Не знайдено: {path} — перевірте шлях до файлу.")
    if os.path.isdir(path):
        fail(f"{path} — це тека, а потрібен файл .xlsx.")
    if str(path).lower().endswith(".xls"):
        fail(f"{path}: формат .xls (старий Excel) не читається — збережіть файл як .xlsx.")


COLUMNS = [
    ("id", "ID", 7), ("person", "Особа", 26), ("claim", "Твердження", 44),
    ("event", "Подія", 12), ("date", "Дата події", 12), ("place", "Місце / парафія", 20),
    ("source", "Джерело (архів, ф.-оп.-спр., книга)", 30), ("image", "Зображення / арк.", 14),
    ("link", "Посилання на скан", 30), ("transcript", "Транскрипція (дослівно)", 48),
    ("level", "Рівень", 14), ("reasoning", "Обґрунтування", 44),
    ("reading", "Прочитання", 14), ("identity", "Тотожність", 14),
    ("kinship", "Спорідненість", 14), ("candidates", "Інші кандидати", 36),
    ("origin", "Походження відомостей", 18), ("act", "Акт", 22),
    ("based_on", "Спирається на", 16),
    ("read_by", "Прочитав", 16), ("read_model", "Модель читання", 14),
    ("checked_by", "Перевірив (незалежно)", 18), ("checked_model", "Модель перевірки", 14),
    ("checked_kind", "Вид перевірки", 14), ("compare_file", "Файл звірки", 24),
    ("fragment", "Фрагмент", 24),
    ("checked_on", "Дата перевірки", 12), ("tree", "У дереві", 14),
]
KEYS = [c[0] for c in COLUMNS]
TITLE = {k: t for k, t, _ in COLUMNS}
WIDTH = {k: w for k, _, w in COLUMNS}
# header text -> key; files from 0.6.0 have two columns titled «Дата»:
# the first is the event date, the second the date of the check
TITLE_TO_KEY = {t: k for k, t, _ in COLUMNS}
UA_KEYS = {"особа": "person", "твердження": "claim", "подія": "event", "дата": "date",
           "місце": "place", "джерело": "source", "зображення": "image", "посилання": "link",
           "транскрипція": "transcript", "рівень": "level", "обґрунтування": "reasoning",
           "прочитав": "read_by", "перевірив": "checked_by", "дерево": "tree",
           "модель читання": "read_model", "модель перевірки": "checked_model",
           "вид перевірки": "checked_kind", "файл звірки": "compare_file", "фрагмент": "fragment", "дата події": "date",
           "дата перевірки": "checked_on", "прочитання": "reading", "тотожність": "identity",
           "спорідненість": "kinship", "інші кандидати": "candidates", "походження": "origin",
           "походження відомостей": "origin", "акт": "act", "спирається на": "based_on"}
ALLOWED_KEYS = set(KEYS) | set(UA_KEYS) | {"no_fragment", "без фрагмента"}
NO_FRAGMENT = "без фрагмента: "
CHECK_KINDS = {"агент": "агент", "agent": "агент", "людина": "людина", "person": "людина",
               "human": "людина", "друковане видання": "друковане видання",
               "видання": "друковане видання", "edition": "друковане видання",
               "printed edition": "друковане видання"}
# probable blue, hypothesis yellow (since 0.7.0; 0.6.0 had probable yellow and
# hypothesis orange — old files are repainted on the first write)
LEVELS = {"confirmed": ("підтверджено", "E2EFDA"), "probable": ("ймовірно", "DDEBF7"),
          "hypothesis": ("гіпотеза", "FFF2CC"), "not_found": ("не знайдено", "F4CCCC")}
LEGEND = [
    ("підтверджено", "Прочитано на скані першоджерела; вирішальні слова наосліп перечитала інша "
                     "модель (evidence-verifier, звірка без розбіжностей) або людина звірила "
                     "транскрипцію з фрагментом скана. Без скана — лише зв'язок людей, яких оповідач знав "
                     "особисто, і висновок з рядків, що самі підтверджені."),
    ("ймовірно", "Скан прочитав один читач або двічі та сама модель, або є невпевнене слово (?), "
                 "або тотожність особи спирається на кілька незалежних непрямих збігів. Лише "
                 "індекс — максимум «ймовірно»."),
    ("гіпотеза", "Висновок методом виключення, за одним збігом або коли два записи не можуть бути "
                 "правдиві разом (різні батьки, дві дати смерті). У дерево — лише з позначкою «гіпотеза»."),
    ("не знайдено", "Шукали — не знайшли. Записати, де саме, чи джерело повне і який був контрольний пошук."),
]
# explained under the four levels in the sheet «Легенда»
RATINGS_LEGEND = [
    ("Прочитання", "Чи правильно прочитано слова. «Підтверджено» — лише після другого сліпого читання "
                   "або звірки людиною з фрагментом."),
    ("Тотожність", "Чи цей запис саме про цю людину, а не про тезку."),
    ("Спорідненість", "Чи запис справді доводить цей родинний зв'язок. «Не стосується» — твердження "
                      "не про спорідненість."),
    ("Інші кандидати", "Хто ще міг би бути цією людиною і чому це не він; якщо інших немає — де їх шукали."),
    ("Походження відомостей", "Оригінал, копія, витяг (офіційна довідка ЗАГСу чи архіву), індекс, знає родина "
                              "(оповідач особисто знав обох людей), спогад (бачив сам / переповідає / невідомо), "
                              "слова у справі (що людина сама сказала в анкеті, протоколі чи автобіографії: хто, коли, в якій "
                              "ролі), чуже дерево, звіт, висновок з інших рядків."),
    ("Акт", "Однакова позначка для всіх копій і витягів одного акта: разом вони — один доказ."),
    ("Спирається на", "ID рядків, з яких зроблено висновок. Коли їх виправляють, висновок треба переглянути."),
]
ALIASES = {"підтверджено": "confirmed", "доведено": "confirmed", "proven": "confirmed",
           "ймовірно": "probable", "likely": "probable",
           "гіпотеза": "hypothesis", "не знайдено": "not_found", "not found": "not_found"}
LABEL_TO_LEVEL = {v[0]: k for k, v in LEVELS.items()}
SHEET = "Докази"
LEGEND_SHEET = "Легенда"
JOURNAL = "Виправлення"
JOURNAL_COLUMNS = [("Дата", 12), ("ID", 8), ("Вид", 14), ("Поле", 20), ("Було", 44), ("Стало", 44),
                   ("Причина", 40), ("Переглянути", 20)]
CORRECTION, CHANGE, REVIEWED = "виправлення", "зміна", "переглянуто"

# the three ratings use the names of the levels, plus «не стосується»
RATINGS = {"reading": "Прочитання", "identity": "Тотожність", "kinship": "Спорідненість"}
NOT_APPLICABLE = "не стосується"
RANK = {"hypothesis": 1, "probable": 2, "confirmed": 3}
ORIGINS = {"оригінал": "оригінал", "original": "оригінал", "копія": "копія", "copy": "копія",
           "індекс": "індекс", "index": "індекс",
           "спогад": "спогад: невідомо", "memoir": "спогад: невідомо", "спогад: невідомо": "спогад: невідомо",
           "спогад: бачив сам": "спогад: бачив сам", "спогад: бачила сама": "спогад: бачив сам",
           "memoir: eyewitness": "спогад: бачив сам",
           "спогад: переповідає": "спогад: переповідає", "memoir: retold": "спогад: переповідає",
           "чуже дерево": "чуже дерево", "дерево": "чуже дерево", "tree": "чуже дерево",
           "звіт": "звіт", "довідка": "звіт", "report": "звіт",
           "слова у справі": "слова у справі", "свідчення": "слова у справі", "допит": "слова у справі",
           "анкета": "слова у справі", "автобіографія": "слова у справі", "statement": "слова у справі",
           "витяг": "витяг", "витяг загс": "витяг", "витяг архіву": "витяг", "свідоцтво": "витяг",
           "свідоцтво загс": "витяг", "довідка загс": "витяг", "довідка архіву": "витяг",
           "архівна довідка": "витяг", "certificate": "витяг", "extract": "витяг",
           "знає родина": "знає родина", "зі слів родини": "знає родина", "family knowledge": "знає родина",
           "висновок": "висновок", "conclusion": "висновок"}
# the highest level a claim may have when it rests only on this kind of information
ORIGIN_CEILING = {"індекс": "probable", "спогад: бачив сам": "probable", "спогад: переповідає": "probable",
                  "спогад: невідомо": "probable", "звіт": "probable", "чуже дерево": "hypothesis"}
FAMILY, CONCLUSION = "знає родина", "висновок"
# how a row says that a search would have shown the record, had it been there
_CONTROL = re.compile(r"контрол\w*[ \t]*[:—-][ \t]*\w|суцільн\w*\s+читан\w*[ \t]*[:—-][ \t]*\w|coverage|покритт\w*|"
                      r"журнал\w*(\s+пошук\w*)?\W{0,4}№\s*\d", re.I)
# a claim about kinship, by its words; godparents are not relatives
_KINSHIP = re.compile(
    r"\b(син(а|у|ом|и|ів|ові)?|сын(а|у|ом|ья)?|доч(ка|ки|ку|кою|ок|ці|ь|ері|ери|ір)|дон(ька|ьки|ьку|ькою|ьок|ьці)|"
    r"батьк(о|а|у|ом|и|ів|ові)|от(ец|ца|цом|цу)|мат(и|ір|ері|ір'ю|ь|ери|ерью)|"
    r"бра(т|та|ту|том|ти|тів|тья|тові)|сест(ра|ри|ру|рою|рі|ер|ры)|дружин(а|и|у|ою|і)|жон(а|и|у|ою)|жен(а|ы|у|ой)|"
    r"чоловік(а|ом|у|ові)?|муж(а|ем)?|вд(ова|ови|ову|овою|ові|івець|івця)|подружжя|одружен(ий|а|і)|"
    r"(пра)*(о|в)нук(а|у|ом|и|ів)?|(пра)*(о|в)нучк(а|и|у|ою)|(пра)*дід(а|у|ом|и)?|(пра)*баб(а|и|у|уся|усі|ця)|"
    r"дядьк(о|а|у|ом)|дяд(я|і)|тітк(а|и|у|ою)|племінни(к|ка|ця|ці)|небож(а|і)?|небіж|небог(а|и)|"
    r"зят(ь|я|ем)|невістк(а|и|у)|тест(ь|я)|тещ(а|і)|свек(ор|ра|руха|рухи)|швагр(о|а)|"
    r"діт(и|ей|ям|ьми)|дитин(а|и|у)|рід(ний|на|ні)\s+(брат|сестр)\w*|"
    r"son|daughter|father|mother|brother|sister|wife|husband|spouse|parents?|child(ren)?\s+of|"
    r"uncle|aunt|nephew|niece|grand(son|daughter|father|mother))\b", re.I)
_GODPARENT = re.compile(r"\b(хрещен\w*|хресн\w*|крестн\w*)\s+(батьк\w*|мат\w*|от\w*)|\bgod(father|mother)\b", re.I)
_BARE_NO = re.compile(r"^\s*(немає|нема|ні|no|none|нет|[-–—.]*)\s*[.!]?\s*$", re.I)
_ROW_ID = re.compile(r"\bE\d+\b")
# what a row says: changing it is a correction, not a completion
CONTENT_FIELDS = ("person", "claim", "event", "date", "place", "transcript")
# judgements made for the old text; they do not carry over to the new one
STALE_FOR_CLAIM = ("identity", "kinship", "candidates")
STALE_FOR_TRANSCRIPT = ("reading", "checked_by", "checked_model", "checked_kind", "compare_file", "checked_on")
# a check that saw the index or the earlier reading cannot confirm
NOT_BLIND = re.compile(
    r"не\s*сліп|не\s*слеп|not\s*blind|бачив\s*індекс|бачила\s*індекс|saw\s*the\s*index|"
    r"знав\s*попереднє|знала\s*попереднє|не\s*незалежн|not\s*independent", re.I)


# agent files write FamilySearch links short (1:1:XXXX-XXX, 3:1:XXXX-…); the
# scripts recognise a scan or an index by "/3:1:" and "/1:1:", so links are
# stored in full
FS_ARK = "https://www.familysearch.org/ark:/61903/"
_SHORT_LINK = re.compile(r"(?<![\w/:])(?=[13]:1:\w)")


def full_links(text):
    if text is None or not isinstance(text, str):
        return text
    return _SHORT_LINK.sub(FS_ARK, text)


class GateError(SystemExit):
    pass


class RatingError(GateError):
    """The reading is in order; identity, kinship or origin does not allow the level."""


def canon_level(raw) -> str:
    lvl = str(raw or "").strip().lower()
    lvl = ALIASES.get(lvl, lvl)
    if lvl not in LEVELS:
        raise GateError(
            f"Рівень «{raw}» не існує. Дозволено лише: підтверджено / ймовірно / гіпотеза / "
            "не знайдено (confirmed / probable / hypothesis / not_found). "
            "Для суперечливих записів — «гіпотеза» з поясненням у обґрунтуванні.")
    return lvl


_INDEX_IMAGE = re.compile(r"індекс|index|1:1:", re.I)
_AGENT_WORDS = re.compile(r"verifier|верифік|агент|agent|reader|читач|scan-|evidence-|claude", re.I)
_PERSON_WORDS = re.compile(r"людин|person|human|користувач|власни|сам[аи]?\b", re.I)
_EDITION_WORDS = re.compile(r"видан|edition|друк|print", re.I)


def model_family(text) -> str:
    """'claude-xyz-5-2' / 'Xyz 5.2' / 'xyz' -> 'xyz': the model's name without
    vendor prefix and version, for comparing two readers."""
    t = str(text or "").lower()
    t = re.sub(r"claude", " ", t)
    words = re.findall(r"[a-zа-яіїєґ]+", t)
    return words[0] if words else ""


def _model_in_brackets(who) -> str:
    m = re.search(r"\(([^)]*)\)", str(who or ""))
    return m.group(1).strip() if m else ""


def check_kind(c: dict) -> str:
    raw = str(c.get("checked_kind") or "").strip().lower()
    if raw:
        if raw not in CHECK_KINDS:
            raise GateError(f"Вид перевірки «{c.get('checked_kind')}» не існує. Дозволено: агент / "
                            f"людина / друковане видання: {c.get('claim')}")
        return CHECK_KINDS[raw]
    who = str(c.get("checked_by") or "")
    if _AGENT_WORDS.search(who):
        return "агент"
    if _EDITION_WORDS.search(who):
        return "друковане видання"
    if _PERSON_WORDS.search(who):
        return "людина"
    return ""


def is_scan_image(image) -> bool:
    img = str(image or "").strip()
    return bool(img) and not _INDEX_IMAGE.search(img)


def _load_compare(c, base_dir):
    ref = str(c.get("compare_file") or "").strip()
    if not ref:
        raise GateError(f"Перевірка агентом без файлу звірки: порівняйте два читання "
                        f"(compare_readings.py … --out <файл>.json) і вкажіть compare_file: {c.get('claim')}")
    cands = [ref] if os.path.isabs(ref) else [os.path.join(base_dir or ".", ref), ref]
    path = next((p for p in cands if os.path.exists(p)), None)
    if not path:
        raise GateError(f"Файл звірки «{ref}» не знайдено (шукали поруч із реєстром і в поточній теці): "
                        f"{c.get('claim')}")
    try:
        with open(path, encoding="utf-8") as fh:
            res = json.load(fh)
    except (OSError, ValueError) as e:
        raise GateError(f"Файл звірки «{ref}» не читається як JSON ({type(e).__name__}): {c.get('claim')}")
    if not isinstance(res, dict) or "ok" not in res or "disagreements" not in res:
        raise GateError(f"«{ref}» — не файл звірки compare_readings.py: {c.get('claim')}")
    return res


def rating(c: dict, key: str):
    """The rating in one of the three columns: a level key, NOT_APPLICABLE or
    None when it is empty."""
    raw = str(c.get(key) or "").strip().lower()
    if not raw:
        return None
    if raw in (NOT_APPLICABLE, "не застосовно", "not applicable", "n/a"):
        return NOT_APPLICABLE
    lvl = ALIASES.get(raw, raw)
    if lvl not in RANK:
        raise RatingError(f"«{RATINGS[key]}» = «{c.get(key)}»: дозволено підтверджено / ймовірно / гіпотеза / "
                          f"не стосується: {c.get('claim')}")
    return lvl


def origin_of(c: dict) -> str:
    raw = " ".join(str(c.get("origin") or "").lower().split())
    if not raw:
        return ""
    if raw not in ORIGINS:
        raise RatingError(f"Походження «{c.get('origin')}» не існує. Дозволено: "
                          f"{' / '.join(dict.fromkeys(ORIGINS.values()))}: {c.get('claim')}")
    return ORIGINS[raw]


def is_kinship(c: dict) -> bool:
    """Does the row state kinship? By the `kinship` column when it is filled
    in, otherwise by the words of the claim."""
    raw = str(c.get("kinship") or "").strip().lower()
    if raw:
        return rating(c, "kinship") != NOT_APPLICABLE
    return bool(_KINSHIP.search(_GODPARENT.sub(" ", str(c.get("claim") or ""))))


def ids_in(text) -> list:
    return list(dict.fromkeys(_ROW_ID.findall(str(text or ""))))


def gate(c: dict, base_dir=None, rows=None, _seen=()):
    """Raise if a claim may not carry its level. Fills read_model /
    checked_model / checked_kind when they can be read from the other fields
    or the comparison file, and writes the ratings in their standard words.
    `rows`: the other rows of the ledger, for a conclusion drawn from them."""
    lvl = c["level"]
    if lvl == "confirmed" and origin_of(c) == FAMILY:
        _family_gate(c)
    elif lvl == "confirmed" and origin_of(c) == CONCLUSION:
        _support_gate(c, base_dir, rows, _seen)
    elif lvl == "confirmed" or rating(c, "reading") == "confirmed":
        _reading_gate(c, base_dir)
    if lvl in ("probable", "hypothesis", "not_found") and not c.get("source"):
        raise GateError(f"Потрібне джерело (де шукали / на чому тримається): {c.get('claim')}")
    _rating_gate(c)


def _family_gate(c: dict):
    """A link between people the teller knew personally needs no scan."""
    what = c.get("claim")
    if not is_kinship(c):
        raise RatingError(f"Зі слів родини підтвердити можна лише родинний зв'язок між людьми, яких оповідач знав "
                          f"особисто; дати, місця й події — щонайбільше «ймовірно», доки немає документа: {what}")
    if str(c.get("date") or "").strip():
        raise RatingError(f"Дату зі слів родини запишіть окремим рядком («ймовірно»), а тут лишіть сам зв'язок: {what}")
    miss = [text for key, text in (("source", "хто це каже (source)"),
                                   ("reasoning", "звідки знає обох: жили разом, бачилися (reasoning)"))
            if not str(c.get(key) or "").strip()]
    if miss:
        raise RatingError(f"«{FAMILY}» потребує: {'; '.join(miss)}: {what}")
    for key in ("identity", "kinship"):
        c[key] = c.get(key) or LEVELS["confirmed"][0]


def _support_gate(c: dict, base_dir, rows, seen):
    """A conclusion is as firm as the rows it is drawn from."""
    what, ids = c.get("claim"), ids_in(c.get("based_on"))
    by_id = {str(r.get("id") or "").strip(): r for r in rows or ()}
    if len(ids) < 2:
        raise RatingError(f"Висновок «підтверджено» потребує щонайменше двох рядків у «Спирається на» (based_on): {what}")
    weak = []
    for i in ids:
        r = by_id.get(i)
        if i in seen or i == str(c.get("id") or ""):
            weak.append(f"{i} (спирається на цей самий висновок)")
        elif r is None:
            weak.append(f"{i} (немає такого рядка)")
        elif _level_or_none(r.get("level")) != "confirmed":
            weak.append(f"{i} ({r.get('level') if r.get('level') not in LEVELS else LEVELS[r['level']][0]})")
        elif _gate_problem(r, base_dir, rows, (*seen, str(c.get("id") or ""))):
            weak.append(f"{i} (не проходить перевірку реєстру)")
    if weak:
        raise RatingError(f"Висновок не певніший за рядки, на які спирається. Ще не підтверджено: {', '.join(weak)} — "
                          f"запишіть «ймовірно»: {what}")


def _search_gate(c: dict):
    """A new «не знайдено» asks for the same as in the search log. Lowering a
    stored row to it is never refused: `done` names it instead."""
    if c["level"] == "not_found" and not has_control(c):
        raise GateError(f"«не знайдено» без контролю. Допишіть в обґрунтування «контроль: …» (відомий запис, який той "
                        f"самий пошук знаходить), «суцільне читання: …», «coverage: …» або рядок журналу пошуків "
                        f"(«журнал № 3»). Якщо контролю не було, це «не бачили» в журналі пошуків, а не рядок "
                        f"реєстру: {c.get('claim')}")


def has_control(c: dict) -> bool:
    return any(_CONTROL.search(str(c.get(k) or "")) for k in ("reasoning", "source"))


def _rating_gate(c: dict):
    lvl, what = c["level"], c.get("claim")
    rated = {k: rating(c, k) for k in RATINGS}
    origin = origin_of(c)
    if lvl == "not_found":
        return
    if lvl == "confirmed" and origin in (FAMILY, CONCLUSION):
        c["reading"] = rated["reading"] = NOT_APPLICABLE   # nothing of its own was read
    elif lvl == "confirmed" and rated["reading"] is None:
        c["reading"] = rated["reading"] = "confirmed"      # the reading gate has just been passed
    for key, val in rated.items():
        if val:
            c[key] = val if val == NOT_APPLICABLE else LEVELS[val][0]
    if origin:
        c["origin"] = origin
    if origin == CONCLUSION and not ids_in(c.get("based_on")):
        raise RatingError(f"Походження «висновок» потребує «Спирається на» (based_on): з яких рядків його зроблено: {what}")
    ceiling = ORIGIN_CEILING.get(origin)
    if ceiling and RANK[lvl] > RANK[ceiling]:
        hint = " Офіційна довідка чи свідоцтво ЗАГСу або архіву — це «витяг»." if origin == "звіт" else \
            " Якщо оповідач особисто знав обох людей, це «знає родина»." if origin.startswith("спогад") else ""
        raise RatingError(f"Походження «{origin}» дає щонайбільше «{LEVELS[ceiling][0]}»: знайдіть оригінал або "
                          f"копію акта й запишіть її окремим рядком.{hint}: {what}")
    if lvl == "confirmed" and is_kinship(c) and origin != FAMILY:
        miss = []
        if not rated["identity"]:
            miss.append("тотожність (identity): чому запис саме про цю людину")
        if not rated["kinship"]:
            miss.append("спорідненість (kinship): чи запис прямо доводить зв'язок")
        if _BARE_NO.match(str(c.get("candidates") or "")):
            miss.append("інші кандидати (candidates): хто ще міг би бути і чому це не він, або де шукали інших")
        if not origin:
            miss.append("походження відомостей (origin)")
        if not str(c.get("reasoning") or "").strip():
            miss.append("обґрунтування (reasoning)")
        if miss:
            raise RatingError(f"Правильно прочитаний запис ще не доводить спорідненості. Для «підтверджено» бракує: "
                              f"{'; '.join(miss)}. Якщо твердження не про родинний зв'язок, вкажіть "
                              f"kinship = «{NOT_APPLICABLE}»: {what}")
    for key, val in rated.items():
        if val in RANK and RANK[lvl] > RANK[val]:
            raise RatingError(f"Рівень «{LEVELS[lvl][0]}» вищий за оцінку «{RATINGS[key]}» = «{LEVELS[val][0]}»: "
                              f"загальний рівень не вищий за найслабшу з трьох оцінок: {what}")


def _reading_gate(c: dict, base_dir=None):
    """Was the scan read, and independently checked?"""
    link = str(c.get("link") or "")
    image = str(c.get("image") or "")
    has_scan = "/3:1:" in link or (is_scan_image(image) and
                                   ("/1:1:" not in link or re.search(r"\d", image)))
    if not has_scan:
        if "/1:1:" in link:
            why = (" (посилання 1:1: веде на індекс, а не на скан: потрібен номер знімка "
                   "в «зображенні» або посилання 3:1:)")
        elif image and not is_scan_image(image):
            why = f" («{image}» — це індекс, а не знімок)"
        else:
            why = ""
        hint = (" Без скану підтвердити можна лише зв'язок людей, яких оповідач особисто знав (походження "
                f"«{FAMILY}»); решта — «ймовірно»") if is_kinship(c) else " Запишіть «ймовірно»"
        raise GateError(f"«підтверджено» без скану неможливе{why}: {c.get('claim')}.{hint}")
    if not c.get("read_by"):
        raise GateError(f"«підтверджено» без поля «прочитав»: {c.get('claim')}")
    if not c.get("checked_by"):
        raise GateError(f"«підтверджено» без незалежної перевірки — запишіть «ймовірно» "
                        f"і запустіть evidence-verifier: {c.get('claim')}")
    if str(c["checked_by"]).strip().lower() == str(c["read_by"]).strip().lower():
        raise GateError(f"Перевіряти має не той, хто читав ({c['read_by']}): {c.get('claim')}")
    if NOT_BLIND.search(str(c["checked_by"])):
        raise GateError(f"Перевірка не сліпа або не незалежна («{c['checked_by']}») — максимум "
                        f"«ймовірно»: {c.get('claim')}")
    kind = check_kind(c)
    if not kind:
        raise GateError(f"Не видно, хто перевіряв: вкажіть checked_kind (агент / людина / "
                        f"друковане видання): {c.get('claim')}")
    c["checked_kind"] = kind
    if kind == "людина" and not str(c.get("fragment") or "").strip():
        raise GateError(f"Звірка людиною без фрагмента: вкажіть fragment — шлях до збереженого "
                        f"кадру, з яким людина звіряла транскрипцію, — або --no-fragment "
                        f"\"<чому без нього>\": {c.get('claim')}")
    if kind == "агент":
        cmp = None
        rm = c.get("read_model") or _model_in_brackets(c.get("read_by"))
        cm = c.get("checked_model") or _model_in_brackets(c.get("checked_by"))
        if (not rm or not cm) and c.get("compare_file"):
            cmp = _load_compare(c, base_dir)
            rm, cm = rm or cmp.get("first_model"), cm or cmp.get("second_model")
        if not rm or not cm:
            miss = " і ".join(x for x, v in (("read_model", rm), ("checked_model", cm)) if not v)
            raise GateError(f"Перевірка агентом без моделі ({miss}): незалежність читань не "
                            f"видно. Вкажіть моделі, з якими запускали читачів: {c.get('claim')}")
        c["read_model"], c["checked_model"] = rm, cm
        if model_family(rm) == model_family(cm):
            raise GateError(f"Обидва читання зробила та сама модель ({rm} / {cm}) — це не "
                            f"незалежна перевірка, максимум «ймовірно». Потрібне друге читання "
                            f"іншою моделлю або людиною: {c.get('claim')}")
        cmp = cmp or _load_compare(c, base_dir)
        for mine, theirs, what in ((rm, cmp.get("first_model"), "першого"),
                                   (cm, cmp.get("second_model"), "другого")):
            if theirs and model_family(mine) != model_family(theirs):
                raise GateError(f"Модель {what} читання в реєстрі ({mine}) не та, що у файлі звірки "
                                f"({theirs}): {c.get('claim')}")
        if cmp.get("disagreements") or cmp.get("uncertain") or cmp.get("missing") or not cmp.get("ok"):
            n = len(cmp.get("disagreements") or [])
            raise GateError(f"Файл звірки «{c.get('compare_file')}» не без розбіжностей "
                            f"(розбіжностей: {n}; з «(?)»: {len(cmp.get('uncertain') or [])}; прочитано "
                            f"не обома: {len(cmp.get('missing') or [])}) — максимум «ймовірно», "
                            f"покажіть розбіжності людині: {c.get('claim')}")


def _style_header(cell, width=None):
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="44546A")
    cell.alignment = Alignment(wrap_text=True, vertical="top")
    if width:
        cell.parent.column_dimensions[cell.column_letter].width = width


def init(path):
    wb = Workbook()
    ws = wb.active
    ws.title = SHEET
    for i, (_, title, width) in enumerate(COLUMNS, start=1):
        _style_header(ws.cell(row=1, column=i, value=title), width)
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{ws.cell(row=1, column=len(COLUMNS)).column_letter}1"
    _write_legend(wb)
    wb.save(path)


def _write_legend(wb):
    if LEGEND_SHEET in wb.sheetnames:
        del wb[LEGEND_SHEET]
    legend = wb.create_sheet(LEGEND_SHEET)
    legend.append(["Рівень", "Коли ставити"])
    for name, rule in LEGEND:
        legend.append([name, rule])
        legend.cell(row=legend.max_row, column=1).fill = PatternFill(
            "solid", fgColor=LEVELS[LABEL_TO_LEVEL[name]][1])
    for name, rule in RATINGS_LEGEND:
        legend.append([name, rule])
    for row in legend.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    legend.column_dimensions["A"].width = 24
    legend.column_dimensions["B"].width = 100


def _rgb(cell) -> str:
    return str(cell.fill.fgColor.rgb or "")[-6:].upper() if cell.fill and cell.fill.fgColor else ""


def _repaint(wb, ws, cmap) -> tuple:
    """Paint every row by its level text and rewrite the legend if its colours
    are not the current ones. Returns (rows repainted, rows with an unknown level)."""
    changed, unknown = 0, []
    for row in range(2, ws.max_row + 1):
        cid = ws.cell(row=row, column=cmap["id"]).value
        if not cid:
            continue
        label = str(ws.cell(row=row, column=cmap["level"]).value or "").strip().lower()
        level = LABEL_TO_LEVEL.get(label) or ALIASES.get(label)
        if level not in LEVELS:
            unknown.append(str(cid))
            continue
        if _rgb(ws.cell(row=row, column=1)) != LEVELS[level][1]:
            _paint(ws, row, level, cmap)
            changed += 1
    rows = {str(r[0].value): (_rgb(r[0]), r[1].value) for r in wb[LEGEND_SHEET].iter_rows(min_row=2, max_col=2)} \
        if LEGEND_SHEET in wb.sheetnames else {}
    legend_ok = all(rows.get(name) == (LEVELS[LABEL_TO_LEVEL[name]][1], rule) for name, rule in LEGEND) and \
        all(rows.get(name, ("", None))[1] == rule for name, rule in RATINGS_LEGEND)
    if not legend_ok:
        _write_legend(wb)
    return changed, unknown


def repaint(path):
    wb, ws, cmap = _open(path)
    changed, unknown = _repaint(wb, ws, cmap)
    wb.save(path)
    print(f"Перефарбовано рядків: {changed}; легенда оновлена.")
    if unknown:
        print(f"⚠ Рівень не з чотирьох дозволених — рядки не пофарбовано: {', '.join(unknown)} "
              "(`ledger.py check` покаже їх).")


def _header_map(ws) -> dict:
    """key -> column number, found by header text (files of any version)."""
    cmap = {}
    for col in range(1, ws.max_column + 1):
        title = str(ws.cell(row=1, column=col).value or "").strip()
        key = TITLE_TO_KEY.get(title)
        if title == "Дата":
            key = "date" if "date" not in cmap else "checked_on"
        if key and key not in cmap:
            cmap[key] = col
    return cmap


def _ensure_columns(ws) -> dict:
    """Add the columns a file made by an older version lacks (at the end) and
    rename the two old «Дата» headers to «Дата події» / «Дата перевірки»."""
    cmap = _header_map(ws)
    for key in ("date", "checked_on"):
        if key in cmap and ws.cell(row=1, column=cmap[key]).value == "Дата":
            ws.cell(row=1, column=cmap[key], value=TITLE[key])
    for key in KEYS:
        if key not in cmap:
            col = ws.max_column + 1
            _style_header(ws.cell(row=1, column=col, value=TITLE[key]), WIDTH[key])
            cmap[key] = col
    return cmap


def _open(path):
    if not os.path.exists(path):
        init(path)
    wb = _load(path)
    if SHEET not in wb.sheetnames:
        fail(f"У файлі {path} немає аркуша «{SHEET}» — це не реєстр доказів.")
    ws = wb[SHEET]
    cmap = _ensure_columns(ws)
    _repaint(wb, ws, cmap)          # an older file never keeps the old colours
    return wb, ws, cmap


def _load(path, **kw):
    try:
        return load_workbook(path, **kw)
    except Exception as e:
        fail(f"Не вдалося відкрити {path} як книгу Excel (.xlsx): {type(e).__name__}.")


def _norm_claim(obj):
    if not isinstance(obj, dict):
        raise GateError(f"Кожне твердження — це об'єкт JSON з полями, а не {type(obj).__name__}: {obj}")
    bad = sorted(k for k in obj if str(k).strip().lower() not in ALLOWED_KEYS)
    if bad:
        raise GateError(f"Невідомі поля {bad} — нічого не додано, щоб друкарська помилка не "
                        f"загубила дані. Дозволено: {', '.join(KEYS)} (або українські назви: "
                        f"{', '.join(sorted(UA_KEYS))})")
    out = {UA_KEYS.get(str(k).strip().lower(), str(k).strip().lower()): v for k, v in obj.items()}
    if out.get("link"):
        out["link"] = full_links(out["link"])
    reason = out.pop("no_fragment", None) or out.pop("без фрагмента", None)
    if reason and not out.get("fragment"):
        out["fragment"] = NO_FRAGMENT + str(reason).strip()
    out["level"] = canon_level(out.get("level", "hypothesis"))
    if out.get("checked_by"):
        out.setdefault("checked_on", dt.date.today().isoformat())
    else:
        out.pop("checked_on", None)
    return out


def _dup_key(c) -> tuple:
    return tuple(" ".join(str(c.get(k) or "").lower().split()) for k in ("person", "claim", "link"))


def _paint(ws, row, level, cmap):
    label, colour = LEVELS[level]
    fill = PatternFill("solid", fgColor=colour)
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = fill
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.cell(row=row, column=cmap["level"], value=label)


def _row_dict(ws, row, cmap):
    return {k: ws.cell(row=row, column=c).value for k, c in cmap.items()}


def _write_row(ws, row, c, cmap):
    for key, col in cmap.items():
        if key in c:
            val = c.get(key)
            cell = ws.cell(row=row, column=col)
            cell.value = val if val != "" else None      # ws.cell(value=None) would not clear it
            if key == "link" and val:
                cell.hyperlink = str(val)


def _level_key(label) -> str:
    return LABEL_TO_LEVEL.get(str(label or "").strip().lower(), canon_level(label))


def _level_or_none(label):
    """The key of a level written as a key or as its word, None when unknown."""
    try:
        return _level_key(label)
    except GateError:
        return None


def _same(a, b) -> bool:
    return " ".join(str(a or "").split()) == " ".join(str(b or "").split())


def _check_based_on(cid, text, known):
    """Refuse `based_on` that names no row, an unknown row or the row itself."""
    if not str(text or "").strip():
        return
    ids = ids_in(text)
    if not ids:
        raise GateError(f"«Спирається на» = «{text}»: потрібні ID рядків, наприклад E003, E007.")
    if cid in ids:
        raise GateError(f"{cid} не може спиратися сам на себе.")
    missing = [i for i in ids if i not in known]
    if missing:
        raise GateError(f"«Спирається на»: немає рядків {', '.join(missing)}.")


def _dependents(rows, cid) -> list:
    """IDs of the rows that rest on `cid`, directly or through other rows."""
    out, todo = [], [cid]
    while todo:
        cur = todo.pop(0)
        for r in rows:
            rid = str(r.get("id") or "").strip()
            if rid and rid != cid and rid not in out and cur in ids_in(r.get("based_on")):
                out.append(rid)
                todo.append(rid)
    return out


def _sheet_rows(ws, cmap) -> list:
    return [r for r in (_row_dict(ws, row, cmap) for row in range(2, ws.max_row + 1)) if r.get("id")]


def _journal(wb, entries):
    """Append (id, kind, field, old, new, reason, review) to «Виправлення»."""
    if not entries:
        return
    if JOURNAL not in wb.sheetnames:
        ws = wb.create_sheet(JOURNAL)
        for i, (title, width) in enumerate(JOURNAL_COLUMNS, start=1):
            _style_header(ws.cell(row=1, column=i, value=title), width)
        ws.freeze_panes = "C2"
    ws = wb[JOURNAL]
    for cid, kind, field, old, new, reason, review in entries:
        row = ws.max_row + 1
        for col, val in enumerate((dt.date.today().isoformat(), cid, kind, field, old, new, reason, review), start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = val if val not in ("", None) else None
            cell.alignment = Alignment(wrap_text=True, vertical="top")


def _open_reviews(rows, journal) -> dict:
    """{dependent ID: [IDs corrected after its last own change or review]}.

    The journal keeps which rows rested on the corrected one at that moment. A
    row written later was drawn from the corrected value and does not wait."""
    last_own, out = {}, {}
    for n, e in enumerate(journal):
        if e["kind"] in (CORRECTION, REVIEWED):
            last_own[e["id"]] = n
    for n, e in enumerate(journal):
        if e["kind"] != CORRECTION:
            continue
        rested = ids_in(e["review"])
        for dep in _dependents(rows, e["id"]):
            if dep in rested and last_own.get(dep, -1) < n and e["id"] not in out.setdefault(dep, []):
                out[dep].append(e["id"])
    return {k: v for k, v in out.items() if v}


def _journal_rows(wb) -> list:
    if JOURNAL not in wb.sheetnames:
        return []
    out = []
    for r in wb[JOURNAL].iter_rows(min_row=2, values_only=True):
        r = tuple(r) + (None,) * (8 - len(r))
        if r[1]:
            out.append({"date": r[0], "id": str(r[1]).strip(), "kind": str(r[2] or "").strip(), "field": r[3],
                        "old": r[4], "new": r[5], "reason": r[6], "review": r[7]})
    return out


def _levels_down(old, new) -> bool:
    return RANK.get(new, 0) < RANK.get(old, 0)


def add(path, claims, allow_duplicates=False):
    claims = [_norm_claim(c) for c in claims]
    stored = _rows(path) if os.path.exists(path) else []
    own_ids = [bool(c.get("id")) for c in claims]
    next_id = max([int(m.group(1)) for r in stored
                   for m in [re.fullmatch(r"E(\d+)", str(r["id"]).strip())] if m], default=0) + 1
    for c in claims:
        if not c.get("id"):
            c["id"] = f"E{next_id:03d}"
            next_id += 1
    errors, base = [], os.path.dirname(os.path.abspath(path))
    for c in claims:
        if not c.get("claim"):
            errors.append(f"Без тексту твердження: {c}")
            continue
        try:
            gate(c, base, stored + claims)
            _search_gate(c)
        except GateError as e:
            errors.append(str(e))
    if errors:
        raise GateError("Не додано нічого. Виправте:\n- " + "\n- ".join(errors))
    existing_ids = {str(r["id"]).strip() for r in stored}
    existing = {}
    for r in stored:
        existing.setdefault(_dup_key(r), str(r["id"]))
    seen = {}
    for c, own in zip(claims, own_ids):
        k = _dup_key(c)
        if k in existing and not allow_duplicates:
            errors.append(f"Таке твердження вже є ({existing[k]}): {c.get('person')}: {c.get('claim')} — "
                          f"змініть його через `update --id {existing[k]}` або додайте --allow-duplicates")
        elif k in seen and not allow_duplicates:
            errors.append(f"Двічі в одному наборі: {c.get('person')}: {c.get('claim')}")
        seen[k] = True
        if own and str(c["id"]).strip() in existing_ids:
            errors.append(f"ID {c['id']} уже зайнятий")
    if errors:
        raise GateError("Не додано нічого. Виправте:\n- " + "\n- ".join(errors))
    wb, ws, cmap = _open(path)
    known = existing_ids | {str(c["id"]).strip() for c in claims}
    for c in claims:
        _check_based_on(c["id"], c.get("based_on"), known)
        row = ws.max_row + 1
        _write_row(ws, row, {k: c.get(k, "") for k in KEYS}, cmap)
        _paint(ws, row, c["level"], cmap)
    wb.save(path)
    print(f"Додано {len(claims)}: {', '.join(str(c['id']) for c in claims)}")


def _find_row(ws, cmap, cid):
    for row in range(2, ws.max_row + 1):
        if str(ws.cell(row=row, column=cmap["id"]).value or "").strip() == cid:
            return row
    raise GateError(f"{cid} не знайдено")


def set_level(path, cid, level, checked_by, extra=None, reason=None):
    changes = {k: v for k, v in (extra or {}).items() if v is not None}
    changes["level"] = level
    if checked_by:
        changes["checked_by"] = checked_by
    for line in _change(path, cid, changes, reason, strict=True):
        print(line)
    print(f"{cid} → {LEVELS[canon_level(level)][0]}")


# fields the gate looks at: changing one of them re-checks the row strictly
GATE_FIELDS = {"level", "image", "link", "read_by", "read_model", "checked_by", "checked_model",
               "checked_kind", "source", "compare_file", "fragment", "reading", "identity", "kinship",
               "candidates", "origin"}
# … and the ones that matter for the ratings (a row confirmed before 0.9.0 may
# still get its link or fragment corrected before it is rated)
RATING_FIELDS = {"level", "reading", "identity", "kinship", "candidates", "origin"}


def update(path, cid, changes: dict, reason=None, wording_only=False):
    """Change any fields of one row; the row must pass the gate again."""
    changes = {k: v for k, v in changes.items() if v is not None}
    if not changes:
        raise GateError("Нічого змінювати: вкажіть хоча б одне поле (--tree, --link, …)")
    for line in _change(path, cid, changes, reason, wording_only):
        print(line)
    print(f"{cid} оновлено: {', '.join(sorted(changes))}")


def _change(path, cid, changes: dict, reason=None, wording_only=False, strict=False) -> list:
    """The one way a stored row changes: takes off what the change makes
    stale, runs the gate, writes the row and the journal. Returns notes."""
    reason, notes = str(reason or "").strip(), []
    if changes.get("link"):
        changes["link"] = full_links(changes["link"])
    wb, ws, cmap = _open(path)
    row = _find_row(ws, cmap, cid)
    old = _row_dict(ws, row, cmap)
    was = _level_key(old.get("level"))
    c = dict(old)
    c["level"] = was
    for k, v in changes.items():
        c[k] = canon_level(v) if k == "level" else v

    corrected = [k for k in CONTENT_FIELDS if k in changes and str(old.get(k) or "").strip()
                 and not _same(old.get(k), changes[k])]
    if corrected and not reason:
        raise GateError(f"{cid} не змінено: це виправлення ({', '.join(TITLE[k] for k in corrected)}), тож "
                        f"потрібна причина: --reason \"<чому змінено>\". Старе й нове значення "
                        f"збережуться на аркуші «{JOURNAL}».")
    if corrected and not wording_only:
        stale = []
        if "claim" in corrected or "person" in corrected or "transcript" in corrected:
            stale += STALE_FOR_CLAIM
        if "transcript" in corrected:
            stale += STALE_FOR_TRANSCRIPT
        cleared = [k for k in stale if k not in changes and str(old.get(k) or "").strip()]
        for k in cleared:
            c[k] = None
        if was == "confirmed" and "level" not in changes:
            c["level"] = "probable"
            notes.append(f"⚠ {cid}: «підтверджено» знято, бо змінився зміст рядка. Щоб повернути рівень, "
                         f"перевірте нове твердження і вкажіть --level confirmed.")
        if cleared:
            notes.append(f"Очищено оцінки, зроблені для старого тексту: {', '.join(TITLE[k] for k in cleared)} "
                         f"(старі значення — на аркуші «{JOURNAL}»).")
    if was == "confirmed" and c["level"] != "confirmed" and not reason:
        raise GateError(f"{cid} не змінено: щоб зняти «підтверджено», вкажіть причину: --reason \"<чому>\".")

    if "checked_by" in changes and str(changes["checked_by"]) != str(old.get("checked_by") or ""):
        c["checked_on"] = dt.date.today().isoformat() if changes["checked_by"] else None
    if "based_on" in changes:
        _check_based_on(cid, changes["based_on"], {str(r["id"]).strip() for r in _sheet_rows(ws, cmap)})
    others = [r for r in _sheet_rows(ws, cmap) if str(r["id"]).strip() != cid]
    try:
        gate(c, os.path.dirname(os.path.abspath(path)), others)
    except GateError as e:
        watched = RATING_FIELDS | set(CONTENT_FIELDS) if isinstance(e, RatingError) else GATE_FIELDS
        if strict or watched & set(changes):
            raise GateError(f"{cid} не змінено: {e}")
        notes.append(f"⚠ {cid}: рядок не проходить гейт і до цієї зміни — {e}. Виправте його "
                     f"(update) або понизьте рівень; `ledger.py check` покаже всі такі рядки.")

    _write_row(ws, row, c, cmap)
    _paint(ws, row, c["level"], cmap)
    lowered = _levels_down(was, c["level"]) or any(
        _levels_down(rating(old, k), rating(c, k)) for k in RATINGS if k in changes and _valid_rating(old, k))
    matters = lowered or bool(corrected and not wording_only)
    deps = _dependents(_sheet_rows(ws, cmap), cid) if matters else []
    entries = []
    for k in KEYS:
        if k in ("id", "tree", "checked_on"):
            continue
        before = LEVELS[was][0] if k == "level" else old.get(k)
        after = LEVELS[c["level"]][0] if k == "level" else c.get(k)
        if _same(before, after) or not str(before or "").strip():
            continue                                # filling in an empty field is not a correction
        entries.append((cid, CORRECTION if matters else CHANGE, TITLE[k], before, after,
                        reason or "", ", ".join(deps)))
    _journal(wb, entries)
    wb.save(path)
    if deps:
        notes.append(f"Перегляньте висновки, що спираються на {cid}: {', '.join(deps)} "
                     f"(`ledger.py affected {os.path.basename(path)}`).")
    return notes


def _valid_rating(c, key) -> bool:
    try:
        return rating(c, key) in RANK
    except GateError:
        return False


def affected(path, cid=None) -> int:
    """Conclusions to look at again. With an ID: everything that rests on it.
    Without: only the rows whose support was corrected and which nobody has
    reviewed since; exit code 1 while there are any."""
    rows, journal = _rows_and_journal(path)
    by_id = {str(r["id"]).strip(): r for r in rows}
    waiting = _open_reviews(rows, journal)

    def line(i):
        r = by_id[i]
        why = f" — чекає перегляду після виправлення {', '.join(waiting[i])}" if i in waiting else ""
        return f"  - {i} [{r.get('level')}] {r.get('person') or ''}: {r.get('claim') or ''}{why}"

    if cid:
        if cid not in by_id:
            raise GateError(f"{cid} не знайдено")
        deps = _dependents(rows, cid)
        same_act = [i for i, r in by_id.items() if i != cid and i not in deps and _act_key(r)
                    and _act_key(r) == _act_key(by_id[cid])]
        print(f"На {cid} спираються: {len(deps)}" + (":" if deps else "."))
        for i in deps:
            print(line(i))
        if same_act:
            print("З того самого акта (якщо змінилося прочитання, перевірте і їх):")
            for i in same_act:
                print(line(i))
        return 0
    if not waiting:
        print("Немає висновків, які чекають перегляду після виправлень.")
        return 0
    print(f"Чекають перегляду після виправлень ({len(waiting)}):")
    for i in waiting:
        print(line(i))
    print("Змініть рядок (`update --id …`) або, якщо висновок тримається, закрийте: "
          "`review --id … --reason \"<що перевірено>\"`.")
    return 1


def review(path, cid, reason):
    """The conclusion was looked at after a correction and still holds."""
    if not str(reason or "").strip():
        raise GateError("Напишіть, що саме переглянуто і чому висновок тримається: --reason \"…\".")
    wb, ws, cmap = _open(path)
    _find_row(ws, cmap, cid)
    waiting = _open_reviews(_sheet_rows(ws, cmap), _journal_rows(wb)).get(cid)
    _journal(wb, [(cid, REVIEWED, "", "", "", reason, ", ".join(waiting or []))])
    wb.save(path)
    print(f"{cid} переглянуто" + (f" (після виправлення {', '.join(waiting)})" if waiting else "") + ".")


def _act_key(r) -> str:
    """Rows with the same key come from one act: by «Акт», else by the scan
    link, else by the source and the image number."""
    act = " ".join(str(r.get("act") or "").lower().split())
    if act:
        return "act:" + act
    link = str(r.get("link") or "").split("?")[0].strip()
    if "/3:1:" in link:
        return f"scan:{link}|{' '.join(str(r.get('image') or '').lower().split())}"
    src, img = (" ".join(str(r.get(k) or "").lower().split()) for k in ("source", "image"))
    return f"src:{src}|{img}" if src and img else ""


def _supports(rows) -> list:
    """[(row, supporting rows, number of separate acts)] for the conclusions
    whose supports are fewer acts than rows."""
    by_id = {str(r["id"]).strip(): r for r in rows}
    out = []
    for r in rows:
        sup = [by_id[i] for i in ids_in(r.get("based_on")) if i in by_id]
        acts = {_act_key(x) or str(x["id"]) for x in sup}
        if len(sup) > len(acts):
            out.append((r, sup, len(acts)))
    return out


def _rows(path):
    return _rows_and_journal(path)[0]


def _rows_and_journal(path):
    wb = _load(path, read_only=True)
    if SHEET not in wb.sheetnames:
        fail(f"У файлі {path} немає аркуша «{SHEET}» — це не реєстр доказів.")
    rows, journal = list(wb[SHEET].iter_rows(values_only=True)), _journal_rows(wb)
    wb.close()
    return _table(rows), journal


def _table(rows) -> list:
    if not rows:
        return []
    cmap = {}
    for i, title in enumerate(rows[0]):
        title = str(title or "").strip()
        key = TITLE_TO_KEY.get(title)
        if title == "Дата":
            key = "date" if "date" not in cmap else "checked_on"
        if key and key not in cmap:
            cmap[key] = i
    out = []
    for r in rows[1:]:
        if not r or not r[cmap.get("id", 0)]:
            continue
        out.append({k: (r[cmap[k]] if k in cmap and cmap[k] < len(r) else None) for k in KEYS})
    return out


def summary(path):
    rows, journal = _rows_and_journal(path)
    lv = Counter(r["level"] for r in rows)
    print(f"Тверджень: {len(rows)} — " + ", ".join(f"{k}: {v}" for k, v in lv.items()))
    people = Counter(r["person"] for r in rows)
    print("За особами: " + "; ".join(f"{p} ({n})" for p, n in people.most_common(15)))
    waiting = [r for r in rows if r["level"] == "ймовірно" and r.get("read_by") and not r.get("checked_by")
               and not _index_only(r) and (r.get("image") or "/3:1:" in str(r.get("link") or ""))]
    if waiting:
        print("\nЧекають верифікатора (скан прочитав один читач):")
        for r in waiting:
            print(f"  {r['id']} {r['person']}: {r['claim']}  [{r.get('image') or r.get('link')}]")
    weak = [r for r in rows if r["level"] == "гіпотеза" and str(r.get("tree") or "").lower() not in ("", "ні", "no")]
    if weak:
        print("\n⚠ Гіпотези, внесені в дерево — переконатися, що позначені як гіпотеза:")
        for r in weak:
            print(f"  {r['id']} {r['person']}: {r['claim']}")
    noimg = [r for r in rows if r["level"] == "ймовірно" and not (r.get("image") or r.get("link"))
             and str(r.get("origin") or "") not in (FAMILY, CONCLUSION)]
    if noimg:
        print("\n⚠ «ймовірно» без посилання на скан чи індекс:")
        for r in noimg:
            print(f"  {r['id']} {r['person']}: {r['claim']}")
    same = [r for r in rows if r["level"] == "ймовірно" and (
        NOT_BLIND.search(str(r.get("checked_by") or "")) and re.search(r"незалежн|independent",
                                                                       str(r.get("checked_by") or ""), re.I)
        or (r.get("read_model") and r.get("checked_model")
            and model_family(r["read_model"]) == model_family(r["checked_model"])))]
    if same:
        print("\nЧекають звірки людиною (обидва читання — тією самою моделлю; людина звіряє "
              "транскрипцію з фрагментом скана):")
        for r in same:
            print(f"  {r['id']} {r['person']}: {r['claim']}  [{r.get('image') or r.get('link')}]")
    nofrag = [r for r in rows if r["level"] == "підтверджено" and str(r.get("checked_kind") or "") == "людина"
              and not _has_fragment(r)]
    if nofrag:
        print("\nПідтверджено людиною без фрагмента (звірка не з кадром скана):")
        for r in nofrag:
            print(f"  {r['id']} {r['person']}: {r['claim']}  [{r.get('fragment') or 'фрагмента немає'}]")
    unrated = [r for r in rows if r["level"] == "ймовірно" and str(r.get("reading") or "") == "підтверджено"]
    if unrated:
        print("\nПрочитано надійно, але людина чи зв'язок ще не доведені (тотожність / спорідненість):")
        for r in unrated:
            print(f"  {r['id']} {r['person']}: {r['claim']}  [{r.get('identity') or '—'} / {r.get('kinship') or '—'}]")
    one_act = _supports(rows)
    if one_act:
        print("\n⚠ Кілька рядків з одного акта — це один доказ:")
        for r, sup, n in one_act:
            print(f"  {r['id']} {r['person']}: {r['claim']}  [рядків: {len(sup)} "
                  f"({', '.join(str(x['id']) for x in sup)}), окремих актів: {n}]")
    reviews = _open_reviews(rows, journal)
    if reviews:
        print(f"\n⚠ Чекають перегляду після виправлень: {', '.join(reviews)} — `ledger.py affected` покаже чому.")
    idx = [r for r in rows if _index_only(r)]
    if idx:
        print("\nЛише індекс — скан ще не відкривали (щонайбільше «ймовірно»; відкрийте скан і "
              "`update --link … --image …`):")
        for r in idx:
            print(f"  {r['id']} {r['person']}: {r['claim']}  [{r.get('link') or r.get('image')}]")
    bad = [(r, why) for r in rows for why in [_gate_problem(r, os.path.dirname(os.path.abspath(path)), rows)] if why]
    if bad:
        print(f"\n⚠ Не проходять гейт ({len(bad)}) — `ledger.py check` покаже причини.")


def _has_fragment(r) -> bool:
    f = str(r.get("fragment") or "").strip()
    return bool(f) and not f.startswith(NO_FRAGMENT.strip())


def _index_only(r) -> bool:
    """Seen only in an online index: a 1:1: link or «індекс» as the image,
    and no scan (3:1: link or a real image number)."""
    link, image = str(r.get("link") or ""), str(r.get("image") or "")
    if "/3:1:" in link:
        return False
    if image and is_scan_image(image) and re.search(r"\d", image):
        return False
    return "/1:1:" in link or bool(image and not is_scan_image(image))


def _duplicate_ids(rows):
    """IDs used by more than one row (a 0.6.0 ledger could get them after a
    row was deleted)."""
    seen = Counter(str(r.get("id") or "").strip() for r in rows if r.get("id"))
    return sorted(i for i, n in seen.items() if n > 1)


def check(path) -> int:
    """Run the gate over every row, e.g. after edits by hand in Excel.
    Exit code 1 if a row fails or an ID is used twice."""
    rows = _rows(path)
    base = os.path.dirname(os.path.abspath(path))
    bad = [(r, why) for r in rows for why in [_gate_problem(r, base, rows)] if why]
    dups = _duplicate_ids(rows)
    if dups:
        print(f"ID використано двічі або більше: {', '.join(dups)} — дайте одному з рядків новий ID "
              "в Excel, щоб `update --id` змінював той рядок, який треба.")
    if not bad and not dups:
        print(f"Усі {len(rows)} рядків проходять гейт.")
        return 0
    if not bad:
        return 1
    print(f"Не проходять гейт ({len(bad)} з {len(rows)}):")
    for r, why in bad:
        print(f"  - {r.get('id')} [{r.get('level')}] {why}")
    if any(isinstance(why, _RatingText) for _, why in bad):
        print("Рядки, підтверджені до версії 0.9.0, оцінено лише за прочитанням: рівень не змінено, але "
              "тотожність і спорідненість треба дооцінити (`update --id … --identity … --kinship … "
              "--candidates … --origin …`).")
    print("Виправте поля (`update --id …`) або понизьте рівень (`update --id … --level ймовірно "
          "--reason \"…\"`).")
    return 1


class _RatingText(str):
    """A gate problem that concerns the ratings, not the reading."""


def _gate_problem(r, base_dir=None, rows=None, _seen=()):
    """Why a stored row does not pass the gate now, or None."""
    c = dict(r)
    label = str(r.get("level") or "").strip().lower()
    try:
        c["level"] = LABEL_TO_LEVEL.get(label) or canon_level(label)
    except GateError as e:
        return str(e)
    try:
        gate(c, base_dir, rows, _seen)
    except RatingError as e:
        return _RatingText(e)
    except GateError as e:
        return str(e)
    return None


_TREE_NO = {"", "ні", "no", "-", "—", "не внесено", "none"}


def done(path) -> int:
    """Definition of done, checked on the ledger: print what is not met.
    Exit code 1 if anything is open, 0 if everything is met."""
    rows, journal = _rows_and_journal(path)
    open_items = []
    for r in rows:
        cid, who = r.get("id"), f"{r.get('person') or ''}: {r.get('claim') or ''}".strip(": ")
        label = str(r.get("level") or "").strip().lower()
        level = LABEL_TO_LEVEL.get(label) or ALIASES.get(label) or (label if label in LEVELS else None)
        if level is None:
            open_items.append(f"{cid} {who} — рівень «{r.get('level')}» не з чотирьох дозволених")
            continue
        if level == "confirmed":
            why = _gate_problem(r, os.path.dirname(os.path.abspath(path)), rows)
            if isinstance(why, _RatingText):
                open_items.append(f"{cid} {who} — «підтверджено» лише прочитання: {why}")
            elif why:
                open_items.append(f"{cid} {who} — «підтверджено» без незалежної перевірки: {why}")
        if level == "not_found" and not str(r.get("source") or "").strip():
            open_items.append(f"{cid} {who} — «не знайдено», але не сказано, де шукали (джерело)")
        tree = str(r.get("tree") or "").strip().lower()
        if level == "hypothesis" and tree not in _TREE_NO and not re.search(r"гіпотез|hypothes", tree):
            open_items.append(f"{cid} {who} — гіпотеза в дереві без позначки «гіпотеза» "
                              f"(«У дереві»: {r.get('tree')})")
    for cid in _duplicate_ids(rows):
        open_items.append(f"{cid} — ID використано двічі або більше: дайте одному з рядків новий ID")
    for cid, causes in _open_reviews(rows, journal).items():
        open_items.append(f"{cid} — спирається на виправлений рядок {', '.join(causes)}: перегляньте висновок "
                          f"(`update` або `review`)")
    nofrag = [r for r in rows if str(r.get("level") or "").strip().lower() == "підтверджено"
              and str(r.get("checked_kind") or "") == "людина" and not _has_fragment(r)
              and str(r.get("fragment") or "").startswith(NO_FRAGMENT.strip())]
    waiting = [r for r in rows if str(r.get("level") or "").strip().lower() == "ймовірно"
               and r.get("read_by") and not r.get("checked_by")]
    if open_items:
        print(f"Не виконано ({len(open_items)}):")
        for line in open_items:
            print(f"  - {line}")
    else:
        print(f"Реєстр: усі {len(rows)} тверджень проходять перевірки Definition of done.")
    if nofrag:
        print(f"\nПідтверджено людиною без фрагмента ({len(nofrag)}) — назвіть це у звіті:")
        for r in nofrag:
            print(f"  - {r.get('id')} {r.get('person')}: {r.get('claim')} — {r.get('fragment')}")
    unproven = [r for r in rows if str(r.get("level") or "").strip().lower() == "не знайдено"
                and str(r.get("source") or "").strip() and not has_control(r)]
    if unproven:
        print(f"\n«Не знайдено» без контрольного пошуку ({len(unproven)}) — у звіті кажіть «не бачили»:")
        for r in unproven:
            print(f"  - {r.get('id')} {r.get('person')}: {r.get('claim')} — {r.get('source')}")
    if waiting:
        print(f"\nПрочитано раз, лишаються «ймовірно» ({len(waiting)}). Перевірте пакетом ті, на яких тримається "
              f"гілка або які йдуть у дерево як факт; решта не зупиняє пошуку:")
        for r in waiting:
            print(f"  - {r.get('id')} {r.get('person')}: {r.get('claim')}")
    return 1 if open_items else 0


def export_md(path):
    rows = _rows(path)
    print("| ID | Твердження | Рівень | Прочитання / тотожність / спорідненість | Інші кандидати | "
          "На чому тримається | Скан | Прочитав / перевірив |")
    print("|---|---|---|---|---|---|---|---|")
    for r in rows:
        claim = f"{r['person']}: {r['claim']}" if r.get("person") else r["claim"]
        basis = r.get("reasoning") or r.get("source") or ""
        extra = [f"походження: {r['origin']}" if r.get("origin") else "",
                 f"акт: {r['act']}" if r.get("act") else "",
                 f"спирається на {r['based_on']}" if r.get("based_on") else ""]
        basis = "; ".join(x for x in [str(basis)] + extra if x)
        rated = " / ".join(str(r.get(k) or "—") for k in RATINGS)
        scan = r.get("link") or r.get("image") or "—"
        if r.get("link"):
            kind = "скан" if "/3:1:" in r["link"] else ("лише індекс" if "/1:1:" in r["link"] else "посилання")
            scan = f"[{r.get('image') or kind}]({r['link']})"
        who = " / ".join(x for x in (r.get("read_by"), r.get("checked_by")) if x) or "—"
        cells = [r["id"], claim, f"**{r['level']}**", rated if rated.strip("— /") else "—",
                 r.get("candidates") or "—", basis, scan, who]
        print("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in cells) + " |")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("file")
    p = sub.add_parser("add"); p.add_argument("file")
    p.add_argument("--json"); p.add_argument("--from", dest="src")
    p.add_argument("--allow-duplicates", action="store_true",
                   help="add a claim even if the same person+claim+link is already there")
    p = sub.add_parser("set"); p.add_argument("file"); p.add_argument("--id", required=True)
    p.add_argument("--level", required=True); p.add_argument("--checked-by")
    p.add_argument("--checked-model"); p.add_argument("--checked-kind"); p.add_argument("--read-model")
    p.add_argument("--compare-file", help="comparison of the two readings (compare_readings.py --out)")
    p.add_argument("--fragment", help="saved crop the person compared the transcription with")
    p.add_argument("--no-fragment", metavar="REASON", help="person check without a crop: why")
    for key in ("reading", "identity", "kinship", "candidates", "origin"):
        p.add_argument("--" + key, metavar="TEXT")
    p.add_argument("--reason", help="why; required to take «підтверджено» off")
    p = sub.add_parser("update", help="change any fields of one row; the gate runs again")
    p.add_argument("file"); p.add_argument("--id", required=True)
    for key in KEYS:
        if key not in ("id", "checked_on"):
            p.add_argument("--" + key.replace("_", "-"), dest="u_" + key, metavar="TEXT")
    p.add_argument("--no-fragment", dest="u_no_fragment", metavar="REASON",
                   help="person check without a crop: why")
    p.add_argument("--reason", help="why the row changes; required for a correction, kept in «Виправлення»")
    p.add_argument("--wording-only", action="store_true",
                   help="only our own wording or spelling changed, the meaning is the same: the level stays")
    p = sub.add_parser("affected", help="conclusions that rest on a corrected row (exit 1 if any waits for a review)")
    p.add_argument("file"); p.add_argument("--id", help="everything that rests on this row")
    p = sub.add_parser("review", help="a conclusion was looked at after a correction and still holds")
    p.add_argument("file"); p.add_argument("--id", required=True); p.add_argument("--reason", required=True)
    p = sub.add_parser("summary"); p.add_argument("file")
    p = sub.add_parser("export-md"); p.add_argument("file")
    p = sub.add_parser("repaint", help="paint every row by its level and update the legend")
    p.add_argument("file")
    p = sub.add_parser("check", help="run the gate over every row, e.g. after edits in Excel (exit 1 if any fails)")
    p.add_argument("file")
    p = sub.add_parser("done", help="Definition of done: list what is still open (exit 1 if any)")
    p.add_argument("file")
    a = ap.parse_args(argv)
    if a.cmd not in ("init", "add"):
        require_file(a.file)
    elif os.path.exists(a.file):
        require_file(a.file)
    if a.cmd == "init":
        init(a.file); print(f"Створено {a.file}")
    elif a.cmd == "add":
        data = read_json_arg(a.json, a.src)
        add(a.file, data if isinstance(data, list) else [data], a.allow_duplicates)
    elif a.cmd == "set":
        set_level(a.file, a.id, a.level, a.checked_by,
                  {"checked_model": a.checked_model, "checked_kind": a.checked_kind,
                   "read_model": a.read_model, "compare_file": a.compare_file,
                   "fragment": a.fragment or (NO_FRAGMENT + a.no_fragment if a.no_fragment else None),
                   "reading": a.reading, "identity": a.identity, "kinship": a.kinship,
                   "candidates": a.candidates, "origin": a.origin}, a.reason)
    elif a.cmd == "update":
        changes = {k[2:]: v for k, v in vars(a).items() if k.startswith("u_")}
        reason = changes.pop("no_fragment", None)
        if reason:
            changes["fragment"] = NO_FRAGMENT + reason
        update(a.file, a.id, changes, a.reason, a.wording_only)
    elif a.cmd == "affected":
        raise SystemExit(affected(a.file, a.id))
    elif a.cmd == "review":
        review(a.file, a.id, a.reason)
    elif a.cmd == "repaint":
        repaint(a.file)
    elif a.cmd == "check":
        raise SystemExit(check(a.file))
    elif a.cmd == "done":
        raise SystemExit(done(a.file))
    elif a.cmd == "summary":
        summary(a.file)
    else:
        export_md(a.file)


if __name__ == "__main__":
    main()
