---
name: family-report
description: "This skill should be used when research results are to be shown to the family: a PDF report with stories, people by generation and documents, a large family tree for printing, and an interactive HTML tree where every link opens its evidence and the scan fragment — all built from the evidence ledger and the transcription workbooks (xlsx). Trigger on \"зроби звіт для родини\", \"родинний звіт\", \"намалюй дерево\", \"велике дерево для друку\", \"книга роду\", \"інтерактивне дерево\", \"покажи дерево\", \"дерево в PDF\", \"родинне видання\", \"family report\", \"print the family tree\", \"family book\".\n"
metadata:
  version: "0.10.0"
---

# Family report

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

Turns what has been established into something the family can read. It adds
no conclusions: every level comes from the evidence ledger, and what is not
proven is shown as not proven.

Three files:

| File | For |
|---|---|
| `родинний-звіт.pdf` | reading and printing: first page with contents, overview of the tree, stories, people by generation, open questions, documents with fragments and transcriptions |
| `велике-дерево.pdf` | the whole tree on one page as large as it needs (plotter, screen) |
| `родинне-дерево.html` | one file that works offline: the tree with search and zoom; a person's card shows the relatives, the level of each link and the evidence with the scan fragment |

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
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" add <рід>-звіт.xlsx --sheet links --from links.json   # or people, stories, settings
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" check <рід>-звіт.xlsx
python3 "${CLAUDE_SKILL_DIR}/scripts/family_report.py" build <рід>-звіт.xlsx --out <тека> [--only html] [--living hide]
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
   two forms of one name before going on. Add others with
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
   «гіпотеза», and so does a link with no evidence. A row «підтверджено» that
   does not pass the ledger's gate counts as «ймовірно».
5. **Stories.** Short texts a relative would want to read, each about one
   person, household or turn of events: who, when, where, what the record
   shows, what is still unknown. Facts only from the cited rows; mark a guess
   as a guess in the sentence itself («ймовірно», «за спогадом онуки»). Quote a
   memoir briefly and say whose it is. A story without evidence is labelled
   «родинний переказ». Leave out invented scenes, feelings and dialogue.
6. **`check`** before every build. Fix «Треба виправити»; go through «Зверніть
   увагу» with the person where it needs their knowledge (who is living, which
   of two fathers).
7. **`build`**, then look at the result yourself: open the pages as pictures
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
  would show them as facts. The script lists what it left out, and the person
  should see that list.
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
