---
name: archive-request
description: "This skill should be used when records needed for a family search are not online and must be requested from a Ukrainian archive (the state archive of the oblast that holds the place's records, e.g. ДАПО, ДАСО, ДАХО, ДАЧО, ДАКО; or ЦДІАК / ЦДІАЛ), or 20th-century records from ГДА СБУ, the Archive of National Memory, ДРАЦС or Arolsen — drafting a request (запит) for a genealogical search or for copies of specific cases. Trigger on \"напиши запит до архіву\", \"замовити копію справи\", \"лист до обласного архіву\", \"лист до ДАПО\", \"запит до ЦДІАК\", \"запит до СБУ\", \"справа репресованого\", \"фільтраційна справа\", \"довідка з ЗАГСу\", \"як замовити в архіві\", \"archive request\".\n"
metadata:
  version: "0.10.0"
---

# Archive request (запит до архіву)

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


Archives answer precise requests faster and cheaper. Build the request
from the source map and the ledger, not from scratch.

## Gather first
- Which archive: the one that holds the cases (from the source map). For a
  thematic search, the state archive of the oblast that covers the place
  today or that holds the old governorate's records (check border
  changes: Kotelva's pre-1920s records are in ДАСО and ЦДІАК, not ДАПО);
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
