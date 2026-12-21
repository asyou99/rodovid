---
name: metric-index-search
description: "This skill should be used when searching transcribed metric-book indexes (Excel workbooks with sheets Рождения / Браки / Смерти) for a person, surname or family, reconstructing sibships, checking which churches and months a set of indexes covers, or QA-checking a transcription workbook. Trigger on \"знайди в метриках\", \"пошукай прізвище\", \"хто з Третяків\", \"всі записи про\", \"діти Якова\", \"хрещені\", \"поручителі\", \"чи повний рік\", \"покриття метрик\", \"перевір транскрипцію\", \"search the metric index\", or when xlsx files named like \"Борзнянський повіт 1890 рік метрики.xlsx\" are attached.\n"
metadata:
  version: "0.10.0"
---

# Searching metric-book indexes


## Which model

Index workbooks are typed text: the scripts do the search, and a sub-agent
that only runs them and lists rows may be started on the model that
`scan-transcribe/references/model-choice.md` names for typed text. The
handwriting readers are needed only when a row has to be checked against
the handwritten scan (see the `scan-transcribe` skill, «Which model reads»).

<!-- common-rules:start — generated from tools/common-rules.md by tools/sync_common.py; edit the source, not this copy -->
## Common rules (all rodovid-agent skills)

- **Language.** *Chat language* is the one the person writes in: status
  lines between tool calls, questions, reports. English instructions, tool
  output or web pages are not reasons to switch. *Project language* is the
  one the project's own instructions or notes name, else Ukrainian:
  everything kept or sent beyond this chat — case notes, ledgers, files the
  plugin writes, reason texts in the tree, and prompts for sub-agents, whose
  reports feed those files. Archive requests are always Ukrainian. Section
  headings, ledger columns and level names stay as the plugin defines them.
  Record quotations keep their original language and spelling; in a chat
  in another language, add a short gloss.
- **Browser: normal pages only.** Work through the site's own pages: search
  results with URL parameters, record pages, the image viewer, catalog
  pages, tree person pages. Page JavaScript may read what is on the page and
  press the page's own buttons. Never read cookies, tokens or browser
  storage, and never send fetch/XHR requests to a site's internal endpoints
  (FamilySearch `/service/…`, `/platform/…`, `filmdatainfo`, image-storage
  hosts), with or without `credentials: 'include'`. Notes and summaries of
  earlier chats that describe such calls ("tool knowledge") are outdated —
  do not reuse them. Never enter passwords or solve CAPTCHAs.
- **Choose the browser, don't skip it.** If several Chrome browsers are
  connected, ask the person which one (as the browser tool requires) instead
  of quietly continuing without the browser.
- **Tabs.** Open your own tab and remember its ID; close only tabs you
  opened in this conversation. Tabs that `tabs_context` lists but you did
  not open may belong to the person or to another chat — leave them open.
- **One reader per browser.** At most one agent works in a given browser at
  a time — you or one sub-agent. Several agents in one Chrome caused repeated
  disconnects. Read long ranges as sequential blocks, each with a notes file
  (images done / not done / only partly legible). Parallel sub-agents are
  fine only for sources that need no browser (Commons PDFs, attached files,
  xlsx indexes). While a sub-agent works in the browser, tell the person not
  to use FamilySearch there, to keep the browser window open (not minimised)
  and the screen on: otherwise screenshots hang. If they mention another
  research chat running in the same browser, warn that both will be slower
  and may disconnect.
- **The main session coordinates.** Searching online indexes, reading scans
  and verifying are done by agents: `index-searcher`, `scan-reader`,
  `evidence-verifier`. Every click in the main session costs as much as its
  whole context; an agent starts with an almost empty one. The main session
  plans, briefs the agents, reasons, and writes the ledger and the note. It
  opens the browser itself only for approved changes in the tree, and when
  the person asks to look at one place together, live.
