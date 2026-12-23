# Privacy Policy — rodovid-agent

Last updated: 2026-12-23

rodovid-agent is a Claude plugin made of skills, agents and local Python
scripts. It has no server, no telemetry and no account of its own. The
publisher receives no data from the plugin or its users.

## What the plugin reads

- Names, dates, places and family relationships of people recorded in
  archival sources (metric books, confession registers, revision lists,
  censuses). These are overwhelmingly people who died long ago.
- Files the user gives it: transcribed xlsx indexes, scans, earlier case
  notes.
- What relatives told the user, if the user has it written down with the
  plugin. It may concern living people: it stays in the user's own files, and
  the copy of the questions made for a relative holds no answers of others.
- For archive-request drafts only: the user's own name and contact details,
  as the user provides them.

Living people are not researched, and are not added to shared family trees.

## Where data is stored

Only in files on the user's own machine or in the user's project: xlsx
indexes (including household lists, sheet «Двори»), the evidence ledger,
the source map (xlsx), the reading agents' notes files (markdown: what was
read on which image, by which model — the reading log is built from them),
comparison files of two readings (JSON), markdown case notes, request
drafts, the search log, the list of questions for relatives with their answers
(xlsx), saved scan pages, the family-report workbook (xlsx) and the PDF, HTML
and GEDCOM files built from it. In the report and the GEDCOM file, people who are or may be living are shown by name only
unless the user asks otherwise; the HTML page contains everything it shows and
loads nothing from the network. The user can delete these files at any time. The plugin keeps no
other copy. Its scripts make no network connections, with one exception:
`commons_pages.py` saves pages of public files from commons.wikimedia.org and
connects to nothing else.

## The hook

The plugin has one hook (`hooks/screenshot_reminder.py`). After each
screenshot or zoom in the browser it counts screenshots per conversation and
per agent and, past a threshold, adds a short reminder to hand work over. It
blocks nothing and makes no network connections. Its counters are small
files holding one number each, in the system's temporary folder
(`<temp>/rodovid-agent-hooks/`), named after the conversation and agent IDs.
It does not see or keep page content or screenshots.

## External services

The plugin works through the user's own browser (Claude in Chrome or
Claude's built-in browser), using the sites' normal pages. Without the browser
it reads only two public services, Duck Inspector and Wikimedia, and the
connectors that the user added to Claude:

| Service | What is sent | When |
|---|---|---|
| FamilySearch (familysearch.org) | Search terms (names, places, years); page views of catalog items and images | Searching records and reading scans |
| FamilySearch Family Tree | People, relationships and source citations | Only after the user explicitly approves each change |
| Archive websites (the oblast state archive for the place, e.g. ДАПО, ДАСО, ДАХО, ДАЧО, ДАКО; ЦДІАК, ЦДІАЛ), Wikisource, Wikimedia Commons | Search terms and page views | Building the source inventory |
| Databases of the repressed («Український мартиролог ХХ ст.» on archives.gov.ua, reabit.org.ua, base.memo.ru, openlist.wiki) and the Archive of National Memory's site (hdauinp.org.ua) | Search terms (names, places, years) and page views; request forms are filled in and sent by the user | Finding case files of repressed people |
| Arolsen Archives (collections.arolsen-archives.org) | Search terms (names) and page views | Finding forced-labour and DP records |
| Inter-archive search portal (searcharchives.net.ua) | Search terms (places, institutions, surnames) and page views | Finding fonds and cases in 13 archives |
| Wikimedia Commons (commons.wikimedia.org), script `commons_pages.py`, without the browser | The name of a file or its beginning and page numbers — no names of people; the site sees the user's IP address, as with any visit | Saving pages of scanned books |
| Duck Inspector (inspector.duckarchive.com) | Archive reference codes (archive, fond, опис, case) — no names of people | Checking which cases have online copies |
| Нишпорка (nyshporka.online), Предок (predok.ai), OpenHeritage (openheritage.online): in the browser, or through a connector that the user added to Claude | Search terms (names, places, reference codes). Нишпорка says that a query is consent to use its text and the lines found for training its models | Finding books whose text a machine has read, and sources by place. The first query with a family name only after the user agrees |
| Корені (koreni.org.ua) | Search terms and page views; nothing when the tables are downloaded and searched on the user's machine | Volunteers' tables |
| LIBRARIA (libraria.ua) and other sites of the source catalogue (db.geroika.org.ua, inventarium.org.ua, ludy.pp.ua) | Search terms and page views; the user signs in and pays | Newspapers, soldiers of 1917–1924, estate inventories, spread of surnames |
| Library catalogues and genealogy forums (e.g. resource.history.org.ua, genoua.name, forum.vgd.ru) | Search terms and page views | Finding printed editions and volunteer transcriptions |

Each service handles this data under its own privacy policy. The plugin
never reads cookies or session tokens, never calls a site's internal APIs
and never enters passwords. Archive requests are drafted only; the user
sends them.

Conversations with Claude are handled by Anthropic under Anthropic's
privacy policy, not by this plugin.

## Contact

Questions about this policy: open an issue at
https://github.com/asyou99/rodovid/issues
