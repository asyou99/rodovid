---
name: scan-transcribe
description: "This skill should be used when reading or transcribing scans of Ukrainian and Russian-Empire church records and censuses — metric books (метричні книги), confession registers (сповідні розписи), revision lists (ревізькі казки), the Rumyantsev Description — from photos, PDFs, FamilySearch, ДАЧО or ЦДІАК images, and when building an index workbook from them. Trigger on \"прочитай скан\", \"розшифруй запис\", \"транскрибуй\", \"що написано на зображенні\", \"перепиши двір\", \"зроби індекс метрик\", \"прочитай сторінки 120–140\", or when scan images are attached.\n"
metadata:
  version: "0.10.0"
---

# Transcribing record scans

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


Read `references/reading-guide.md` before the first scan of a session,
and `references/schema.md` when writing an index workbook.

## Which model reads

Handwriting accuracy differs sharply between models. Which model has which
role is kept in one place, `references/model-choice.md` (the test, the
table and the current assignment); this section uses the roles only.
Apply it to every reading of a handwritten scan, by you or by a sub-agent:

- **First reading: the first-reader model.** Start `scan-reader` with the
  `model` that model-choice.md gives for the first reader. If this
  conversation runs on another model, say so to the person before reading
  and still start the readers on the first-reader model.
- **Blind second reading: the second-reader model** — always a different
  model from the first reading. For every entry a conclusion depends on,
  and for whole pages when the person asks for a full transcription, start
  a second reader with that `model` on the same images, without the first
  reading. A second reading by the same model as the first does not count
  as independent.
- **When the first-reader model is not available** (usage limit reached
  mid-run, or not on the plan): tell the person at once, before
  continuing, and let them choose — wait for it, or go on with the
  second-reader model. If they choose to go on, name the model that read
  each block in the report («Перше читання: <модель> (<перший читач>
  недоступний)»); a blind second reading of those blocks by the same model
  is «не незалежне», so every field a conclusion rests on stays at most
  «ймовірно» and goes to «Що лишилося» for a reading by another model or a
  person later. An independent reading by a person or a printed edition
  counts in place of a second model.
- **Never a model that model-choice.md lists as unfit for handwriting.**
- **Text that is already typed needs no strong reader.** Searching and
  summarising xlsx indexes, online index records (FamilySearch `1:1:`),
  printed books and catalog pages can run on the model model-choice.md
  names for typed text; the index scripts need no model at all. Conclusions
  drawn from index rows (who is whose father, which of two namesakes) stay
  with the main conversation's model.
- **Compare field by field with the script**, not by eye (names,
  patronymics, surnames, ages, sums, land and hay figures):
  `python3 "${CLAUDE_SKILL_DIR}/scripts/compare_readings.py" <first notes> <second notes> --decisive <fields> --out <case>-звірка-<ID>.json`.
  It folds ѣ/е, і/и, final ъ and case, compares numbers as numbers, and
  says whether the two models differ. Where the readings agree, record the
  reading as usual and put the `.json` into the ledger as `compare_file`.
  Where they differ, do not pick one silently and do not go by the models'
  own confidence: show the person the script's «Розбіжності» table — field,
  first reading, second reading, image, entry — and mark the field `(?)`
  until the person or a zoomed re-reading settles it. For a field that
  decides a person, a date or a kinship link, run the `evidence-verifier` in
  its `disagreement` mode first: it explains the strokes and the grammar of
  each version, compares with other words of the same scribe, and says
  whether the difference matters or is only spelling. Its opinion goes to
  the person with the crop; it is not a third vote.
- **Say which model read.** Start every transcription report with two
  lines: «Перше читання: <модель>» and «Друге читання: <модель>» or
  «Друге читання: не робилось». Take them from
  `python3 "${CLAUDE_SKILL_DIR}/scripts/readlog.py" summary <notes files>`,
  which reads the models you passed (written in the notes headers), not
  from the reader's own words. If both lines name
  the same model, add «не незалежне». When no second reading was done for
  an entry a conclusion depends on, offer it as the next step.
- **The main conversation is not switched.** Only sub-agents get another
  model. The main conversation does not read handwritten ranges itself: it
  hands them to a `scan-reader`.
- A field both models read the same way is still one line of evidence from
  one source: the level rules above are unchanged.

## Reading a scan

1. Identify the document first: archive reference, book, year, church,
   page/image number, which part (births / marriages / deaths /
   household list). Write it at the top of the output.
2. Read the whole row across both pages of the spread. Transcribe in the
   original language and word order; do not translate names. Spelling:
   the record's letters in transcriptions and the ledger, modern spelling
   in index workbooks (`references/schema.md`, «Spelling»).
