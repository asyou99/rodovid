---
name: rodovid-case
description: "This skill should be used for any multi-step family-history research in Ukrainian / Russian-Empire records: tracing an ancestor, a surname line or a village, answering \"who was the father of …\", or continuing a research case from earlier notes. It orchestrates the source map, index search, scan reading, verification, evidence ledger, case notes, tree updates and archive requests. Trigger on \"досліди рід\", \"досліди гілку\", \"знайди батька\", \"хто батьки\", \"продовжимо дослідження\", \"родовід\", \"генеалогія\", \"шукаю предків\", \"простеж лінію\", \"research my ancestor\", \"trace the family\".\n"
metadata:
  version: "0.13.0"
---

# Running a genealogy research case

Work like a careful archivist with a QA mindset: every claim traceable to
an image, every gap explained, every reading that matters checked by a
second reader, every change to the tree approved.

## How much work the question needs

- **A quick question** — one person, one record, one name («хто це в записі»,
  «чи є такий в індексі», «що в нас є про …», «хто був його батько», when the
  answer is already in the notes, the transcriptions or one index). Look there,
  answer with the level and the source, write a ledger row if something new was
  found, and say in one line what would make it firmer. No source map, no
  verification round, no case note, no checklist.
- **A full case** — several sources, a line over generations, or a result that
  goes into the tree as a fact. The steps below; it is done when the checklist
  at the end passes. If a step cannot be done in this session, the report says
  which one and why, and the affected claims stay at a lower level.

If in doubt, start with the quick answer and offer the full case.

**Finding comes first.** Tell the person a find the moment it is made, with
its level. «Ймовірно» is enough to go on: from a probable father look for the
grandfather, and write in «Спирається на» what the next step rests on. From a
hypothesis look first for the record that would decide it. Verification is for
what carries weight (step 4), not a toll on every step.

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
  press the page's own buttons. A connector (MCP) that the person added is a
  normal way in too. Never read cookies, tokens or browser storage, and never
  send fetch/XHR requests to a site's internal endpoints (FamilySearch
  `/service/…`, `/platform/…`, `filmdatainfo`, image-storage hosts), with or
  without `credentials: 'include'`. Notes and summaries of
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
- **A site that does not answer; a covered window.** «Service unavailable»,
  429, an empty page or a robot check often means that we asked too much. Write
  down the site and the time, go on with another source, come back in some
  minutes or later that day, one page at a time, and list what is still left. A
  robot check is passed only by the person. When a screenshot is needed and the
  window is covered or minimised, tell the person which window to show, and
  meanwhile do what needs no screenshots.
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
- **Models.** A handwritten record that is to be called «підтверджено» is read
  by two different models: the first reading by the model that
  `scan-transcribe/references/model-choice.md` names as first reader, the
  blind second reading by the model it names as second reader. The agents
  have `model: inherit` and would otherwise run on this conversation's
  model, so pass the model (and the effort that file gives) explicitly every time you start `scan-reader` or
  `evidence-verifier`, and write the model you passed (not what the agent
  says about itself) into the ledger as `read_model` / `checked_model`. If
  another model cannot be started here, say so: a second reading by the
  same model is «не незалежне», and the claim stays at most «ймовірно».
- **Levels.** Only підтверджено / ймовірно / гіпотеза / не знайдено.
  **«Ймовірно» is a normal working result**: tell the person at once, write it
  down and search on from it to the next generation; nothing waits for
  «підтверджено» except a fact in the tree. A record is «підтверджено» after a
  blind second reading by a different model than the first
  (evidence-verifier), or after the person compared the transcription with a
  saved fragment of the scan. One reading, however clear, or two by the same
  model, is at most «ймовірно» — in reports and in proposals for the tree
  alike. A kinship link needs more than a good reading: the identity of the
  person and the kinship itself are rated separately, and the other candidates
  are named (`evidence-ledger`, «Three ratings»). Without a scan only two
  things are confirmed: a link between people the teller knew personally
  («знає родина») and a conclusion from rows that are confirmed themselves.
<!-- common-rules:end -->

