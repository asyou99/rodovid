---
name: family-report
description: "This skill should be used when research results are to be shown to the family: a PDF report with stories, people by generation and documents, a large family tree for printing, and an interactive HTML tree where every link opens its evidence and the scan fragment — all built from the evidence ledger and the transcription workbooks (xlsx). Trigger on \"зроби звіт для родини\", \"родинний звіт\", \"намалюй дерево\", \"велике дерево для друку\", \"книга роду\", \"інтерактивне дерево\", \"покажи дерево\", \"дерево в PDF\", \"родинне видання\", \"family report\", \"print the family tree\", \"family book\".\n"
metadata:
  version: "0.13.0"
---

# Family report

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

Turns what has been established into something the family can read. It adds
no conclusions: every level comes from the evidence ledger, and what is not
proven is shown as not proven.

Three files:

| File | For |
|---|---|
| `родинний-звіт.pdf` | reading and printing: first page with contents, overview of the tree, stories, people by generation, open questions, documents with fragments and transcriptions. With `--for relatives`: the tree from the oldest ancestor with both spouses' branches, a page for each person (photo, short life, scans), and the evidence in a separate `докази.pdf` |
| `велике-дерево.pdf` | the whole tree on one page as large as it needs (plotter, screen) |
| `родинне-дерево.html` | one file that works offline: the tree with search and zoom; a person's card shows the relatives, the level of each link and the evidence with the scan fragment; the tab «Документи» holds every document with its number, pictures, link to the original and a field for corrections |

## The report workbook

`<рід>-звіт.xlsx` holds only what the ledger does not: who is who, how they
are joined, and what to tell. The person can edit it in Excel. The script is
`${CLAUDE_SKILL_DIR}/scripts/family_report.py` (next to this file). If that
path does not exist (some hosts do not fill in the placeholder), look for it
in plugin folders only:
`find "$HOME/.claude/plugins" /mnt /sessions -maxdepth 8 -path "*/skills/family-report/scripts/family_report.py" 2>/dev/null | head -1`
— never search the whole disk.

```
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" init <рід>-звіт.xlsx --ledger <рід>-докази.xlsx --title "Рід …"
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" from-ledger <рід>-звіт.xlsx               # people of the ledger
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" import-mentions <рід>-звіт.xlsx "<документ> — особи, місця, розбіжності.xlsx" --surname <прізвище>
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" mentions <рід>-звіт.xlsx                  # mentions still without a person
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" assign <рід>-звіт.xlsx --person P003 --mentions M012,M013
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" add <рід>-звіт.xlsx --sheet links --from links.json   # or people, stories, documents, settings
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" documents <рід>-звіт.xlsx                 # scans of the ledger → «Документи»
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" check <рід>-звіт.xlsx
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" build <рід>-звіт.xlsx --out <тека> [--only html] [--living hide] [--for relatives]
```

The HTML needs only openpyxl. The PDF files need reportlab
(`python3 -m pip install reportlab`; on Python 3.9 `"reportlab<5"`) and a font with Cyrillic and ѣ (PT Serif,
Noto Serif, Liberation, Times New Roman or DejaVu are found by themselves).

## Steps

1. **Sources.** Ask which ledger and which transcription workbooks to use if
   the project has several, and who the starting person is. Without a ledger
   the report can be built from the transcription workbooks alone, but then no
   link is above «ймовірно»: say so before starting.
2. **People.** `from-ledger` adds the names of the ledger; check namesakes and
   two forms of one name before going on. Run it again after new rows in the
   ledger: it fills empty dates of people who are there, shows the dates that
   differ and changes nothing that is filled in. Whoever should stay out goes
   into the field «Не додавати з реєстру» on the sheet «Звіт». It takes a date
   from a row whose event says birth or death («народження», «хрещення»,
   «смерть», «розстріл», «загинув»), so keep to one event per ledger row:
   «арешт, розстріл» with one date says nothing about either. Add others with
   `add --sheet people`: fields id, name, maiden, sex (ч / ж), birth,
   birth_place, death, death_place, occupation, living (так / ні), evidence,
   bio, photo.
3. **Mentions.** Rows of the transcription workbooks become evidence M001….
   `mentions` groups them by spelling. The same spelling is not the same
   person: decide by «Хто це за текстом», and leave doubtful ones without a
   person.
