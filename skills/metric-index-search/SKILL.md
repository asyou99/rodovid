---
name: metric-index-search
description: "This skill should be used when searching transcribed metric-book indexes (Excel workbooks with sheets Рождения / Браки / Смерти) for a person, surname or family, reconstructing sibships, checking which churches and months a set of indexes covers, or QA-checking a transcription workbook. Trigger on \"знайди в метриках\", \"пошукай прізвище\", \"хто з Третяків\", \"всі записи про\", \"діти Якова\", \"хрещені\", \"поручителі\", \"чи повний рік\", \"покриття метрик\", \"перевір транскрипцію\", \"search the metric index\", or when xlsx files named like \"Борзнянський повіт 1890 рік метрики.xlsx\" are attached.\n"
metadata:
  version: "0.13.0"
---

# Searching metric-book indexes


## Which model

Index workbooks are typed text: the scripts do the search, and a sub-agent
that only runs them and lists rows may be started on the model that
`scan-transcribe/references/model-choice.md` names for typed text. The
handwriting readers are needed only when a row has to be checked against
the handwritten scan (see the `scan-transcribe` skill, «Which model reads»).

<!-- common-rules:start — generated from tools/common-rules-short.md by tools/sync_common.py; edit the source, not this copy -->
## Common rules (short)

The full text is the section «Common rules» of the `rodovid-case` skill. If
that skill is not loaded in this conversation, read the section once before
you start an agent or open the browser:
`sed -n '/common-rules:start/,/common-rules:end/p' "${CLAUDE_PLUGIN_ROOT}/skills/rodovid-case/SKILL.md"`

- **Language.** Talk in the person's language. Files, notes and briefs for
  agents are in the project language (Ukrainian unless the project says
  otherwise); quotations keep the record's own spelling.
- **Browser.** Only a site's normal pages: no cookies, tokens, internal
  endpoints, passwords or CAPTCHAs. Close only the tabs you opened. One agent
  at a time in one browser. A site that does not answer: note it, go on with
  another source, come back later. A covered window: tell the person. A
  connector (MCP) that the person added is a normal way in too.
- **Who does what.** Online indexes, scans and checks go to the agents
  (`index-searcher`, `scan-reader`, `evidence-verifier`), each started with the
  model and effort that `scan-transcribe/references/model-choice.md` names. The main
  session plans, reasons and writes.
- **Levels.** Only підтверджено / ймовірно / гіпотеза / не знайдено.
  «Ймовірно» is a normal working result: tell the person at once and search on
  from it. A record is «підтверджено» only after a blind second reading by a
  different model, or after the person compared the transcription with a saved
  fragment of the scan.
<!-- common-rules:end -->


The scripts in `${CLAUDE_SKILL_DIR}/scripts/` (next to this file) read every xlsx in a folder,
match sheets by name and columns by header, and fold spelling variants:
Ukrainian/Russian/pre-reform letters (і/и/ы, є/е/ѣ, ь/ъ), surname case
endings (Третьяк = Третяк = Третьякова), church vs. vernacular given names
(Иоанн = Іван, Иаков = Яків, Адария = Дарія; list in `given_names.json`)
and patronymic forms (Николаев/Николаевна/Миколаївна/Николавна → Николай).
A name is read in any usual order: «Третьяк Яков Антонович», «Мария дочь
Якова», «Якова Третьяка сн Антон», «Мария Якова Третьяка дочь». When the
order allows another reading, the scripts say so with «(?)»: check the scan.

Run them as `python3 "${CLAUDE_SKILL_DIR}/scripts/search_index.py" …` (they
import `rodovid_common.py` from the same folder, so any working directory
works), passing the folder or files as arguments. Requires openpyxl.
If that path does not exist (some hosts do not fill in the placeholder),
look for the script in plugin folders only:
`find "$HOME/.claude/plugins" /mnt /sessions -maxdepth 8 -path "*/skills/metric-index-search/scripts/search_index.py" 2>/dev/null | head -1`
— never search the whole disk.
`--kind` takes народження / шлюби / смерті / двори (also рождения / браки /
смерти or birth / marriage / death / household). A wrong path, an old `.xls` file or a missing
openpyxl gives one line saying what to fix (exit code 2): fix that, do not
read the workbook some other way.

## Scripts

