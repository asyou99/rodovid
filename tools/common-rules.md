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
