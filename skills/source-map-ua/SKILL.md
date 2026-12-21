---
name: source-map-ua
description: "This skill should be used when planning where to look for an ancestor in Ukrainian (Russian Empire / Hetmanate era) records: which archive, fond, опис and справа, which years survive, what is digitized on FamilySearch, in the oblast archive that holds the place's records (e.g. ДАПО for Poltava, ДАСО or ДАХО for the old Kharkiv governorate, ДАЧО for Chernihiv, ДАКО for Kyiv) or in ЦДІАК, and what can only be ordered; also for 20th-century sources: repression case files, dekulakization, Soviet ЗАГС, ostarbeiter and filtration files. Trigger on \"де шукати\", \"які джерела є\", \"карта джерел\", \"що є онлайн\", \"чи збереглися метрики\", \"ревізька казка\", \"сповідний розпис\", \"Румянцевський опис\", \"DGS\", \"каталог FamilySearch\", \"обласний архів\", \"ДАПО\", \"ДАЧО\", \"ДАКО\", \"ЦДІАК\", \"репресований\", \"розкуркулили\", \"спецпоселенці\", \"ЗАГС\", \"остарбайтер\", \"фільтраційна справа\", \"where are the records for\".\n"
metadata:
  version: "0.10.0"
---

# Source map for Ukrainian genealogy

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


Produce a **source map**: a table of every record series that could answer
the research question for a place and period, with its status. Do this
before reading scans, and update it as reading progresses.

## Steps

1. Pin down place and jurisdiction for the period in question: village →
   parish church → district (повіт/сотня/полк) → governorate. Note renames
   and administrative changes (e.g. Kotelva: Okhtyrka povit of the Kharkiv
   governorate until the 1920s, now Poltava oblast — the metric books found
   so far are in ЦДІАК and ДАСО, not ДАПО; Borzna sotnia of Nizhyn regiment → Borzna
   povit of Chernihiv governorate). For the 20th century add raion and
   okruha for each year: they changed in 1923, 1930 and 1932. Parish
   matters more than village: neighbouring hamlets were baptized in one
   church.
   A place that is not on the map or fits several villages:
   `references/places.md` (vanished khutirs, distorted names).
2. Ask the catalog of sources first (`references/sources.tsv`, a table with
   place, years, kind of record, address, date of the last check and what is
   known of it):

   ```
   python3 "${CLAUDE_SKILL_DIR}/scripts/sources.py" find --place Котельва --place "Харківська губернія" --years 1880-1900 --type метрики
   python3 "${CLAUDE_SKILL_DIR}/scripts/sources.py" find --place Лубни --to-map series.json   # rows for sourcemap.py add
   python3 "${CLAUDE_SKILL_DIR}/scripts/sources.py" types                                      # kinds of records it knows
   python3 "${CLAUDE_SKILL_DIR}/scripts/sources.py" check --older-than 180                     # rows to open again
   ```

   Name the village **and** the governorate or oblast it was in at that time:
   a source for a whole oblast does not list its villages.
   Class A is the record or the archive's own list, B an index or a database,
   C a help. «не відкрито» means that nobody has opened the page yet: open it
   before you rely on the row. The catalog is centred on the Poltava region
   and is a start, not a limit; the project's own additions go to a table with
   the same columns, passed with `--extra <file>`.
   Then list candidate record types for the period from
   `references/record-types.md` (metric books, confession registers,
   revisions, Rumyantsev Description, family lists, 1920 census, ЗАГС,
   repression and dekulakization files, filtration files, military).
3. For each, check where it is held and whether it is online, using
   `references/archives.md`, in its «Search order»:
   - FamilySearch catalog entries (item list → ф.-оп.-спр., years, DGS);
   - the state archive of the oblast that holds the place's records for
     that period (see «Oblast state archives» and the Poltava worked
     example in `references/archives.md`): its catalog of metric books
     and the volume of the consolidated catalog («Зведений каталог
     метричних книг») for that oblast — which years survive at all —, its
     описи and own scans, where they are online; where FamilySearch holds
     most of the archive's scans (ДАПО), reconcile the FamilySearch list
     of its cases with the archive's own описи case by case to find what
     is not on FamilySearch yet («What of ДАПО is not on FamilySearch
     yet»);
   - ЦДІАК archium search (18th-century Hetmanate and Sloboda Ukraine
     records);
   - the **inter-archive search portal** `searcharchives.net.ua` (finding aids
     of 13 archives, ДАПО and ЦДІАК among them; not ДАСО or ДАХО) by the
     village, its khutirs and the landowner or institution («Inter-archive
     search portal» in `references/archives.md`);
   - **Duck Inspector** by reference code, for every case not yet known
     to be online (batch API, «Duck Inspector» in `references/archives.md`);
   - **printed editions and forum transcriptions** of the same record
     («Printed editions and volunteer transcriptions»);
   - for 1917–1950s: the sections «Repressions», «Dekulakization»,
     «Soviet civil registry» and «Ostarbeiters» of `references/archives.md`;
   - archives of other regions (ДАЧО, ДАКО, ЦДІАЛ) last, only when the
     place lay there or the family moved there.
   Open the archive's own опис when a catalog title looks doubtful.