## 0. Load the case
- Read existing case notes (project docs, memory, attached files) and
  list what is already established, what was rejected, and decisions the
  person made (e.g. "закрито: не шукати жіночі лінії"). Do not re-open
  closed questions unless asked.
- **Read only the notes the question is about.** Notes are read in full
  at every start, so each extra note costs its whole length for the rest of
  the session. If the project has a folder per place or branch, read the
  top-level notes of the one named, once each; look into other notes for a
  name or a year (with `grep` where you can run commands), not whole. If the
  question names no place or branch («що далі?», «як швидше виростити
  дерево?»), do not read every note: read only the «Що лишилося» section of
  each (where you can run commands, in one go:
  `awk 'FNR==1{p=0; print "== " FILENAME} /^## /{p=/^## Що лишилося/} p' <notes>`)
  and the project's list of open questions if it keeps one, propose the
  next steps, and read a full note once the person picks one. In one
  session, reading every village's notes at the start cost about 35 thousand
  tokens.
- Restate the research question in one line: who, what link, which
  place and period. If two readings are possible, ask once.
- **Start from what the family knows.** For a line that begins with the person,
  ask once, in one message, which papers, photos, trees and old notes they already have, and
  who their parents and grandparents were and whom of them they knew personally. Each such link is a
  ledger row with the origin «знає родина» («підтверджено», no document
  needed); what they only heard is «спогад: переповідає». Without these rows the
  tree breaks off between the living and the first document.
- If a living relative may know, say so early: a talk cannot be postponed the
  way an archive can (`relatives-interview` skill).
- Create the task list with these stages: source map → search → read →
  verify what carries weight → ledger → note.

**The main line first.** The main line is the direct ancestors of the starting
person. A side lead (a namesake in the next village, the file of a possible
relative, another family in the same act) is not followed at once: write it into
«Побічні зачіпки» of the note with the possible link, what is there already and
the next step, and go on. When the main line is finished, or its ways are
closed, take the leads one by one and look for the link to it. **When it is
stuck**, first take the leads that can reach its oldest known ancestor: the
files of the children and grandchildren of his possible brothers may name the
common grandfather. The person can change this order.

## 1. Plan with a source map
Use the `source-map-ua` skill: list record series that could answer the
question, their years, archive refs, DGS numbers and status. Pick the
cheapest decisive source first (indexed > unindexed but small >
large unindexed > archive request). Before a search look into the log
(`searchlog.py find`, sheet «Журнал пошуків» of the source map): it may have
been done already; after it, write the row. Early, once per surname and place,
look for other people's trees and memory pages: leads only («чуже дерево»,
`source-map-ua`, `references/familysearch-techniques.md`).

## 2. Search indexes — into files, not into the conversation
- Transcribed xlsx indexes: use `metric-index-search` (`search_index.py`,
  `families.py`, and `coverage.py` before any "not found").
- The project's own transcriptions, notes and memoirs (docx, md, txt, xlsx):
  `${CLAUDE_PLUGIN_ROOT}/skills/metric-index-search/scripts/search_texts.py`
  finds a name in any case form and with misread letters. Do this before
  going online: the answer may already be at home.
- Online indexes (FamilySearch search results): run the `index-searcher`
  agent. Its brief: who, surname variants, years, collections, roles, and a
  table file path in a scratch folder. It returns rows verbatim and draws no
  conclusions; you do. Queries under «Не виконано» are not "not found": run
  them again later or list them in «Що лишилося».
- **Agent files stay out of your context.** Work from the report; do not
  read the file again to see the same rows. If «Збіги» has more rows than the
  report shows, or the report does not say how many, read the file before you
  conclude anything. Whenever you read it, stop at `## Уся таблиця`
  (`sed '/^## Уся таблиця/q' <file>`) and search the rest with `grep` for a
  name or a year. To keep a file, copy it with a command, not by reading and
  rewriting it.
- **Split a broad sweep** («all marriages of a surname») into blocks by
  years, one `index-searcher` each; the limits are in the description of that
  agent.
