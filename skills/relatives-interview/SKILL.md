---
name: relatives-interview
description: "This skill should be used when family memories can answer a research question: preparing a talk or a letter with questions to a relative, keeping the list of open questions, writing down what a relative told, or identifying and dating people on family photographs. Trigger on \"що запитати в бабусі\", \"питання до родичів\", \"поговорити з родичами\", \"розпитати дядька\", \"інтерв'ю з родичем\", \"запиши розповідь\", \"тітка розповіла\", \"хто на фото\", \"хто на світлині\", \"коли зроблено знімок\", \"підпиши фотографії\", \"questions for my grandmother\", \"interview a relative\", \"who is in this photo\"."
metadata:
  version: "0.13.0"
---

# Talking with relatives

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

What a relative remembers can disappear any day; the archive will wait. Help
the person ask well, keep the answer in the teller's words, and turn it into
leads for the documents. The plugin never writes to a relative itself: the
person asks, calls or sends.

## Before the talk

1. Look at the case first: the note, the ledger, `questions.py list` and what
   this relative has already told. Do not ask again what was answered; the lack
   of a document is not a reason to repeat a question.
2. Choose **three to five** questions for one talk. First those that tell two
   candidates apart or unblock the search (priority 1), then gaps (2), then
   memories and customs (3). For a talk by phone the most important come first.
3. Keep the questions **open and neutral**. A name, date or place we only
   suspect stays in our file («Навіщо», «Підказка»), not in the question:
   - not «Прадіда звали Гнат, так?» but «Як звали батька вашого діда? Хто про
     нього розповідав?»
   - not «Це було в 1933-му?» but «Що ще тоді діялося в селі? Що було перед
     тим, а що після?»
4. Offer one or two photographs or a document to talk over: people recall more
   from a picture than from a question.

## The list of open questions

Keep it as data in an xlsx file:

```
python3 "${CLAUDE_SKILL_DIR}/scripts/questions.py" add    <case>-питання-родичам.xlsx --json '{"priority": 1, "topic": "…", "question": "…", "whom": "…", "why": "…"}'
python3 "${CLAUDE_SKILL_DIR}/scripts/questions.py" list   <file> [--whom "тітка Олена"]
python3 "${CLAUDE_SKILL_DIR}/scripts/questions.py" sheet  <file> --whom "тітка Олена" --out питання.md
python3 "${CLAUDE_SKILL_DIR}/scripts/questions.py" answer <file> --id 3 --json '{"answer": "…", "knows": "чув від інших", "from_whom": "від матері", "date": "2026-12-20"}'
python3 "${CLAUDE_SKILL_DIR}/scripts/questions.py" close  <file> --id 4 --why "відповів документ E012"
```

`sheet` writes the copy for the relative: questions only, by topic, without
«Навіщо», «Підказка» and other people's answers. It refuses a question that
gives our guess away («…, так?», «правда, що…», or a word of the «Підказка»
column). After every find go through the list: close what a document answered,
add what the find opened.

## During the talk

- Start with one broad request: «Розкажіть, що пам'ятаєте про …». Let the
  person speak; do not correct dates.
- Then **at most three** follow-ups on what matters for the case:
  1. «Звідки ви це знаєте: самі бачили чи хтось розповідав? Хто?»
  2. «Що було перед тим і після того?» — order gives dates better than years.
  3. «Чи лишився лист, фото, довідка про це? У кого?»
- Whose «мама», «дід», «тітка»? Fix it at once: the teller's, or of the person
  they quote.
- Only after the free answer may our version be named, and the note says so:
  «після підказки».
- If they do not want to talk about something, leave it and do not return to
  it.
- A recording is made only with the teller's consent.

## After the talk

1. Write the story in the teller's words, with the date, the place, who told
   it, who was present, and what was said after a hint. Unclear words get (?).
2. Record the answers with `questions.py answer`. «Звідки знає» is one of:
   `бачив сам`, `чув від інших`, `здогад`, `невідомо`.
3. Put each claim that matters into the ledger (`evidence-ledger`) with the
   origin `спогад: бачив сам` / `спогад: переповідає` / `спогад: невідомо`. A
   memory alone is at most «ймовірно». The exception is who the parents,
   children or spouse of someone the teller **knew personally** were: that link
   is `знає родина` and needs no document (its dates still do). Two relatives
   who heard it from the same grandmother are one source.
4. Turn it into a search: which record would show this, in which parish and
   years (`source-map-ua`; for places that are gone, its
   `references/places.md`).
5. A date stays as it was told («після війни», «ще до колгоспу»). A year that
   we work out from it goes into the reasoning, marked as ours. A church feast
   («народився на Покрову») becomes a day with `old_dates.py feast Покрова 1927`
   (`metric-index-search/scripts`): «близько», with the teller's words beside it.
6. A story that contradicts a document, or itself, is not thrown away: all
   versions are kept with their sources, and the answer to the person says in
   words what does not fit («після війни» does not fit a death in 1944), not
   only in the table.

## Photographs

For who is on a picture, when it was taken and how to store it, read
`references/photos.md`. In short: a person is named by the inscription or by
someone who knew them, **never by likeness**, and no face recognition is used;
the date is a hypothesis with its ground.

## Rules

- **Living people**: what a relative tells about the living stays in the
  person's private files; it does not go into shared trees or reports, and we
  do not research them.
- Painful findings (repression, denunciation, an unknown father, an adoption, a
  suicide) are told to the person first and plainly; whether and how to tell
  the relative is their decision. Never put such a finding into a question.
- Do not send anything on the person's behalf. A letter with questions is a
  draft for them.