4. **Links.** `add --sheet links`: person, relation (батько / мати /
   подружжя), relative (who that is), nature (рідний / усиновлення / опіка),
   evidence, note. «P001, батько, P002» means: the father of P001 is P002.
   Cite the row that states this very kinship. The script gives the link the
   level of the best such row; a row about something else gives only
   «гіпотеза», and so does a link with no evidence. **The nearest generations**
   (the person, their parents and grandparents) usually have no document: ask
   the person once whom they knew personally and write each link into the ledger
   with the origin «знає родина»; otherwise the tree breaks off between the
   living and the first document. A row «підтверджено» that
   does not pass the ledger's gate counts as «ймовірно».
5. **Stories.** Short texts a relative would want to read, each about one
   person, household or turn of events: who, when, where, what the record
   shows, what is still unknown. Facts only from the cited rows; mark a guess
   as a guess in the sentence itself («ймовірно», «за спогадом онуки»). Quote a
   memoir briefly and say whose it is. A story without evidence is labelled
   «родинний переказ». Leave out invented scenes, feelings and dialogue.
6. **Documents.** `documents` makes a row for every scan of the ledger; add the
   other papers (photos, letters, awards, work cards) with `add --sheet
   documents`: title, date, people (IDs), what, ref (where it is kept), link (one
   per line, «Анкета https://…»), state (можна завантажити / видно на сайті /
   замовити в архіві / удома / не прочитано), pictures (one per line, «файл |
   підпис», path from the workbook), evidence, todo. The numbers Д01… never
   change, because people refer to them; new documents go to the end. When the
   person sends an original, save it as `оригінали/Д08….jpg` next to the workbook
   and build again: it becomes the first picture of that document. A document
   whose crop shows a living person needs another crop.
7. **`check`** before every build. Fix «Треба виправити»; go through «Зверніть
   увагу» with the person where it needs their knowledge (who is living, which
   of two fathers).
8. **`build`** (for the family take `--for relatives`), then look at the result yourself: open the pages as pictures
   if you can, check that names are not cut, the lines lead to the right
   people, the fragments show the right entry. Give the person the files and
   say what is confirmed, what is not, and who is shown by name only.

## A file for a genealogy program

`${CLAUDE_SKILL_DIR}/scripts/gedcom_export.py` writes the same workbook as
GEDCOM 5.5.1, which Gramps, MyHeritage, Ancestry, Geni and others open:

```
python3 "${CLAUDE_SKILL_DIR}/scripts/gedcom_export.py" build <рід>-звіт.xlsx --out <рід>.ged [--only-confirmed] [--living hide]
python3 "${CLAUDE_SKILL_DIR}/scripts/gedcom_export.py" check <рід>.ged
```

- Links «підтверджено» and «ймовірно» go in, with their level in a note;
  `--only-confirmed` leaves only the first. Hypotheses never go in: a program
  would show them as facts. The script lists what it left out and where the
  tree breaks off, and the person should see that list. When it breaks off near
  the living, the cure is a «знає родина» row, not a document.
- A date without evidence is left out unless `--with-unsourced` is given; then
  the file says that it has none.
- Every fact and link carries its source: archive reference, page, the words
  of the record, and the ledger row.
- Living and possibly living people have only a name, without dates or
  sources; `--living hide` takes the name away too.
- Dates stay as in the record, before February 1918 in the old style, with a
  note; `--julian` marks them as Julian for programs that understand it.
- The file is written to the computer and sent nowhere. Uploading it to a
  site makes the tree available to that site: that is the person's decision,
  and for a public tree take `--living hide`.

## Living people

A person with «Жива людина: так», or with no death recorded and a birth less
than 110 years ago, is protected: by default only the name is shown, without
dates, places, evidence or biography. `--living hide` also replaces the name and
leaves out stories about them: use it for any copy that leaves the closest
family. `--living full` is only for the person's own copy and only when they
ask for it. The script cannot see a living person named inside a transcription,
a story text or on a photo: read those before the file is shared. Never publish
the files; the person decides who gets them.

## Rules

- The report repeats the ledger. If something in it looks wrong, correct the
  ledger (`ledger.py update … --reason`) and build again; do not edit levels in
  the report.
- After corrections in the ledger the old files are out of date, the GEDCOM
  among them: say so and offer to rebuild.
- Do not reproduce copyrighted pages; fragments of archive scans and the
  family's own papers are fine.
- Hypotheses stay visible as dotted lines. If the person wants a copy without
  them, leave those links out of a separate workbook for that copy.
