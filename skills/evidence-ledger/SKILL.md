---
name: evidence-ledger
description: "This skill should be used whenever a genealogical finding is recorded, graded or reviewed: deciding whether a parent–child link is confirmed, probable or a hypothesis, keeping a colour-coded evidence table, or checking what a family-tree claim rests on. Trigger on \"наскільки це певно\", \"це доведено?\", \"рівень достовірності\", \"запиши знахідку\", \"таблиця доказів\", \"реєстр доказів\", \"на чому це тримається\", \"evidence\", \"confidence level\", \"is this proven\".\n"
metadata:
  version: "0.13.0"
---

# Evidence ledger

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


Every claim about a person ("X is the son of Y", "born ~1821", "died
before 1920") is one row with its source, who read it, who checked it, and
a confidence level. The ledger is what lets a human audit the agent's work.
The report of a full case ships with a ledger file — a markdown table alone is
not enough. A quick answer needs a row only when it found something new.

## The four levels — no others

| Level | Colour | Use when |
|---|---|---|
| `confirmed` · підтверджено | green E2EFDA | Read on the original scan **and** independently re-read: blind, by a different model than the first (evidence-verifier agent), or the person compared the transcription with the scan and agreed. Without a scan: «знає родина» and a conclusion from confirmed rows (below) |
| `probable` · ймовірно | blue DDEBF7 | Scan read by one reader, or twice by the same model; or a key word is uncertain (?); or identity rests on several independent indirect matches; or **index only** (ceiling for index-only claims) |
| `hypothesis` · гіпотеза | yellow FFF2CC | Inference by elimination or from a single match; **records that cannot both be true** (state both in the reasoning) |
| `not_found` · не знайдено | red F4CCCC | Searched and not found — state where, whether that source is complete, and the control search, as in the search log |

**«Ймовірно» is where most finds live, and that is fine.** It takes a claim and
a source, goes into the report, the GEDCOM file and, with its level written,
into the tree. Write the row as soon as something is found and search on from
it; the checks below are for the rows that carry weight (`rodovid-case`,
step 4).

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
оригінал / копія / витяг / індекс / знає родина / спогад: бачив сам / спогад:
переповідає / спогад: невідомо / слова у справі / чуже дерево / звіт, or висновок for a row that
we draw from other rows (it needs `based_on`; no record says it, so do not call
it «оригінал»). It caps the level: an index, a memoir
or a report gives at most `probable`, somebody's tree only a `hypothesis`.
- **витяг** — an official certificate or extract of a ЗАГС or an archive
  (свідоцтво, архівна довідка). It has no cap. A «Справка» that a relative or
  a researcher wrote is `звіт`.
- **слова у справі** — what a person **said** inside an official file: a
  questionnaire, an autobiography, an interrogation protocol, a witness's
  statement, an appeal. The scan proves that it was said, not that it is true.
  In `source` name the leaf; in `reasoning` say who speaks, in which role
  (accused, witness, applicant, the investigator's summary), on which date, and
  whether it is a statement, a testimony or a decision. What a person tells of
  their own parents, spouse, children, brothers and sisters is first-hand and
  may be `confirmed` like any original. What they tell of property, politics
  or other families, what a witness or an investigator tells about them, and
  anything said under arrest that it paid to hide or to lessen (land, hired
  workers, relatives abroad or under arrest) is at most `probable` until an
  independent record agrees: the script does not enforce this, you do. The
  cover, a verdict and a certificate in the same file are `оригінал`.
- **знає родина** — the teller knew both people personally: their parents,
  grandparents, brothers, children. The link is `confirmed` without a scan;
  `source` says who tells it, `reasoning` how they know («жив з ними до
  1980 року»). One row is one link, without a date: dates and places from the
  same person are separate rows, at most `probable`. What the teller only
  heard, and anything read in a memoir, is «спогад», however close the family.
- **висновок** — `confirmed` when at least two rows in `based_on` are
  confirmed themselves and it is certain that they speak of the same person
  (`identity`). An elimination stays a `hypothesis` whatever it rests on.
For a memoir say whether the author saw the event or retells it: a clearly
read retelling is a well-read retelling, not a proven fact.

**When records do not agree.** Ages, spellings and estates wander from record to
record. A difference that one person's life or one clerk's habit explains — an
age off by up to about 5 years (more in old age and in death entries), another
month beside the same day and year, a church and an everyday form of a name, козак in one book and міщанин in a later one —
is written into the reasoning and does not lower the level. A contradiction is
two records that cannot both be true of one person: two fathers, two dates of
death, a child born to a dead mother. Then the **disputed fact** is a
`hypothesis` with both readings; the other facts and links of that person keep
their levels, unless the contradiction shows that two people were mixed up.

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
- `confirmed` without a scan: «знає родина» only for a family link, with
  `source` and `reasoning` and without a date; «висновок» only when at least
  two rows of `based_on` are confirmed and pass the gate themselves;
- a new `not_found` names its control in the reasoning: «контроль: …» (a known
  record that the same search finds), «суцільне читання: …», «coverage: …» or
  the row of the search log («журнал № 3»). Without a control it is «не
  бачили» in the log (`source-map-ua`), not a ledger row;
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