- When a family or surname has **10 or more** index records, or you are
  reconstructing sibships, save the hits from the agent's table as rows with
  `${CLAUDE_PLUGIN_ROOT}/skills/scan-transcribe/scripts/index_writer.py`
  (schema in `scan-transcribe/references/schema.md`; `Файл` = the scan link
  `3:1:…`, or `індекс: 1:1:…` when only the index was seen). Build the rows
  JSON from the file with a command and pass it with `--from`; do not read
  the table into your context. This script and `ledger.py` make the file's
  short links full; in a note or an agent's brief put
  `https://www.familysearch.org/ark:/61903/` before them yourself. Then run
  `families.py` on the rows — it catches the anomalies a manual reading
  misses (one mother under two fathers' names, a father too young for a
  child). Fewer records can stay in the case note's table.
- Household lists (confession registers, revisions, Rumyantsev, Cossack
  lists): save the households read into the sheet «Двори»
  (`index_writer.py --sheet household`) and run
  `${CLAUDE_PLUGIN_ROOT}/skills/metric-index-search/scripts/households.py`
  to line them up across years (reasoning patterns 5 and 6) before
  deciding which household is the family's.

## 3. Read scans — cheapest step that can answer first
Reading images is the expensive part of a case. Go down this ladder and
stop at the first step that answers the question (details in
`scan-transcribe`, «Reading economy»):

0. **Timeline and editions first.** Check that the event can fall in the
   years you plan to read (reasoning pattern 14), and whether a printed
   edition or forum transcription of the record exists (`source-map-ua`,
   archives.md) — it gives entry numbers to open directly and an
   independent reading.
