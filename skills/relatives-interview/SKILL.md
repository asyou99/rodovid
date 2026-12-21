---
name: relatives-interview
description: "This skill should be used when family memories can answer a research question: preparing a talk or a letter with questions to a relative, keeping the list of open questions, writing down what a relative told, or identifying and dating people on family photographs. Trigger on \"що запитати в бабусі\", \"питання до родичів\", \"поговорити з родичами\", \"розпитати дядька\", \"інтерв'ю з родичем\", \"запиши розповідь\", \"тітка розповіла\", \"хто на фото\", \"хто на світлині\", \"коли зроблено знімок\", \"підпиши фотографії\", \"questions for my grandmother\", \"interview a relative\", \"who is in this photo\"."
metadata:
  version: "0.10.0"
---

# Talking with relatives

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
   memory alone is at most «ймовірно»; two relatives who heard it from the same
   grandmother are one source.
4. Turn it into a search: which record would show this, in which parish and
   years (`source-map-ua`; for places that are gone, its
   `references/places.md`).
5. A date stays as it was told («після війни», «ще до колгоспу»). A year that
   we work out from it goes into the reasoning, marked as ours.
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