| Script | Use |
|---|---|
| `search_index.py PATHS --surname X [--surname Y] [--given] [--patronymic] [--role] [--kind] [--years] [--church] [--mode exact\|prefix\|fuzzy]` | Every record mentioning the surname, one line per record, with the role it appears in (батько, мати, хрещені, наречений, поручителі, померлий, примітка), the spelling matched and its score, scan file and transcriber's note. With `--given` / `--patronymic` a person whose words fit only in another order is marked «з перестановкою слів»: a lead, not a match |
| `families.py PATHS --surname X [--father Name] [--mode]` | Groups births by father → sibships; mothers; child deaths with the same father, the father's own death and his wife's; every other death with the surname under «Інші смерті з цим прізвищем»; recurring godparents. Flags anomalies automatically: several mothers under one father; the same mother under two fathers' names (misreading or another name form: Григорий/Георгий, Феодор Никитин/Марков, Михаил/Мирон); a father too young for a child (Радіон, 4 р., у 19-річного батька) |
| `coverage.py PATHS [--kind] [--church]` | Records per church per month — shows missing churches and months |
| `households.py PATHS [--surname X] [--place P] [--tolerance 2]` | Household lists (sheet «Двори»: confession registers, revisions, Rumyantsev): pairs households of successive years by names and age growth; shows who appeared and who disappeared; flags ages off by more than ±2 years (reasoning pattern 5). A paired household is a lead for pattern 6, not a proof |
| `old_dates.py feast NAME YEAR`, `old_dates.py convert DATE [--from new]`, `old_dates.py number LETTERS` | A church feast or fast as a date in both calendars with the weekday; old style ↔ new style; a number written with Cyrillic letters |
| `check_transcription.py PATHS [--strict]` | QA of a workbook: schema, numbering gaps/duplicates per year, place and church, date consistency, sex vs. counter column, implausible ages, share of uncertain readings per column; `--strict` exits with 1 when there is a «помилка» |

`families.py`, `households.py`, `coverage.py` and `check_transcription.py`
take `--format json` (and `search_index.py` `--format json|csv`) when the result goes to
another script or a file; read the markdown yourself otherwise.

## A name in running text

`search_index.py` reads index workbooks. Everything else of the project —
memoirs, letters, case notes, transcriptions, PAGE XML or ALTO from a
handwriting service — is searched by `search_texts.py`:

```
python3 "${CLAUDE_SKILL_DIR}/scripts/search_texts.py" <folder or files> --term "Вербовий"
python3 "${CLAUDE_SKILL_DIR}/scripts/search_texts.py" <folder> --term "Вербовий" --term "Гнат|Игнатій" --near 3
```

It reads docx, md, txt, xlsx, csv, tsv, json and xml; joins words broken at the end of
a line; folds old and Ukrainian spelling and case endings; and forgives
misread letters (none in a short word, one per four letters, or as many as
`--edits` says; the hit says how many differed). Words of one `--term` that
stand in another order are found too, marked «з перестановкою слів». `--near N` keeps only places
where all terms stand within N lines. A hit is a place to read, not a person:
different surnames can differ by one letter. Files it could not read are
listed (exit code 1): the search did not cover them. Printed or handwritten
pages without a transcription are not covered either.

A folder of volunteer tables (the project «Корені»: `data/csv` of
`github.com/undead404/koreni`, downloaded once) is searched the same way, with
`--edits 0` first: 713,000 rows take about a quarter of a minute. Such a row is
someone's reading of a record: a lead with an address.

## Online index results go into a workbook first

When the records come from an online index (FamilySearch search results,
other databases) rather than an existing xlsx, save every relevant hit as
a row with `${CLAUDE_PLUGIN_ROOT}/skills/scan-transcribe/scripts/index_writer.py` before reasoning about
families — one workbook per case is fine (e.g. «Вибли FamilySearch індекс
Дубинські.xlsx»); years are taken from each record's date. Put in «Файл»
the scan link (`…/ark:/61903/3:1:…`) when the scan was opened, otherwise
the index link (`…/1:1:…`) or `індекс: <collection>`. The scripts mark such
rows «лише індекс» and `check_transcription.py` counts them: conclusions
from them stay at «ймовірно» at most. Then run `families.py`, which
catches the anomalies a manual reading tends to miss.

## How to search well

1. Start with `--mode exact` for the known spelling, then widen with
   `--mode prefix` (catches derived forms: Бугай → Бугаенко) and
   `--mode fuzzy` (Грушак ~ Грушач ~ Гришак). Add known variants as extra
   `--surname` flags. Fuzzy hits are leads only.
2. Look at every role, not only parents: godparents and marriage witnesses
   are usually relatives; a person missing as a parent may appear as a
   godparent and prove they were alive and in the parish.
3. Use `families.py` to see whole sibships before deciding which family
   a child belongs to. Same given name + patronymic ≠ same man: compare
   mother, estate (козак / міщанин / солдат) and godparents.
4. Run `coverage.py` before writing "not found": if the church or month
   is missing, the index cannot answer the question. Then run the same
   command for a record you know is in the workbook: if it does not come up
   either, a filter (kind, years, church, mode) is hiding rows.
5. Never present an index row as proven — and never hold it back. Each
   conclusion cites year, church, record number and scan file, goes to the
   evidence ledger (`evidence-ledger` skill) as `ймовірно`, and is enough to
   search on from; the scan is read when the row carries weight.

## Output

Return the script's markdown table (trim to the relevant rows), then a
short interpretation: who is who, which rows need a scan check, which
roles connect families. Keep uncertain readings marked with (?) exactly as
in the source.
