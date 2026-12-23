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
