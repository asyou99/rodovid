---
name: evidence-ledger
description: "This skill should be used whenever a genealogical finding is recorded, graded or reviewed: deciding whether a parent–child link is confirmed, probable or a hypothesis, keeping a colour-coded evidence table, or checking what a family-tree claim rests on. Trigger on \"наскільки це певно\", \"це доведено?\", \"рівень достовірності\", \"запиши знахідку\", \"таблиця доказів\", \"реєстр доказів\", \"на чому це тримається\", \"evidence\", \"confidence level\", \"is this proven\".\n"
metadata:
  version: "0.10.0"
---

# Evidence ledger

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


Every claim about a person ("X is the son of Y", "born ~1821", "died
before 1920") is one row with its source, who read it, who checked it, and
a confidence level. The ledger is what lets a human audit the agent's work.
Every research report ships with a ledger file — a markdown table alone is
not enough.

## The four levels — no others

| Level | Colour | Use when |
|---|---|---|
| `confirmed` · підтверджено | green E2EFDA | Read on the original scan **and** independently re-read: blind, by a different model than the first (evidence-verifier agent), or the person compared the transcription with the scan and agreed |
| `probable` · ймовірно | blue DDEBF7 | Scan read by one reader, or twice by the same model; or a key word is uncertain (?); or identity rests on several independent indirect matches; or **index only** (ceiling for index-only claims) |
| `hypothesis` · гіпотеза | yellow FFF2CC | Inference by elimination or from a single match; **records that contradict each other** (state both in the reasoning) |
| `not_found` · не знайдено | red F4CCCC | Searched and not found — state where, and whether that source is complete |

Do not invent other labels ("доведено", "невідомо", "суперечить",
"не підтверджено"). "доведено" is read as `confirmed` and must pass the
same gate; contradictions are `hypothesis` with both readings in the
reasoning; an unknown with no record is `not_found` with the list of places
searched.

A claim read on a scan by one agent stays `probable` until the verifier
re-reads it blind on a different model, or the person compares the
transcription of the decisive words with the scan and agrees. When the
verifier ran on the same model as the first reader and agreed, the claim
stays `probable` with `checked_by` «друге читання: <модель>, не незалежне» (name
the model that read; the script recognises «не незалежне»). If the verifier
cannot run in this session, say so in the report and leave the claim at
`probable` — never upgrade on a single reading, however clear the scan looks.

## Three ratings: reading, identity, kinship

A record can be read perfectly and still be about a namesake; a record
about the right man may not say who his father was. So rate three things
separately, with the same words (підтверджено / ймовірно / гіпотеза, or «не
стосується»):

| Column | Question | «Підтверджено» when |
|---|---|---|
| «Прочитання» (`reading`) | Are these the words on the scan? | the gate below passes: a blind second reading by another model, or the person with the crop. The script fills it in itself |
| «Тотожність» (`identity`) | Is this record about this very person? | name, patronymic, place, time and at least one relative or the estate fit, nothing contradicts, and namesakes were looked for |
| «Спорідненість» (`kinship`) | Does the record prove this family link? | the record itself states it («сынъ его», parents' column), not by elimination or a shared household |

- **The level is never higher than the weakest of the three.** «Прочитання:
  підтверджено, тотожність: ймовірно» → the claim is `probable`.
- **A kinship claim becomes `confirmed` only with** identity and kinship
  rated «підтверджено», the reasoning written, the origin given, and
  «Інші кандидати» (`candidates`) filled in: who else it could be and why it
  is not them, or where namesakes were looked for («у парафії 1860–1890
  іншого Тихона Николаєва немає: індекс повний»). A bare «немає» is refused.
- The script recognises a kinship claim by its words (син, дочка, дружина,
  батько…). When the word is not about kinship («син козака»), set
  `--kinship "не стосується"`.
- For a doubtful identity run the `evidence-verifier` in `identity` mode.

**Where the information comes from** («Походження відомостей», `origin`):
оригінал / копія / індекс / спогад: бачив сам / спогад: переповідає /
спогад: невідомо / чуже дерево / звіт, or висновок for a row that we draw from
other rows (it needs `based_on`; no record says it, so do not call it
«оригінал»). It caps the level: an index, a memoir
or a report gives at most `probable`, somebody's tree only a `hypothesis`.
For a memoir say whether the author saw the event or retells it: a clearly
read retelling is a well-read retelling, not a proven fact.

A DNA match is evidence of a common ancestor, never of who that ancestor was:
how to record one and what it can and cannot decide is in
`references/dna.md`.

**One act is one piece of evidence.** The church book, the consistory copy,
the index row and an extract of the same marriage get the same label in
«Акт» (`act`, e.g. «шлюб 1888, Вибли, № 5»). Write the rows a conclusion is
drawn from into «Спирається на» (`based_on`, e.g. «E003, E007»); `summary`
counts how many separate acts stand behind it.

## Corrections: the old value is kept

Changing the person, claim, event, date, place or transcription of a row is
a correction. `update` then needs `--reason`, writes the old value, the new
one and the reason to the sheet «Виправлення», takes «підтверджено» off and
clears the ratings (after a new transcription also the check) made for the
old text. To confirm the new claim, give the new ratings and
`--level confirmed` in the same command. `--wording-only` is for our own
spelling or wording, when the meaning is the same: the level stays.

Then look at what rested on it: `affected` lists the conclusions that wait
for a review, through any number of steps («Спирається на»), and `affected
--id E007` everything that rests on one row. Change such a row with `update`,
or close it with `review --reason "<what was checked and why it holds>"`.
`done` stays open while any waits. Never silently rewrite a finding and
never delete a row that turned out wrong: lower its level and say why.

## Using the script

The script is `${CLAUDE_SKILL_DIR}/scripts/ledger.py` (next to this file).
If that path does not exist (some hosts do not fill in the placeholder),
look for the script in plugin folders only:
`find "$HOME/.claude/plugins" /mnt /sessions -maxdepth 8 -path "*/skills/evidence-ledger/scripts/ledger.py" 2>/dev/null | head -1`
— never search the whole disk.

```
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" init  <case>-докази.xlsx
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" add   <file> --from claims.json        # list of claims
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" set   <file> --id E007 --level confirmed --checked-by "evidence-verifier" \
                        --read-model <first reader's model> --checked-model <verifier's model> \
                        --compare-file <case>-звірка-E007.json
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" update <file> --id E007 --tree "так, <person ID>"   # any field: --link, --image, …
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" update <file> --id E007 --claim "син Петра" --reason "по батькові прочитано інакше"
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" update <file> --id E007 --level confirmed --identity підтверджено --kinship підтверджено \
                        --candidates "<who else, why not>" --origin оригінал --reasoning "<chain>"
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" affected <file>                          # conclusions to review after corrections
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" review <file> --id E020 --reason "<why it still holds>"
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" summary <file>                           # what still waits for the verifier
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" export-md <file>                         # table for the case note
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" check <file>                             # the gate over every row
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" repaint <file>                           # colours of the levels and the legend
python3 "${CLAUDE_SKILL_DIR}/scripts/ledger.py" done <file>                              # Definition of done: what is open
```

Claim fields: person, claim, event, date, place, source (archive +
ф.-оп.-спр. + book), image, link, transcript (verbatim, the record's own
letters — `scan-transcribe/references/schema.md`, «Spelling»), level,
reasoning, read_by, read_model, checked_by, checked_model, checked_kind
(агент / людина / друковане видання), compare_file (the comparison of the
two readings, `scan-transcribe/scripts/compare_readings.py --out`), fragment
(the saved crop of the scan the person compared the transcription with),
tree, and since 0.9.0 reading, identity, kinship, candidates, origin, act,
based_on (above). `read_model` and
`checked_model` are the models you passed when starting the readers — not
what an agent says about itself.

The script enforces the gate and refuses the whole batch when any claim
breaks it:
- `confirmed` needs a scan (an image number, or a FamilySearch `3:1:`
  link — a `1:1:` index link is not a scan, and with it `image` must be a
  real image number, not «індекс»), `read_by`, and `checked_by` different
  from `read_by` that does not say the check was not blind or «не
  незалежне» (both readings by the same model);
- a check by an agent needs `read_model` and `checked_model`, and they must
  be different models, and a `compare_file` without disagreements,
  «(?)» or fields read by only one reader; a check by the person or a
  printed edition (`checked_kind`) needs no model and no comparison file;
  a check by the person needs `fragment` (or `--no-fragment "<reason>"`,
  kept in the row and listed by `summary` and `done`). The person is never
  asked to read old handwriting from nothing: show the crop with the
  transcription line by line and ask whether each line matches — yes or no;
- unknown level names and unknown claim fields are rejected (nothing is
  added, so a typo cannot drop data);
- the same person + claim + link as an existing row is refused: change the
  row with `update` instead (`--allow-duplicates` only for a real second
  record);
- every non-confirmed claim needs a source;
- the ratings, the origin and the candidates allow the level («Three
  ratings» above).

Use `update` whenever a row changes: the scan was opened (`--link`,
`--image`), the claim went into the tree (`--tree`), the reasoning grew.
The row goes through the gate again; never edit levels by hand in Excel.

`done` is run before every final report (`rodovid-case`, Definition of
done): it prints the open items and exits with 1 while any remain.

`check` runs the gate over every row — after the person edited the xlsx
by hand, or on a ledger from an older version: a row set to «підтверджено»
in Excel is not trusted until `check` passes it (exit code 1 otherwise).
A row confirmed before 0.9.0 has no identity or kinship rating: its level is
not changed, but `check` and `done` name it until it is rated. Rate such rows
when the case is next worked on, starting with the links in the tree.
Files from older versions open as they are; the new columns are added on
the first write, and columns are found by their header, not position. The
level is always read from the text of «Рівень», never from the colour; on
the first write an older file is repainted (probable blue, hypothesis
yellow) and its «Легенда» sheet updated, so yellow never means two levels in
one file. `repaint` does the same without changing anything else.

`summary` lists claims waiting for the verifier, claims waiting for the
person (both readings by the same model, marked «не незалежне»),
hypotheses already in the tree, probable claims with no link, and «лише індекс» claims whose scan has
not been opened yet, claims read well but with identity or kinship still
open, and conclusions whose rows come from fewer acts than it seems. Put the `export-md` table into the
case note and attach or save the xlsx next to it.

## Writing reasoning

State the chain, not the conclusion: "Діомид Прокофьев Шульга —
поручитель на шлюбі Тихона 1888 (скан, зн. 293) і на шлюбі Анни
Николаевни 1895 → Діомид, ймовірно, дядько обох → батько Тихона —
Николай Прокофьевич (єдиний вибельський Николай потрібного віку)". Name
what would confirm or refute it (a family list, a confession register).
