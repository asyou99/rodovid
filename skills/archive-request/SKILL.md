---
name: archive-request
description: "This skill should be used when the person wants a letter or request written to an archive: records needed for a family search are not online and must be requested from a Ukrainian archive (the state archive of the oblast that holds the place's records, e.g. ДАПО, ДАСО, ДАХО, ДАЧО, ДАКО; or ЦДІАК / ЦДІАЛ), or 20th-century records from ГДА СБУ, the Archive of National Memory, ДРАЦС or Arolsen — drafting a request (запит) for a genealogical search or for copies of specific cases. Not for finding out where records are or whether they are online: that is source-map-ua. Trigger on \"напиши запит до архіву\", \"замовити копію справи\", \"лист до обласного архіву\", \"лист до ДАПО\", \"запит до ЦДІАК\", \"запит до СБУ\", \"запит на справу репресованого\", \"замовити фільтраційну справу\", \"замовити довідку з ЗАГСу\", \"як замовити в архіві\", \"archive request\".\n"
metadata:
  version: "0.13.0"
---

# Archive request (запит до архіву)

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


Archives answer precise requests faster and cheaper. Build the request
from the source map and the ledger, not from scratch.

**One joint request, at the end.** Cases that are not online are collected in
the source map (status «онлайн немає → запит») while the research goes on, and
asked for together when the online sources are exhausted. Do not offer a request
after every find. Send one earlier only when the person asks, or when the next
step of the main line hangs on that one case.

## Gather first
- Which archive: the one that holds the cases (from the source map). For a
  thematic search, the state archive of the oblast that covers the place
  today or that holds the old governorate's records (check border
  changes: Kotelva's church records are split between ДАПО, ДАСО, ДАХО and
  ЦДІАК by years, see `archives.md`);
  ЦДІАК for 18th-century records, ЦДІАЛ for Galicia. Address the request
  to that archive, never to one by default. For 20th-century records see
  «20th-century requests» below.
- Exact cases if known: ф.-оп.-спр., years, арк. — take the list from the
  source map, not from memory:
  `python3 "${CLAUDE_PLUGIN_ROOT}/skills/source-map-ua/scripts/sourcemap.py" archive-request <case>-карта-джерел.xlsx --older-than 7`.
  It lists every case with the status «онлайн немає → запит» and the dates
  of its three checks, and exits with 1 when a check is older than the
  limit.
- Otherwise the question: person, estate, place (village, parish,
  povit, governorate as named then), years, record types wanted.
- What is already known and checked (so the archive does not repeat it).
- **Is each case really offline?** Just before the request is final, check
  every case in it again on FamilySearch, Duck Inspector and the archive's
  own scans (`source-map-ua`), and record the new dates (`sourcemap.py
  update <file> --ref … --fs-checked … --duck-checked … --archive-checked …`).
  Drafts have carried cases that were already
  online (ЦДІАК 51-3-2422) or covered another place (ДАЧО 132-2-264, 152-1-154
  — not Borzna). For a case online only in part (e.g. a revision with the
  town's section cut off), ask where the rest is kept instead of ordering
  the whole case.
- The applicant's details: name, contact, relationship to the person
  (for records under access restrictions), preferred delivery (scans).

## Two kinds of request
1. **Copies of identified cases** — list each case with sheets; ask for
   digital copies and the cost.
2. **Thematic genealogical search** — one person or family, a narrow
   period and place; list record types to search (метричні книги,
   сповідні розписи, ревізькі казки, посімейні/призовні списки,
   документи волосного правління) and the documents already found.

## Template (Ukrainian)

```
До Державного архіву <області>
<ПІБ заявника>, <адреса / e-mail, телефон>

ЗАЯВА (запит) про <виготовлення копій / тематичний генеалогічний пошук>

Прошу <виготовити цифрові копії / провести пошук> щодо <особи / родини>:
- <прізвище, ім'я, по батькові>, <стан: козак / селянин / міщанин>,
  <населений пункт, парафія>, <повіт, губернія>, <роки>.

Відомості, що вже встановлено: <коротко, з посиланнями на справи>.

Прошу перевірити:
1. <ф. __, оп. __, спр. __ (роки), арк. __> — <що шукати>;
2. <тип джерела, роки> — <що шукати>.

Прошу повідомити вартість і строки виконання. Копії прошу надіслати в
електронному вигляді на <e-mail>.

<дата>                                         <підпис>
```

Keep it to one page. Check the archive's current fee rules and form
(many archives have an online form or require a specific template) on
its website before sending; do not state fees from memory. Sending the
request is the person's action — draft only.

## 20th-century requests

Where to send what (details and sources in
`skills/source-map-ua/references/archives.md`, sections «Repressions»,
«Dekulakization», «Soviet civil registry», «Ostarbeiters»):
- **Repression case file** (arrest, exile, execution): first the
  Archive of National Memory's form, which sends one request to ГДА СБУ,
  ГДА МВС and up to three oblast archives; or a letter to the director
  of ГДА СБУ or of the SBU directorate's archive in the oblast of arrest.
  Give birth date and place, residence, date and body of arrest (ГПУ,
  НКВД), the case number if a database or book gave it, and attach a
  rehabilitation certificate if the family has one. Ask for copies of the
  whole case, or for the reading room (access is free, own photos
  allowed).
- **Dekulakization** (lists, protocols, «лишенці» files): the oblast
  archive that holds the raion's records for 1929–1933; name the village
  council and raion as they were then.
- **ЗАГС record**: under 75 years, the civil registry office (ДРАЦС) —
  only for the person or relatives with proof of the relationship, state
  fee; over 75 years, the oblast state archive — an archival certificate
  or a copy.
- **Filtration file**: the oblast archive of the place of return (for
  Poltava, ДАПО); check FamilySearch collection 5000364 first.
- **Forced labour in the Reich, DP**: Arolsen Archives' free online
  inquiry form; give every spelling of the name you know.
Requests to Russian archives about special settlers are out of reach for
now: say so, and plan from published books and databases instead.