1. **Titles before images.** Identify a case from the archive опис,
   catalog titles and finding aids (`source-scout`, typed text; the limits
   are in the agent's description; give a file path in the brief). Do not
   open a film just to learn which regiment or parish it is.
2. **Map before reading.** In a large unindexed case, find the section
   first: cover pages, the summary table of sotnias or parishes, and the
   order of sections in the same series for a neighbouring year. Read
   headings only.
3. **Names before details.** On the pages that matter, the first pass
   takes name and surname per line (plus estate or «вдова»). No numeric
   columns, no household detail.
4. **Second reading of target lines only**, not of the whole page.
5. **Disagreements in one list.** Collect the words two readers read
   differently and ask the person at the end of the step, only about those that
   decide a person, a date or a kinship link; the rest keep their «(?)». Do not
   stop for the answer: search on with both variants, and say so. Stop only when
   the next step is long (more than 30 images) and depends on the answer.
6. **Full transcription only of the households found.**
7. **Continuous reading of running text** (deeds, court records, whole
   villages «на всяк випадок») is the last resort and needs approval.

**Say the size before spending it.** Count it with
`python3 "${CLAUDE_PLUGIN_ROOT}/skills/scan-transcribe/scripts/readlog.py" plan --from <a> --to <b>`.
Before any run of more than 30 images (one agent or several), tell the person: how many images, which step of the
ladder, what it can answer, and what the cheaper alternative is; then wait
for a yes. A «так, починай» for a plan covers the steps named in it, not
follow-up ranges the agents discover later. When a run ends without an
answer, report it and propose the next step; do not chain a new range
automatically.

Use `scan-transcribe`. Open the scan for every record a conclusion rests
on, through a `scan-reader`. Long ranges are read as **sequential
blocks**, one `scan-reader` at a time in the background and a new one for
each block — never several agents in the same browser. Copy the DGS, image
number and entry number from the reader's report — never from memory or an
older note; earlier notes have contained wrong image numbers.

**Block size:** the limits are in the description of the `scan-reader` agent.

**The reader's brief:**
- source (archive ref and kind of document), DGS, image range of this block;
- kind of reading: mapping, surname pass or full transcription;
- surnames with variants;
- people to notice, from the case note: godparents, in-laws, neighbours;
- notes file path: a new file per block in a scratch or working folder
  (the session's scratchpad where there is one), not among the case notes.

**Between blocks** write the person one line: what was read, what was found,
what comes next. They can stop or redirect the search there. The next block
**within the approved range** starts without a new question; going outside
that range needs a yes.

**A reader that came back early** (its report has «Лишилося», or it hit its
turn limit and there is no report): read its notes file, then start a
**new** `scan-reader` from the first image that has no row there (or whose
row says «not read»), with a new notes file, up to a full block. Do not
resume the old agent — its context is already full — and do not read the
rest yourself. Images only partly legible go to «Що лишилося» for a re-read.

**An `index-searcher` or `source-scout` that came back early** («Не
виконано», «Лишилося», or no report): start a **new** agent with only what is
left, and a new file. Take what is left from the report; if there is none,
read the file as «Agent files stay out of your context» says. Within the
approved plan this needs no
new question.

**Two exceptions, for every agent** (`evidence-verifier` too). Do not start
another one now, it would fail the same way:
- **The browser was the reason** (screenshots hang, the extension is
  disconnected), or a reader read no new image. Ask the person to restore the
  Chrome window and keep the screen on, and start the new agent only after
  their answer.
- **The site limited requests** (429, results stopped loading). Tell the
  person, and continue later or list what is left in «Що лишилося».

**When to stop or change route.**
- **Read an approved range to its end.** Its blocks are one check, however
  many agents read them: the record may stand in the last block, and a half-read
  book answers nothing. Break off early only when a block shows that the range
  itself is wrong (another parish, other years, another part of the book) or
  the record is found.
- **Two whole checks without a new lead → change the route.** A check is a
  finished range, a register, or one set of queries with all its spellings. When
  two of them on the same hypothesis brought neither the record nor a new clue,
  do not start a third of the same kind: question the assumption instead (name
  form, years, parish, whether the index is complete) or take another source. A
  new agent or a new chat does not reset the count.
- **An empty search is first a question about the search.** Before «не
  знайдено», run the same query or filter for a record you know is there
  (a relative already found in that book, a common surname of the village).
  If the known record does not come up either, the filter is broken or the
  source does not cover the place: say that, not «не знайдено».
- **The record is not in the expected parish.** Go through
  `references/missing-record.md`: the second copy, other churches, the bride's
  parish, late and restored registrations, each step with its ground.
- **A postponed direction keeps its reason and its way back.** In «Відкладені
  напрями» of the note write why it was put off (no lead, too large, no
  access, the person's decision) and what would reopen it (a date, a parish
  name, a new copy). A namesake in a far parish or country without any link is
  put off, not read.
- **Before finishing, ask: which essential check could still be done now?**
  Go through the open questions, the source map, the search log (`searchlog.py
  summary`) and the postponed directions.
  If there is one within the approved plan, do it; if it needs a yes, propose
  it with its size; if there is none, say so. Something not opened yet is
  «не відкривали», never «не знайдено».

## 4. Verify what carries weight
Verify before:
- a claim goes into the tree or a report **as a fact**, or is called
  «підтверджено»;
- a whole branch, a paid archive request or a run of more than 30 images is
  built on one reading;
- the person asks how sure it is and wants it firmer.

Everything else stays «ймовірно» and goes on. Collect the entries to verify and
give them to one run, instead of a run after every find.

To verify, run the `evidence-verifier` agent (if the named agent is not
available, start a general-purpose agent with the instructions from the
plugin's `agents/evidence-verifier.md`). **Start it on the second-reader
model from `scan-transcribe/references/model-choice.md`, passed
explicitly — a model different from the one that made the first reading**
(check the ledger's `read_model`). Never let it inherit this
conversation's model by default. Verification is separate runs, one mode each:

1. **`blind-read`.** Give it only: the mode, the **scan** link
   (`…/ark:/61903/3:1:…`), the film-viewer link
   (`/search/film/<DGS>?i=<n-1>`) or the path of the **saved image** (a page
   from Wikimedia Commons, a scan of a family paper, a tile; its file name must
   not hold a reading), the entry number, which fields to read,
   the model you started it with and a notes-file path. Never a `1:1:`
   index link — the index page shows a reading, so the check stops being
   blind — and never the earlier reading, the claim, the expected answer
   or the «people to notice» list of the reader's brief. Ask it also to confirm that DGS, image and entry number match.
   Give it the target lines only (the entries the claim rests on, plus
   «are there other surnames beginning with the same letter on this
   page»), not the whole page or range. Run it in the background when the
   person is waiting, and say roughly how long it takes (about 2–3 minutes
   per scan).
2. **Compare with the script, not by eye:**
   `python3 "${CLAUDE_PLUGIN_ROOT}/skills/scan-transcribe/scripts/compare_readings.py" <first notes> <second notes> --out <case>-звірка-E007.json`.
   It folds ѣ/е, і/и, final ъ, case, age units, abbreviations and word order,
   and lists the fields that really differ.
3. **`review`** (optional, for chains of reasoning and tree proposals): a
   new run with the ledger rows (`ledger.py export-md`) and the comparison
   output, pasted into the brief as text: the verifier does not open xlsx
   files. It may see the claims, so it never counts as a blind reading.
4. **`disagreement`** — when the two readings differ in a field that decides a
   person, a date or a kinship link: give it the scan, the field and both
   readings, without saying whose they are or which one would suit the family.
   Show its answer to the person together with the crop.
5. **`identity`** — before a kinship claim is confirmed, and whenever a
   namesake is possible: give it the transcription, what is already known of the
   person with sources, and the known namesakes. Its table goes into the
   ledger as `identity`, `kinship` and `candidates`.

- No disagreement in the decisive fields → the **reading** is confirmed. A
  kinship claim also needs its identity and kinship ratings, the other
  candidates and the origin (`evidence-ledger`, «Three ratings»). Then the
  ledger can record `confirmed` with `checked_by: evidence-verifier`, `checked_model: <the
  model you passed>` and `compare_file: <the .json>`; the ledger refuses it
  when both models are the same or the comparison shows a disagreement.
- Agreement, but both readings by the same model (no other model could be
  started) → `probable`, with `checked_by` «друге читання: <модель>, не
  незалежне»; then ask the person (see below).
- Disagreement → keep `probable` or `hypothesis`; the word goes to the list
  for the person (step 3, «Disagreements in one list»).
- Verifier saw the index or the earlier reading → its check is not blind;
  the claim stays `probable`.
- Verifier could not run (no browser, agent tool unavailable, the person
  stopped it) → say so in the report; those claims stay `probable` at most.

**Asking the person** to settle a same-model agreement. Ask only about the
records the conclusion rests on, and never ask them to read old handwriting
from nothing. Show the entry as «Showing an entry» says, with the decisive
words line by line, in the spelling of the record, with unsure words marked
(?). Ask whether each line matches; where two readings differ, show both and
ask which one fits, or neither. The person answers in their own language
and never has to type Cyrillic. A clear yes → `confirmed`, `checked_kind`
`людина`, `checked_by` «людина, звірено транскрипцію з фрагментом» and
`fragment` = the path of the crop shown (`ledger.py set … --checked-kind
людина --fragment <path>`; if the person checked without a crop, e.g. on
paper in the archive, `--no-fragment "<how they checked>"`). Anything else
(«не видно», «не знаю», or they put it off) leaves the record `probable`
and in «Що лишилося»; the search goes on.

## 5. Reason and grade
Apply `references/reasoning-patterns.md`. Record each claim in the ledger
with `evidence-ledger` (`ledger.py`, an xlsx file). Use only the four
levels: підтверджено / ймовірно / гіпотеза / не знайдено. Records that cannot
both be true are `гіпотеза` with both readings (a small difference in age or
spelling is not such a case: `evidence-ledger`, «When records do not agree»);
index-only claims are at most `ймовірно`. For each claim give the origin of the
information (оригінал, копія, витяг, індекс, знає родина, спогад, слова у справі,
чуже дерево, звіт; висновок for a row drawn from others), one «Акт» label for every copy of
one act, and «Спирається на» for a conclusion drawn from other rows.

When a finding turns out wrong, correct the row (`ledger.py update … --reason`)
and go through `ledger.py affected`: every conclusion that rested on it is
changed or closed with `review`, and the note gets a «Виправлення» entry. Tell
the person which people in the tree are concerned.

**Every find leaves its document.** Write the link to the original and the
archive number, save the crop, and note how the original can be had (downloaded,
only seen on the site, ordered): in the ledger row and in the sheet «Документи»
of the report workbook (`family-report`, command `documents`). Photos, signatures
and papers about a person's life go there too, not only proofs of kinship.

## 6. Report and save
- Answer the question first, with the level, then the evidence table
  (`ledger.py export-md`), what was verified and by whom, rejected
  candidates, anomalies, and what is left (online vs. archive).
- Save a case note in the format of `references/case-notes-format.md` (its first
  line after the title is the state of the work in one word), plus the ledger xlsx. Write a
  project document once per finished step, not after every agent report:
  each rewrite re-sends the whole document. Interim progress goes into the
  conversation and the agents' note files.
- When the step is written down and saved (committed, if the project is a
  git repository), suggest going on in a fresh conversation (in Claude Code
  `/clear`, in the Claude app a new chat in the same project): the state is
  in the note, and an empty context makes the next step cheaper. Say this
  once per step; it is a suggestion, not a requirement.
- If readings that carry weight (step 4) were not verified, offer the check
  with the number of records ("Запустити сліпу перевірку 4 записів?") next to
  the next search, and say which of the two you would do first and why: the
  check, when a whole branch hangs on it; otherwise the search.
- **«Чи можна вносити в дерево?»** Answer in this order: what may go in now and
  with which mark; that you add it only after their yes; and, **first among the
  next steps**, the blind check of the entries the link rests on, by number —
  a tree is where a wrong reading does lasting harm. A search for a better
  record comes after it.
- When a branch or a case has reached a stage worth showing to the family,
  offer the `family-report` skill (PDF, large tree, HTML from the ledger, and
  a GEDCOM file for a genealogy program).
- Offer, do not perform: tree changes (`familysearch-tree-sync`, needs
  approval and only for verified or clearly labelled claims) and **one** archive
  request at the end for every case that is not online (`archive-request`), not
  one after each find.

## Guardrails
- No speculation presented as fact; hypotheses are labelled.
- Living people are not researched or published without the person's
  explicit wish; do not put them in shared trees.
- Do not reproduce copyrighted publications; cite and summarise.

## Definition of done (a full case, before the final message)
A quick question needs none of this. For a full case run the ledger check first:
`python3 "${CLAUDE_PLUGIN_ROOT}/skills/evidence-ledger/scripts/ledger.py" done <ledger.xlsx>`.
It lists every «підтверджено» without an independent check, every «не
знайдено» without the place searched and every hypothesis in the tree
without its mark (exit code 1 while anything is open). Fix those rows or
name them in the report as open; then go through the rest of the list:
- [ ] Every claim in the answer has a ledger row with one of the four levels.
- [ ] Every `підтверджено` was re-read blind by a different model than the
      first, compared with the scan by the person, known to the family at
      first hand («знає родина»), or drawn from confirmed rows; nothing was
      upgraded on a single reading or on two readings by the same model.
- [ ] Probable finds are in the answer with their level, not held back.
- [ ] Families reconstructed from 10+ index records went through
      `families.py`.
- [ ] Every scan citation (DGS, image, entry) was copied from the viewer in
      this session by an agent or checked by the verifier.
- [ ] Searching, reading, verifying and cropping fragments were done by
      agents; the main session used the browser only for approved tree
      changes and for looking at a place together with the person.
- [ ] Only your own browser tabs were closed; no two agents shared the
      browser.
- [ ] Every confirmed kinship link has its identity and kinship ratings and
      the other candidates; `ledger.py affected` is empty.
- [ ] "Not found" statements name where it was searched and whether that
      source is complete (coverage), and an empty search was tried on a known
      record; `searchlog.py summary` reports no rows without their limits.
- [ ] Postponed directions have a reason and a condition of return; the
      question «which essential check could still be done now?» was asked.
- [ ] Case note and ledger xlsx saved; tree untouched unless approved.
- [ ] Steps that could not be done are listed in the report.