4. Keep the map as data, one row per series, in an xlsx file written by
   `${CLAUDE_SKILL_DIR}/scripts/sourcemap.py`:

   ```
   python3 "${CLAUDE_SKILL_DIR}/scripts/sourcemap.py" init   <case>-карта-джерел.xlsx
   python3 "${CLAUDE_SKILL_DIR}/scripts/sourcemap.py" add    <file> --from series.json
   python3 "${CLAUDE_SKILL_DIR}/scripts/sourcemap.py" update <file> --ref "679-1-10" --status "прочитано"
   python3 "${CLAUDE_SKILL_DIR}/scripts/sourcemap.py" summary <file> --older-than 30
   python3 "${CLAUDE_SKILL_DIR}/scripts/sourcemap.py" export-md <file>     # table for the case note
   python3 "${CLAUDE_SKILL_DIR}/scripts/sourcemap.py" reconcile fs-list.txt archive-list.txt --archive-name ДАПО --json-out new.json
   ```

   Row keys: record, years, archive, ref, online, our_place, status,
   fs_checked, duck_checked, archive_checked (dates of the three checks),
   note. Status values: `прочитано`, `переглянуто опис`, `частково (зн.
   a–b)`, `не відкривали`, `онлайн немає → запит`, `не збереглося` — the
   script refuses any other. If that path does not exist (some hosts do
   not fill in the placeholder), look for the script in plugin folders
   only:
   `find "$HOME/.claude/plugins" /mnt /sessions -maxdepth 8 -path "*/skills/source-map-ua/scripts/sourcemap.py" 2>/dev/null | head -1`.
   `export-md` gives the table
   | Record | Years | Archive ref (ф.-оп.-спр.) | Online (DGS / URL) | Covers our place? | Status | Checked |
5. **Log every search** on the sheet «Журнал пошуків» of the same workbook,
   whether it found anything or not:

   ```
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" add  <map.xlsx> --json '{"goal": "…", "source": "…", "query": "…", "filters": "…", "roles": "…", "reviewed": "14 із 14 рядків", "control": "знайдено: …", "limits": "…", "result": "не знайдено"}'
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" find <map.xlsx> --text Вербовий            # what was asked already
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" redo <map.xlsx> --text Вербовий --why "…"  # after a corrected name or place
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" summary <map.xlsx>
   ```

   Results: `знайдено` (with the link), `зачіпка`, `не знайдено`, `не бачили`,
   `не вдалося` (error, limit, no access, unreadable page). «не знайдено» is
   accepted only with the filters, the roles covered, how many results were
   looked through, what the search does not cover, and a control: a search that
   found a known record, or for pages read one after another «суцільне
   читання: …» with what shows that none was skipped (the entry numbers).
   A search or reading that was done and showed nothing, but has no control, is
   «не бачили», not «не вдалося»: usually one copied from an older note. Such a
   row keeps its own `date` (or «не записано») and says in `by` who did it.
   Look with `find` before you search: the same question is refused unless
   `--again` names what has changed.
6. Mark explicit gaps ("1843–1874 metric books not preserved") — these
   stop wasted searching and feed the archive request
   (`archive-request` skill).
7. Save the map into the case notes (`rodovid-case` skill) with the date
   it was checked. A series put off on purpose stays in the map with the
   reason and what would reopen it in `note` («Відкладені напрями» of the case
   note), so that it is not mistaken for one that was read.

## Rules

- Distinguish "not preserved" (catalog/опис says so), "not digitized"
  (exists, order it) and "not checked yet". Never collapse them.
- **An empty search result is checked before it is believed:** repeat the same
  search for a place or fond you know is there. If that is not found either,
  the search is at fault: log it as «не вдалося», not «не знайдено».
- When the record is not in the expected parish, follow the order in
  `${CLAUDE_PLUGIN_ROOT}/skills/rodovid-case/references/missing-record.md`.
- **«Онлайн немає → запит» only after three checks:** FamilySearch catalog,
  Duck Inspector, and the oblast archive's own scans (for ДАПО they are on
  FamilySearch plus its e-resource `e-resource.poltava.archives.gov.ua`; for ДАХО ф. 40 on
  archives.kh.gov.ua; for ДАЧО the cloud folder «оцифровані ДАЧО»). Write which of the three were checked and
  when: `sourcemap.py` accepts this status only with all three dates
  (`fs_checked`, `duck_checked`, `archive_checked`), and `summary` lists
  checks older than `--older-than` days. Before sending an archive request, re-run the check for every case
  in it — cases come online, and requests have carried cases that were
  already on FamilySearch.
- Record DGS numbers and image ranges for anything read, so readers can
  resume exactly where they stopped.
- Prefer the archive's own scans when FamilySearch images are damaged.
- For techniques on FamilySearch (index → scan, fast paging, catalog
  tables) read `references/familysearch-techniques.md`.
- `references/example-borzna-vybli.md` shows a finished map for two
  Chernihiv places; reuse its facts only when the place matches. Fond
  numbers, URLs and catalog names in it and in the Poltava and ДАЧО
  sections of `references/archives.md` are specific to those regions: for
  any other region, find the oblast archive's own fonds and catalogs.
