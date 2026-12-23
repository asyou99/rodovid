---
name: source-map-ua
description: "This skill should be used when planning where to look for an ancestor in Ukrainian (Russian Empire / Hetmanate era) records: which archive, fond, опис and справа, which years survive, what is digitized on FamilySearch, in the oblast archive that holds the place's records (e.g. ДАПО for Poltava, ДАСО or ДАХО for the old Kharkiv governorate, ДАЧО for Chernihiv, ДАКО for Kyiv) or in ЦДІАК, and what can only be ordered; also for 20th-century sources: repression case files, dekulakization, Soviet ЗАГС, ostarbeiter and filtration files. Trigger on \"де шукати\", \"які джерела є\", \"карта джерел\", \"що є онлайн\", \"чи збереглися метрики\", \"ревізька казка\", \"сповідний розпис\", \"Румянцевський опис\", \"DGS\", \"каталог FamilySearch\", \"обласний архів\", \"ДАПО\", \"ДАЧО\", \"ДАКО\", \"ЦДІАК\", \"репресований\", \"розкуркулили\", \"спецпоселенці\", \"ЗАГС\", \"остарбайтер\", \"фільтраційна справа\", \"where are the records for\".\n"
metadata:
  version: "0.13.0"
---

# Source map for Ukrainian genealogy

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


Produce a **source map**: a table of every record series that could answer
the research question for a place and period, with its status. Do this
before reading scans, and update it as reading progresses.

## Steps

1. Pin down place and jurisdiction for the period in question: village →
   parish church → district (повіт/сотня/полк) → governorate. Note **former
   names of the place** (search under each) and administrative changes (e.g. Kotelva: Okhtyrka povit of the Kharkiv
   governorate until the 1920s, now Poltava oblast — its metric books are
   split by years between ЦДІАК, ДАХО, ДАСО and ДАПО; Borzna sotnia of Nizhyn regiment → Borzna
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
   repression and dekulakization files, filtration files, military). For a
   family after 1917 also `references/soviet-village.md` (household books of
   the village council, work and award papers, a child under the mother's
   surname).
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
   - **machine-read banks and volunteer tables**, before a new reading of
     many pages: is the book's text searchable already («Machine-read banks,
     volunteer tables and connectors»)? Conditions and paid searches first go
     to the person;
   - newspapers for the 20th century («Old newspapers»);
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
   a–b)`, `не відкривали`, `онлайн, потрібен вхід чи оплата` (the exact address
   is known, only the person can open it), `онлайн немає → запит`, `не
   збереглося` — the script refuses any other. If that path does not exist (some hosts do
   not fill in the placeholder), look for the script in plugin folders
   only:
   `find "$HOME/.claude/plugins" /mnt /sessions -maxdepth 8 -path "*/skills/source-map-ua/scripts/sourcemap.py" 2>/dev/null | head -1`.
   `export-md` gives the table
   | Record | Years | Archive ref (ф.-оп.-спр.) | Online (DGS / URL) | Covers our place? | Status | Checked |
5. **Log every search** on the sheet «Журнал пошуків» of the same workbook,
   whether it found anything or not:

   ```
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" add  <map.xlsx> --json '{"goal": "…", "source": "…", "query": "…", "filters": "…", "roles": "…", "reviewed": "14 із 14 рядків", "control": "знайдено: …", "limits": "…", "place_covered": "так: …", "result": "не знайдено"}'
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" find <map.xlsx> --text Вербовий            # what was asked already
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" redo <map.xlsx> --text Вербовий --why "…"  # after a corrected name or place
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" update <map.xlsx> --id 14 --json '{"result": "не бачили"}' --why "…"  # a wrong row
   python3 "${CLAUDE_SKILL_DIR}/scripts/searchlog.py" summary <map.xlsx>
   ```

   Results: `знайдено` (with the link), `зачіпка` (a side lead: it also goes into
   «Побічні зачіпки» of the note and waits for the main line), `не знайдено`, `не бачили`,
   `не вдалося` (error, limit, no access, unreadable page). «не знайдено» is
   accepted, here and in the ledger, only with the filters, the roles covered, how many results were
   looked through, what the search does not cover, and a control: a search that
   found a known record, or for pages read one after another «суцільне
   читання: …» with what shows that none was skipped (the entry numbers).
   It also needs `place_covered`: does this source hold the village at all?
   «так: 214 рядків із Котельви» says what shows it, «не за місцем» is for a
   source not arranged by place. A collection without the village has not
   answered: that is «не бачили», with the gap in `limits`.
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
  tables, Full-Text and Images, other people's trees as leads) read
  `references/familysearch-techniques.md`.
- `references/example-borzna-vybli.md` shows a finished map for two
  Chernihiv places; reuse its facts only when the place matches. Fond
  numbers, URLs and catalog names in it and in the Poltava and ДАЧО
  sections of `references/archives.md` are specific to those regions: for
  any other region, find the oblast archive's own fonds and catalogs.