3. Mark every uncertain word with `(?)` and illegible parts with
   `[неразборчиво]`. When a reading is chosen because of context (a
   guarantor with the same surname, a monthly total), say so in the note.
4. Zoom until letters are distinct before deciding any name, patronymic
   or number that a conclusion will rest on, and decide a doubtful letter by
   other words of the same scribe (`references/reading-guide.md`, «Deciding a
   doubtful word»). If the image is too poor, say so and name a better copy
   (the oblast archive's own scans, another filming). Never decide from an
   image that an AI has «restored» or upscaled.
5. Check who does what: the grammatical subject of the verb, the person a
   pronoun stands for, the continuation on the next page, the month heading
   on an earlier one.
6. Check against the monthly totals ("Итого в … месяце") and the
   numbering; report missing or duplicated numbers.
7. For a person-search task, return only the relevant records in full
   plus a line per neighbouring record that could be family (same
   surname, same godparents).

## Building or extending an index workbook

Use `${CLAUDE_SKILL_DIR}/scripts/index_writer.py` (next to this file).
If that path does not exist (some hosts do not fill in the placeholder),
look for the script in plugin folders only:
`find "$HOME/.claude/plugins" /mnt /sessions -maxdepth 8 -path "*/skills/scan-transcribe/scripts/index_writer.py" 2>/dev/null | head -1`
— never search the whole disk.

```
python3 "${CLAUDE_SKILL_DIR}/scripts/index_writer.py" init "<Повіт> <рік> рік метрики.xlsx"
python3 "${CLAUDE_SKILL_DIR}/scripts/index_writer.py" add  "<file>" --sheet birth    --from rows.json
python3 "${CLAUDE_SKILL_DIR}/scripts/index_writer.py" add  "<file>" --sheet marriage --from rows.json
python3 "${CLAUDE_SKILL_DIR}/scripts/index_writer.py" add  "<file>" --sheet death    --from rows.json
```

Household lists (confession registers, revisions, the Rumyantsev
Description, Cossack lists) go to the sheet «Двори», one row per person:
`index_writer.py add "<file>" --sheet household --from rows.json`
(columns in `references/schema.md`, «Двори»). Then
`${CLAUDE_PLUGIN_ROOT}/skills/metric-index-search/scripts/households.py`
lines the households up across years.

Readings by agents go in without retyping:
`index_writer.py add "<file>" --sheet birth --from-agent-file <notes.md>`
takes the «Поля» rows of an agent notes file (`references/schema.md`,
«Agent notes file»), one index row per image and entry, in modern spelling.

Rows are JSON objects with the schema's column names; the writer rejects
unknown columns, rows without `Файл`, dates not written as `YYYY-MM-DD`
(`YYYY-MM` or `YYYY` when that is all the record gives) and sex other than
`М` / `Ж`, and highlights cells with (?). A row that is already in the sheet
is refused: change it with `update` instead of adding it again
(`--allow-duplicates` only for a real second record).
After each book, run the QA check from the `metric-index-search` skill
(`${CLAUDE_PLUGIN_ROOT}/skills/metric-index-search/scripts/check_transcription.py`) and fix numbering, date and sex/counter
issues by re-reading the scans, not by editing data to fit.

The same writer is used for rows copied from an online index (FamilySearch
search results): `Файл` = scan link `3:1:` if the scan was opened, else the
index link `1:1:` or `індекс: <collection>`. When a scan is later opened,
update the row's `Файл` and fix the transcription from the scan:

```
python3 "${CLAUDE_SKILL_DIR}/scripts/index_writer.py" update "<file>" --sheet birth --church Троицкая --year 1890 \
        --number 12 --name Афанасий --set '{"Файл": "https://…/ark:/61903/3:1:…"}'
```

`update` changes exactly one row (found by place, church, year, number and
part of a name) and refuses when none or several rows match.

## Reading economy

Lessons from a real case (Borzna, revisions of 1737–1738, 10 Nov 2026),
where most of the cost went into reading that could not change the answer.

- **Find the section by structure, not by sweep.** Large composite cases
  (regiment revisions, oath books, Rumyantsev volumes) have cover pages per
  sotnia, a summary table («табель») listing the sotnias in order, and the
  same order of sections from year to year. Check the neighbouring year's
  map first: in the Nizhyn regiment revisions Borzna follows Konotop in
  both 1737 and 1738. Then probe: every 10th image reading only the heading,
  and bisect between the two probes that bracket the target. Do not read
  ranges «суцільно» to find a section — in the Borzna case about 160 images
  were read that way in the wrong parts of the film.
- **A mapping reader reads headings only.** Its report is a table
  image → heading. It does not transcribe entries, and it does not get a
  «part 2, if resources remain».
- **Surname pass.** When the question is whether a surname occurs, the
  reader lists name and surname per line with the image and line number.
  Numeric columns, ages and remarks are read only for lines with a target
  surname. A full line-by-line transcription of a list is done only when
  the person asks for the whole list.
- **Targeted second reading.** The blind second reader gets the image and
  the line numbers (or «all surnames beginning with Т, Б, С on this
  page»), not «transcribe the page again».
- **One block, one agent.** Every zoomed image stays in the agent's context
  and makes each later step dearer, so a fresh agent per block is cheaper
  than one long agent. One task per agent. See «Long ranges».
- **One column of many pages at once.** In a ruled register look at the
  surnames only: `column_strips.py` cuts the same column out of every saved
  scan and puts the strips side by side.

  ```
  python3 "${CLAUDE_SKILL_DIR}/scripts/column_strips.py" grid   <one scan> --out сітка.jpg            # coordinates of the column
  python3 "${CLAUDE_SKILL_DIR}/scripts/column_strips.py" sheets <folder> --box 0.10,0.05,0.35,0.97 --out <folder>
  ```

  Each strip carries its page number; missing numbers are listed. The strips
  only show which pages to open: a name is read and cited from the full page,
  and a page without a hit on the strip is «переглянуто стовпець», not «read».
  Check the box on the first and the last pages, because the layout may change
  inside a book. Needs Pillow (`python3 -m pip install pillow`).
- **Running text last.** Deeds, wills and court extracts cost the most per
  image and rarely name a father. Look for the case's own register of
  documents first; read continuously only with the person's approval.
- **The 30-image rule** from `rodovid-case` step 3 applies to every run
  started from this skill as well.

## Long ranges

Read long ranges (dozens to hundreds of images) as **sequential blocks**, one
`scan-reader` at a time in the background (or a general-purpose agent with
the instructions from the plugin's `agents/scan-reader.md`), a new one for
each block. The block sizes are in that agent's description; never run
several readers in the same browser. Every reader gets, in its brief, the
path of its own notes file and the model it was started with; the file
follows `references/schema.md`, «Agent notes file», and the reader updates
it after every scan (images read, records found, images only partly
legible), so a dropped connection costs one scan, not the block. Before a
run, size it with
`python3 "${CLAUDE_SKILL_DIR}/scripts/readlog.py" plan --from <a> --to <b>`
(`--kind census` for confession registers, revisions and скоропис,
`--kind headings` for mapping): it gives the blocks and says when the run
is over 30 images and needs the person's yes. After each block,
`readlog.py summary <notes files>` shows what was read, what only partly
(for «Що лишилося») and what is left. Readers may run in parallel only on
sources that need no browser (attached files, Commons PDFs, saved tiles).
Send every finding a conclusion depends on to the `evidence-verifier` for
an independent second reading.

## Getting enough resolution

- FamilySearch viewer: close the index panel at the bottom, use the
  viewer's own zoom (double-click or «+») until the line fills the screen,
  then screenshot/zoom that region. Small 18th-century hands need two zoom
  steps.
- ЦДІАК archium: open the page image itself in its own tab (the image file
  behind the viewer) instead of reading the scaled viewer, then zoom
  regions.
- To let several readers work on one page without the browser, save the
  page as overlapping full-resolution tiles once (show the image at its
  natural size, shift it by about 600 px per step, save each screenshot),
  then give all readers the same tile files. Readers of saved tiles may run
  in parallel; the one-reader-per-browser rule applies only to capturing.
- Books on Wikimedia Commons (which ones: `source-map-ua`, `sources.py find`)
  need no browser: save the pages as pictures.

  ```
  python3 "${CLAUDE_SKILL_DIR}/scripts/commons_pages.py" list "ДАПО Р-9126-32"                     # files whose name begins so
  python3 "${CLAUDE_SKILL_DIR}/scripts/commons_pages.py" info "<file>"                             # pages, licence, source
  python3 "${CLAUDE_SKILL_DIR}/scripts/commons_pages.py" get  "<file>" --pages 3-20 --out <folder> [--width 3840]
  ```

  It is the only script of the plugin that uses the network, and only
  commons.wikimedia.org: public files, no account, at most 60 pages in a run
  with a pause between them. What is sent is the file name and page numbers,
  never a name we search for. It continues where it stopped and writes the
  source of the pages to «джерело.txt». The 30-image rule applies to reading
  them. When the host is closed to the shell, read in the browser.
- If letters still merge, mark the page «частково читається» in the
  notes file and the case note, and do not draw conclusions from it;
  the verifier or the person can re-read it later.

## Copying citations

Take DGS, image number («Снимок N»), page side (Л/П) and entry number from
the viewer while the image is open, and the scan link from the address bar
(`…/ark:/61903/3:1:…`). Do not reuse numbers from older notes without
opening the image — older notes have contained wrong image numbers.