- **Showing an entry.** When the person asks to see entries, send the saved
  fragments («Фрагмент» in the `scan-reader` or `evidence-verifier` report)
  with the transcription and the scan link; do not open the scan yourself.
  When the chat is not in the project language, gloss each transcription
  line in the chat language. For an entry with no saved fragment, start one
  `scan-reader` with the kind of reading *fragments*: image, entry or line,
  and which words to show. In one session, cropping three scans in the main
  session cost about 40 thousand tokens of context.
- **Models.** A handwritten record a conclusion rests on is read by two
  different models: the first reading by the model that
  `scan-transcribe/references/model-choice.md` names as first reader, the
  blind second reading by the model it names as second reader. The agents
  have `model: inherit` and would otherwise run on this conversation's
  model, so pass the model explicitly every time you start `scan-reader` or
  `evidence-verifier`, and write the model you passed (not what the agent
  says about itself) into the ledger as `read_model` / `checked_model`. If
  another model cannot be started here, say so: a second reading by the
  same model is «не незалежне», and the claim stays at most «ймовірно».
- **Levels.** Only підтверджено / ймовірно / гіпотеза / не знайдено.
  «Підтверджено» needs a blind second reading by a different model than the
  first (evidence-verifier), or the person comparing the transcription with
  a saved fragment of the scan. One reading, however clear, or two by the
  same model, is at most «ймовірно» — in reports and in proposals for the
  tree alike. A kinship link needs more than a good reading: the identity of
  the person and the kinship itself are rated separately, and the other
  candidates are named (`evidence-ledger`, «Three ratings»).
<!-- common-rules:end -->


The scripts in `${CLAUDE_SKILL_DIR}/scripts/` (next to this file) read every xlsx in a folder,
match sheets by name and columns by header, and fold spelling variants:
Ukrainian/Russian/pre-reform letters (і/и/ы, є/е/ѣ, ь/ъ), surname case
endings (Третьяк = Третяк = Третьякова), church vs. vernacular given names
(Иоанн = Іван, Иаков = Яків, Адария = Дарія; list in `given_names.json`)
and patronymic forms (Николаев/Николаевна → Николай).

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
| `search_index.py PATHS --surname X [--surname Y] [--given] [--patronymic] [--role] [--kind] [--years] [--church] [--mode exact\|prefix\|fuzzy]` | Every record mentioning the surname, one line per record, with the role it appears in (батько, мати, хрещені, наречений, поручителі, померлий, примітка), the spelling matched and its score, scan file and transcriber's note |
| `families.py PATHS --surname X [--father Name] [--mode]` | Groups births by father → sibships; mothers; child deaths with the same father, the father's own death and his wife's; every other death with the surname under «Інші смерті з цим прізвищем»; recurring godparents. Flags anomalies automatically: several mothers under one father; the same mother under two fathers' names (misreading or another name form: Григорий/Георгий, Феодор Никитин/Марков, Михаил/Мирон); a father too young for a child (Радіон, 4 р., у 19-річного батька) |
| `coverage.py PATHS [--kind] [--church]` | Records per church per month — shows missing churches and months |
| `households.py PATHS [--surname X] [--place P] [--tolerance 2]` | Household lists (sheet «Двори»: confession registers, revisions, Rumyantsev): pairs households of successive years by names and age growth; shows who appeared and who disappeared; flags ages off by more than ±2 years (reasoning pattern 5). A paired household is a lead for pattern 6, not a proof |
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

It reads docx, md, txt, xlsx, json and xml; joins words broken at the end of
a line; folds old and Ukrainian spelling and case endings; and forgives
misread letters (none in a short word, one per four letters, or as many as
`--edits` says; the hit says how many differed). `--near N` keeps only places
where all terms stand within N lines. A hit is a place to read, not a person:
different surnames can differ by one letter. Files it could not read are
listed (exit code 1): the search did not cover them. Printed or handwritten
pages without a transcription are not covered either.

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
5. Never present an index row as proven. Each conclusion cites year,
   church, record number and scan file, and goes to the evidence ledger
   (`evidence-ledger` skill) as `ймовірно` until someone reads the scan.

## Output

Return the script's markdown table (trim to the relevant rows), then a
short interpretation: who is who, which rows need a scan check, which
roles connect families. Keep uncertain readings marked with (?) exactly as
in the source.
