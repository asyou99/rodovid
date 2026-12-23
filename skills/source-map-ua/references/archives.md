# Archives and online repositories (Ukraine: Russian Empire and Soviet periods)

The short list of the same sources is a table, `sources.tsv`: ask it first
with `sources.py find --place <village> --years <from-to> --type <kind>`.
This file holds the details: how to use each source and what is known of it.

## Search order — by place and period; other regions last

Check sources in this order, for the place **as it was in the period of
the question**:

1. **FamilySearch**: the catalog by place, and the indexed collection of
   the governorate or oblast.
2. **The oblast archive that holds the place's records for that period**
   («Oblast state archives»), starting with its metric-book catalogs
   (which years survive at all). The plugin's current research centres on the
   Poltava region, so its worked example comes first: ДАПО for the old
   Poltava governorate and for Soviet records of today's Poltava oblast;
   ДАСО, ДАХО and ДАПО ф. 1011 оп. 14 for places that belonged to the Kharkiv
   governorate until the 1920s (e.g. Kotelva).
3. **ЦДІАК** for 18th-century records of the Hetmanate and of Sloboda
   Ukraine.
4. **The inter-archive search portal** (one search over the finding aids of
   13 archives) for the village, its khutirs and the surname;
   **Duck Inspector** by reference code; **printed editions** and
   transcriptions.
5. For events of 1917–1950s: the sections on repressions,
   dekulakization, ЗАГС and ostarbeiters below.
6. **Archives of other regions — ДАЧО, ДАКО, ЦДІАЛ — last**, and only
   when the place lay there or a record shows that the family moved there
   («Other regions» at the end of this file).

## FamilySearch (familysearch.org) — the largest body of scans

- Free account required for images; use the person's own browser session
  (Claude in Chrome or the built-in browser). Never type their password.
- **Catalog** (`/search/catalog/<id>`): one entry per archive series. Each
  item lists archive reference (ф.-оп.-спр.), years, places and a **DGS
  number** (digital film). Write DGS numbers into every note.
- **Indexed collections** (searchable by name), e.g. «Ukraine, Poltava,
  Metrical Books, 1741–1937» (collection 4440335), «Ukraine, Soviet
  Population Filtration Records, 1943–1991» (5000364), «Украина, Чернигов,
  церковные записи» (3656669), «Украина, Черниговские исповедные
  ведомости, 1620–1933». Indexes are partial and contain misreadings:
  an index hit is a lead, the scan is the evidence.
- **URL forms** (see familysearch-techniques.md):
  - index record `https://www.familysearch.org/ark:/61903/1:1:<ID>`
  - scan image `https://www.familysearch.org/ark:/61903/3:1:<ID>`
  - film viewer `https://www.familysearch.org/search/film/<DGS>?i=<image-1>`
- Most films are **not** indexed; reading them image by image is normal.

## Oblast state archives (ДАО) — choose by the place, not by habit

Parish registers, confession registers and revision lists of a governorate
are usually held by the **state archive of the oblast that covers the place
today**, or by the archive of the oblast that held the old governorate's
records: ДАПО for Poltava, ДАХО for Kharkiv, ДАСО for Sumy, ДАЧО for
Chernihiv, ДАКО for Kyiv, ДАЖО for Zhytomyr, ДАЛО for Lviv, and so on.
Never assume one archive: ДАПО and ДАЧО are only the archives of the two
worked examples in this file.

- **Find the right archive.** Take the archive named in the FamilySearch
  catalog item for the place (the archive reference names it), and the
  list of oblast archives on the State Archival Service site
  (archives.gov.ua). Check border changes: a place of the old Kharkiv
  governorate may now be in Poltava oblast (Kotelva, see the Poltava
  example); a village of the old Chernihiv governorate may now be in Sumy
  oblast or in Russia; Kyiv governorate villages may now be in Cherkasy
  oblast; Galicia (Austrian until 1918) goes to ЦДІАЛ (Lviv) and the
  western oblast archives, with Greek Catholic, Roman Catholic and Jewish
  registers instead of consistory books.
- **What to look for on its website:** a catalog or list of metric books
  by church and year, scanned описи (finding aids), its own digitized
  cases, and its rules for requests and fees.
- **Which years survive at all: the consolidated catalog.** «Зведений
  каталог метричних книг, що зберігаються в державних архівах України.
  Міжархівний довідник» (Укрдержархів, УНДІАСД, 2009–2013) lists every
  metric book of the oblast archives by parish and year with ф.-оп.-спр.:
  т. 1 Volyn, Dnipropetrovsk, Zakarpattia; т. 2 Kyiv, Mykolaiv, Rivne,
  **Sumy**; т. 3 Ternopil, Cherkasy, Chernivtsi, Kyiv city, Sevastopol;
  т. 4 Donetsk, Ivano-Frankivsk, Luhansk, Odesa, **Poltava**; т. 5 кн. 1–2
  **Kharkiv**; т. 6 Crimea, Zaporizhzhia, Kherson; т. 7 Vinnytsia,
  Kirovohrad; т. 8 кн. 1–2 Khmelnytskyi (list after archeos.org.ua). PDF:
  `undiasd.archives.gov.ua/doc/metric-books/mbv<N>.pdf` (`mbv5-b1`,
  `mbv5-b2`, `mbv8-b1`, `mbv8-b2` for the two-book volumes); the site
  refused automated fetching on 21.12.2026, so open it in the browser.
  Read it before planning reads or requests: it shows which years were
  physically kept, FamilySearch shows which are online. It dates from
  2009–2013: a book missing there may have been found later.
- **Fond numbers differ between archives.** The consistory, treasury
  chamber and district treasury fonds have different numbers in every
  oblast archive. Read them from that archive's опис or the FamilySearch
  catalog; do not reuse the Poltava or Chernihiv numbers in this file for
  another region.
- If an archive has no online catalog, record that in the source map and
  plan an archive request (`archive-request` skill) rather than guessing.

## Worked example: Poltava region — ДАПО, and ДАСО / ДАХО for the old Kharkiv governorate

Checked 21.12.2026. Use these facts for places of today's Poltava oblast,
after fixing each place's governorate and povit for every period.

**Which archive for which period.** Today's Poltava oblast was not one
governorate. Most of it was the Poltava governorate, but places on its
north-eastern edge belonged to the Kharkiv governorate. Example: Kotelva
(Котельва, now Poltava raion) was a sloboda of the Okhtyrka povit of the
Kharkiv vicegerency (1780–1796), the Sloboda-Ukrainian governorate (from
1797) and the Kharkiv governorate (from 1835); it was a raion centre in
1923–1930 and again from 1939 (Енциклопедія Сучасної України, esu.com.ua).
Its church records are split between four archives by years, so one of them
never answers for the place:
- 1761–1797 metric books of Kotelva churches: ЦДІАК ф. 1975 оп. 1 and
  ф. 2013 оп. 1, FamilySearch DGS 4810597, 4810615;
- 1880s–1890s metric books: ДАСО (Sumy) ф. 745 «Церкви Ахтырского
  уезда», оп. 1 (e.g. спр. 63–65), DGS 7802768, 7802769.
Both after the НашіПредки index (nashipredki.com, Kotelva church pages):
confirm each item in the FamilySearch catalog before citing it.
- 1812, 1822 and 1829 metric books: ДАХО ф. 40 оп. 110 спр. 162 (Покровська
  and Вознесенська churches; the volunteers' index files it under Valky povit)
  and спр. 11 (1829, 236 pages), scanned on Wikimedia Commons — so ДАХО ф. 40
  has Kotelva books: look through the whole опис 110.
- **1876–1917 metric books, almost every year: ДАПО ф. 1011 оп. 14** (Okhtyrka
  and Bohodukhiv povits; titles read 22.12.2026). Спр. 1–42: six churches of
  Kotelva, with Mlynky and Derevky; спр. 43–55, 1882–1909: Rublivka,
  Marianske, Bryhadyrivka, Lykhachivka, Filenkove. Up to version 0.11.0 this
  reference said «not ДАПО»: that was wrong.
- 1938–1950 civil registry of the Kotelva raion: ДАПО ф. Р-9126 оп. 32, on
  Commons («Soviet civil registry»).
For a village of the old Okhtyrka or Bohodukhiv povit look in ДАПО (ф. 1011
оп. 14, then Soviet years), ДАСО (Okhtyrka is now in Sumy oblast) and ДАХО
(Kharkiv, the old governorate's own fonds).
In 1930–1939 Kotelva was not a raion centre: find the raion and oblast
it belonged to then, and that raion's fonds (executive committee, ЗАГС)
in the archive of that oblast today. The same check applies to every
border place: Pereiaslav povit of the Poltava governorate is now partly
in Kyiv oblast, and villages of the Zinkiv povit partly in Sumy oblast
(e.g. Shchomy, FamilySearch catalog 1671209).

**Neighbouring archives' own scans** (for places of the old Kharkiv
governorate):
- **ДАХО's own scans:** ф. 40 (Харківська духовна консисторія) — metric
  books and confession registers, one page per опис at
  `archives.kh.gov.ua/?page_id=25405`; the files are ZIP or DjVu on
  `daho.archives.gov.ua`, often hundreds of MB each (e.g. оп. 105: Kharkiv
  city and uezd, 1774–1904; оп. 107: confession registers of Izium,
  Lebedyn and Bohodukhiv uezds). Search each опис page for «Охтир» and
  the village before downloading; ask the person before a large download.
- **ДАСО's own scans:** «selected digitized holdings» at
  `daso.archives.gov.ua/wp-content/earchives/index.php` (not opened yet;
  automated fetching refused on 21.12.2026).

**ДАПО — State Archive of Poltava Oblast**, site `poltava.archives.gov.ua`
(it refused automated fetching on 21.12.2026: open it in the browser).
- **Its scans are on FamilySearch.** By November 2023 about 82 % of the
  archive's genealogical records (metric books, confession registers,
  personal files) had been digitized with FamilySearch; Soviet fonds of
  the 1920s–1930s were being scanned next (Суспільне Полтава,
  12.11.2023). For ДАПО the check of «the archive's own scans» is the
  FamilySearch catalog plus the archive's site.
- **Indexed collection** «Ukraine, Poltava, Metrical Books, 1741–1937»
  (FamilySearch collection 4440335: about 1.69 million records, 463,000
  images), searchable by name. An index hit is a lead; open the image.
- **Catalog of metric books:** «Каталог метричних книг церков Полтавської
  губернії, складений за алфавітною ознакою» (В. Донских, О. Корицький,
  В. Коротенко; Полтавські єпархіальні відомості № 11–12, 2005–2006, вид.
  2009), PDF on the archive's site:
  `poltava.archives.gov.ua/phocadownload/katalog_metrichnih_knig_cerkov_poltavskoyi_guberniyi.pdf`.
  Alphabetical by village; each entry gives the church, povit, the
  khutirs of the parish (as of 1902) and the births, marriages and
  deaths by year with ф.-оп.-спр., sometimes premarital inquiries and
  confession registers. Fonds: 706 (оп. 2–5), 801 (оп. 1–2), 1011 (оп.
  1–16: 2,553 books of 1722–1922, the Poltava governorate and parts of
  the Kherson and Kharkiv governorates), 1072 (оп. 1). Look up the
  village **and** its khutirs: a khutir is listed under its parish
  village. An automatic reader got only the letters А–Д of the PDF:
  open the rest in the browser. Compare with т. 4 of the consolidated
  catalog and with the FamilySearch catalog.
- **Inventories (описи) on Wikimedia Commons: look there first.** 113 scanned
  inventories on 22.12.2026: `commons_pages.py list "ДАПО фонд" --limit 500`
  (`scan-transcribe`). All 17 of ф. 1011 (the file name says the povit), ф. 706
  оп. 1–6, ф. 982 оп. 1 (recruit lists 1829–1870), most of ф. Р-9126. The titles
  of the cases tell what the archive has before any film is opened, and also
  what it has not: books of the village parishes of the Poltava povit are in
  none of the 17 inventories of ф. 1011 (titles read 22.12.2026), so for them go
  to the revisions, the recruit lists and the restored ЗАГС entries.
- **e-resource (the archive's electronic finding aids):**
  `e-resource.poltava.archives.gov.ua`, on the same ARCHIUM platform as
  ЦДІАК's archium. Guide by period: `/guide/1/` pre-Soviet fonds,
  `/guide/2/` Soviet, `/guide/3/` Nazi occupation, `/guide/4/` the former
  Party archive, `/guide/5/` independent Ukraine; list of fonds `/fonds/`.
  A fond page `/fonds/<id>/` and an опис page `/inventories/<id>/` (with
  its list of cases) use the site's own ids, not fond numbers (ф. 21 is
  `/fonds/3626/`): open them from the lists. Indexes of names, places and
  subjects (`/tags-type/1/`, `/2/`, `/3/`). Search: general, «Пошук в
  оцифрованих справах» (in digitized cases) and fonds by number, at least
  2 characters. The personal account (`/login/`) is the person's; the
  agent does not sign in. On 21.12.2026 an automated reader saw only 5
  fonds (ф. 13, 21, 50, 76, 79), no metric-book or Soviet fonds and no
  mark of digitized cases: the lists are built in the browser, so open
  them there and do not conclude that a fond is missing from what a
  fetch shows.
  **Many Soviet cases are scanned there** (opened in the
  browser 22.12.2026): e.g. ф. Р-363, Р-2020, Р-3388. A case page is
  `/files/<id>/`, its scans `/file-viewer/<id>`. The search over case titles
  takes an address:
  `/search/act?q=<word>&search_type=all&fond_number=0` (or one fond number).
  Search for the village council, the raion and the okruha of those years, not
  only for the surname: most titles name no people. A fond may have only a
  description and no list of cases (ф. Р-9106, the filtration files).
- **Filtration files** of repatriates (ostarbeiters, POWs): ДАПО holds a
  large part of those of the oblast: ф. Р-9106, inventories by the letter of
  the surname. A part is in the FamilySearch collection 5000364. Inventory 7
  (letter М, 9,516 names) is on Commons in two volumes: `commons_pages.py list
  "ДАПО Р-9106"` (see «Ostarbeiters, filtration files…»).
- **Fonds used for the repression database** «Український мартиролог
  ХХ ст.» (ДАПО sent over 5,100 entries in 2021–2023): ф. 5464 прокуратура
  Полтавської області, ф. 6038 Полтавський обласний суд, ф. Р-2020
  Полтавський кущовий народний суд.
- **Fond groups after decommunization (2025):** pre-1917 fonds are
  «давніх актів»; Soviet fonds carry «Р», former Party fonds «П», fonds of
  the Nazi occupation administration «Н» (330 fonds). Cite the number as
  the archive gives it now; older books may give the old one.
- **Soviet fonds worth knowing** (e-resource, pages read 21.12.2026):
  ф. Р-9126 civil registry books («Soviet civil registry» below); ф. Р-2068
  Lubny okrug executive committee, оп. 1 (855 cases, 1923–1930; the опис names
  lists of «кулаків, позбавлених виборчих прав»); ф. Р-3388 the commission on
  the occupiers' crimes, 1943–1944 (1,647 cases: people's statements, damage
  acts, lists of the shot by raion; described on portal.ehri-project.eu; scans
  on e-resource, where the damage lists go by village council and name the
  households); **ф. Р-363** Poltava okrug executive committee: оп. 4 спр. 28
  and 29 are the protocols of the raion and okrug commissions on the
  dekulakized of 1930 with lists of people, scanned; ф. Р-2020 the people's
  court of Poltava, cases of the 1930s with the accused named in the titles,
  part of them scanned.
  Named by another kit, pages not opened: ф. Р-1503 and Р-3872 (religious
  communities, 1922), ф. Р-3257 (povit offices, 1919–1923).
  Named by researchers in public discussions, pages not opened either: ф. Р-1287
  (court cases of the 1920s, people of Kotelva and Dykanka in the titles),
  ф. Р-1502 (governorate revolutionary tribunal, 1921–1922), ф. П-50 (files on
  admission to the party, 1930s, with questionnaires); by the reference of
  «Нишпорка»: ф. Р-3465 and Р-3749 (minutes of the villages' poor peasants'
  committees, 1920–1921, by volost).
- **Requests:** in person, by post or by e-mail; forms and e-mail
  addresses are on the site; answer within one month; requests from
  Russia and Belarus are not accepted (Суспільне Полтава, 18.11.2023).
  Repression and dekulakization questions are among the most frequent.
- Pre-1917 fond numbers other than those of the metric-book catalog
  (treasury chamber and district treasuries for revision lists) are not
  recorded here yet: read them from the FamilySearch catalog items for
  the place.

**What of ДАПО is not on FamilySearch yet: reconcile the two lists.**
FamilySearch has most of ДАПО's genealogical records, but not every fond,
опис or case, and the archive goes on describing and scanning. To find the
places not yet covered, compare case by case, never by fond title:
1. Fix the fonds to compare for the place and period: the metric-book
   fonds of the ДАПО catalog and т. 4 of the consolidated catalog (706,
   801, 1011, 1072), then other fonds of the e-resource guide that may
   name the village (revision lists, confession registers, Soviet village
   councils, ЗАГС, courts).
2. **FamilySearch list first.** In the FamilySearch catalog list every
   item whose source is ДАПО (search by the place and by «Державний архів
   Полтавської області» or the fond number; see «Long lists» in the
   source-scout agent for long result lists). Write one case per line of a
   text file: ф.-оп.-спр. or a range of cases, then years and DGS. An item
   often holds several cases: take the ф.-оп.-спр. from its notes, not
   from the title, which names only the first church.
3. **The archive's list.** On e-resource open the same fond → опис →
   list of cases, and search «Пошук в оцифрованих справах» and the
   geographic index by the village and its khutirs. Write the cases for
   the place to a second file the same way, with the title and the
   e-resource address.
4. Compare with `sourcemap.py reconcile <fs-list> <archive-list>
   --archive-name ДАПО --json-out <file>`. It prints the cases on both
   lists, those only in the archive's list (the leads: scanned on
   e-resource → read there; not scanned → a request candidate after the
   three checks), those only on FamilySearch (the опис page may be
   incomplete), and pairs that match only without the fond letter Р, П or
   Н (old and new fond numbers after 2025: confirm which it is).
   `add --from <file>` puts the archive-only cases into the source map as
   «не відкривали», with the date of the comparison in the note.
5. Run each archive-only case through Duck Inspector before calling it
   offline, and record in the map which lists were compared and when: a
   comparison made months ago is not a reason to order a case today.

## ЦДІАК — Central State Historical Archive, Kyiv

- Online viewer: `archium.cdiak.archives.gov.ua` (search by fond/case or
  keyword; `file-viewer/<case>#file-<image>`). Some cases are digitized,
  many show only «Замовити» (order a copy). Many ЦДІАК cases are also on
  FamilySearch (image numbers usually match archium) and on Wikisource
  (`Архів:ЦДІАК/<fond>/<опис>/<case>`); check Duck Inspector before
  writing «лише в архіві».
- Case numbers with a letter use a **capital Cyrillic «А»** (127-1015-10А,
  127-1013-106А); with a lowercase or Latin letter, catalogs return «не
  знайдено».
- The viewer scales pages down; small 18th-century hands become partly
  illegible. Open the page image itself in its own browser tab and zoom
  regions there. Cite the case's «Зображення N» and the sheet (арк., Л/П).
  Several cases contain duplicate images (e.g. 366 = 367 in 57-1-4); note
  them so they are not counted as new pages.
- Key fonds for the Hetmanate and Left-Bank Ukraine:
  - **ф. 57** Rumyantsev Description of Little Russia 1765–1769
    (household-by-household census of Cossacks, peasants, burghers). Also
    on FamilySearch (e.g. DGS 109554258 for Borzna sotnia).
  - **ф. 127** Kyiv Spiritual Consistory — confession registers of the
    18th century (e.g. 127-1016-23 Borzna protopopia 1763).
  - **ф. 51** General Military Chancellery — petitions, court cases and
    lists of Cossacks by sotnia. **Опис 3 is largely online** (FamilySearch,
    archium, Wikisource): regimental revisions 1732–1755 (e.g. Chernihiv
    regiment 51-3-19364 for 1732 … 51-3-19356 for 1753–1755), the 1740
    compute (51-3-19252, 19253), oaths of 1732, 1741, 1762, money and hay
    registers, and court cases that name ordinary Cossacks. Not everything:
    e.g. 51-3-19328 (Chernihiv regiment 1747) and 51-3-4284 (Nizhyn 1732)
    have no online copy. The опис is on НашіПредки (incomplete list) and
    Wikisource. Revisions are written sotnia by sotnia; find the sotnia's
    heading first (record-types, «Hetmanate Cossack lists»).
  - **ф. 1539** — 1782 revision of Cossacks (published copies on
    Wikimedia Commons / Wikisource for some districts).

## Inter-archive search portal — one search over 13 archives

`searcharchives.net.ua` searches the electronic finding aids of 13 archives
at once (checked 21.12.2026). Among them ДАПО (Poltava), ЦДІАК, ДАКО and
ЦДІАЛ, the oblast archives of Lviv, Kirovohrad and Khmelnytskyi, central
state archives and the Archive of National Memory (ГДА УІНП). **ДАСО (Sumy)
and ДАХО (Kharkiv) are not in it**, so for places of the old Kharkiv
governorate it covers only what ЦДІАК and ДАПО hold. The portal states its
coverage as 65,406 fonds, 81,138 описи, 1,285,992 cases and 25,442,223
images.

- Two searches: the general one over descriptions (fonds, описи, case
  titles) and one in digitized cases. At least 2 characters; it folds word
  forms, so search the plain form of the village or surname and look
  through the endings yourself.
- **What it is good for:** finding a fond or a case by the name of a village,
  parish, landowner or institution when you do not know which archive holds
  it; ЦДІАК and ДАПО cases whose titles name the place; the Soviet village
  council of a khutir.
- **What it does not do:** it searches titles and descriptions, not the
  names inside a record. A person not found there is not «не знайдено».
  A title names only the first villages of a case.
- Copy the ф.-оп.-спр. into the source map and open the case in the
  archive's own viewer; whether it is on FamilySearch still needs the three
  checks.
- Before trusting an empty answer, search for a village whose fond you know
  is in that archive (reasoning pattern 17).

Two more catalogs that tell which books exist:
- **ЦДІАК, catalog of church-record books by place:**
  `cdiak.archives.gov.ua/baza_geog_pok/index.php`, by oblast and settlement.
  Automated fetching failed on 21.12.2026: open it in the browser.
- **Catalog of metric-book fonds by oblast** made by volunteers,
  `metrics.tilda.ws/ukraine`: links to the fonds and lists of each oblast
  archive. It says that ДАПО's site has concordance tables of the files
  filmed by FamilySearch (archive case ↔ film): if they open in the browser,
  use them as the FamilySearch list of the reconcile step above.

## Duck Inspector — where a case is online, by reference code

`inspector.duckarchive.com` is a volunteer index of online copies
(FamilySearch, archium, Wikisource/Commons) by archive reference. It holds
no scans and indexes no people. Run every reference in a source map through
it before marking a case «лише в архіві» — on 15.11.2026 it found online a
case the project had been about to order (ЦДІАК 51-3-2422).

- Case page: `inspector.duckarchive.com/en/archives/<archive>/<fond>/<опис>/<case>`,
  e.g. `/ЦДІАК/51/3/2422`. Search → Reference code (archive, fond, опис,
  case). Archive codes: ЦДІАК, ДАЧгО (Chernihiv), ДАКО, ДАЧкО (Cherkasy),
  ЦДІАЛ, etc. Take the codes for Poltava, Sumy and Kharkiv from the
  Inspector's own list of archives (not recorded here yet).
- Public JSON for batch checks, no login:
  `/api/catalog/<archive>/<fond>/<опис>/<case>` (field `online_copies`).
  It is a public catalog, not a site's internal endpoint — read it with
  WebFetch or, for a batch, one `curl` loop, never with the person's browser
  session. Pause ~2 s between requests; after ~60 in a row it answers 429.
- Limits — do not draw conclusions from them:
  - **No online copy listed ≠ not online.** Several ДАЧО cases on
    FamilySearch (e.g. 132-2-113, 132-2-60) show no copy there; the ДАЧО
    cloud's own scans are not covered at all.
  - For ДАЧО ф. 679 the case title is only the **first church** of the case
    (679-1-12, «Берестовець», also holds Borzna city 1824). A title that
    names another village does not rule out your parish.
  - Title search is fuzzy; only the case title is searchable.
  - Large описи are served partially (ЦДІАК 51-3: first 5000 cases), so
    paging an опис there is not a complete inventory.

## Printed editions and volunteer transcriptions

Check for a published transcription before reading an early register or
census from the scan. Local historians publish whole metric books and
confession registers with surname indexes (e.g. «Метрична книга села Виблі
1725–1740 роки», упор. С. Горобець, 2017, full text on
siver-litopys-library.cn.ua). Search the village name with «метрична
книга», «сповідні розписи», «ревізія», «присяга», «переписна книга» in
library catalogues (resource.history.org.ua, oblast universal scientific
libraries, er.kai.edu.ua) and booksellers.

- Use an edition as a **finding aid and independent reading**: it gives
  record numbers to open on the scan and a second reading not made by a
  model. A text extracted automatically from a site is not a reading by
  eye — check quotes against the scan before they go into the tree.
- A case number in an edition can differ from the catalogue (the Vybli
  edition gives 127-1012-181, the catalogue 127-1012-85); record both
  until the cover is checked.
- **A reference that changed.** Fonds are renumbered and cases moved between
  archives: an old book, a tree or a forum post may cite a number that the
  catalogue no longer has. Keep both numbers with where each comes from, look
  for the archive's table of old and new numbers (перевідна таблиця) in the
  preface of the опис, and match by title, years and leaves, not by the number.
  Until matched, the row is «не відкривали», not «не збереглося».
- **Family and memory pages** with documents of one person (pages of the
  killed and the repressed, a village's site, a descendant's page): look for
  them early by surname and village. They often hold scans and photographs no
  archive site has. Text there is «чуже дерево» or «спогад»; an attached scan
  is read like any other scan and cited by its own reference.
- **Forum transcriptions** (genoua.name, forum.vgd.ru — «вичитки»): good
  leads with exact references, but they are one human reading, often
  partial. Treat them like index rows: open the scan for anything a
  conclusion rests on.

## Machine-read banks, volunteer tables and connectors

Since 2026 several services keep text that a machine has already read from
archive books, or tables that volunteers typed by hand. Ask them **before** a
new reading of many pages: the book may be searchable already. Checked
23.12.2026.

| Service | What it has | How to ask |
|---|---|---|
| **Супряга** of the project «Нишпорка», `nyshporka.online/supriaha` | Machine text of about 72,000 books: ЦДІАК 12,228, ДАПО 5,577, ДАСО 2,181, ДАХО 1,342 | Catalogue by reference («40-110-11») or by village without sign-in. Search inside the text after sign-in, or through the connector `https://nyshporka.online/connector/mcp` |
| **Корені**, `koreni.org.ua` | 1,354 volunteer tables, 713,000 rows, data under ODbL | On the site; or download `github.com/undead404/koreni` once and search the folder `data/csv` with `search_texts.py`, without the network |
| **Предок**, `predok.ai` | People and sources from many bases, all tables of «Корені» among them | After sign-in, or the connector `https://api.predok.ai/mcp` |
| **OpenHeritage**, `openheritage.online` | A catalogue of over 4 million source descriptions by place, old maps, cemeteries | Connector `https://openheritage.online/mcp`, no sign-in |

- **A connector (MCP) is a normal way in when the person added it themselves**
  (`claude.ai/customize/connectors`). Signing in is the person's step. The main
  session asks connectors: the agents have no such tools. If the tools are not
  in the conversation, say so and go on with the rest.
- **Conditions first.** Before the first query with a family name tell the
  person what the service does with it, and wait for a yes. Нишпорка: a query
  is consent that its text and the lines found may train its models; an account
  has three starting searches, then one free each week; a search that found
  nothing is not counted; opening all lines may cost more. Look at the balance,
  use the free calls first (places, books, inventories, earlier searches of
  this account), and spend a paid search only on a question agreed with the
  person.
- **Read only.** Never send, propose or correct data in such a service unless
  the person asks for exactly that.
- **Машинний текст — зачіпка.** A machine confuses letters in a fast hand, so a
  hit is a page to open and an empty answer is «не бачили», never «не
  знайдено». Many services write modern letters for old ones (ѣ → е, і → и):
  quote the record from the scan, not from that text. The ledger row gets the
  archive reference, the leaf and the scan; the service goes into the note.
- **Look for a book by its reference, not only by the village:** a card may
  name another village of the same case. Two places of one name in different
  regiments or povits are told apart by the regiment on the card.
- **A table that lists a mixed case leaf by leaf** is worth more than its names:
  it says on which leaves your parish stands. Put such a case into the source
  map as «не відкривали» with the leaves in the note.

## Old newspapers

A raion newspaper names village people the archives do not: work teams, awards,
court notices, obituaries. LIBRARIA (`libraria.ua`) searches the text of
Ukrainian newspapers of the 19th–20th centuries free of charge and shows the
pages by subscription, for personal use only (its terms, read 23.12.2026). The
person signs in and pays; the agent reads what is open. The rules below come
from the «Читальня» guide of the Mistok project, which measured them on
villages of the Kyiv region:

- **The search looks for a form, not for a word.** Search each case form apart:
  «Котельва», «Котельви», «Котельві», «Котельву»; for a name of two words put
  both words into the same case.
- **Take the spellings from the archive's описи,** where the village stands as
  offices wrote it. Before 1918 add «ѣ» and «ъ» at the end.
- **A raion newspaper changed its name** several times (1930s, 1941, 1944,
  1950s): find the chain of names first, then search each. The issues of one
  year may lie elsewhere (Wikimedia Commons, the oblast library).
- **The page number is where the article begins.** Turn the pages on: the note
  may stand further on, and a cutting may break it in two.
- **Search the neighbours too:** a note about your village may stand under the
  next village or the raion centre, above all if its name is a common word.
- **A control word before believing a zero:** search a word that must be there
  (the raion centre). A zero for it means that the search is broken: «не
  вдалося». Check in the same way that the filter by years changes the number
  of results.

## Repressions 1920s–1950s: case files, databases, requests

Anyone who was arrested, exiled or shot has an archival criminal case
(архівно-кримінальна справа). It gives birth year and place, address,
«соціальне походження», property, and usually a questionnaire listing the
family: often the best 20th-century source for a whole household. Access
is free: the 2015 law on the archives of the communist repressive bodies
(1917–1991) opens them to anyone, personal-data rules do not close them,
and readers may photograph with their own camera at no cost (УІНП guide
«Як дізнатися історію своєї родини»).

1. **Name databases** (open them in the browser; most of their sites refuse
   automated fetching, checked 21.12.2026). **Search by the surname alone
   first**, then with each form of the given name: a book prints «Никифор» where
   the search was for «Никифір», and Russian lists have «Кирилл», «Филипп». An
   empty answer to one form is not «не знайдено». Then search by the village and
   read who else was arrested on the same day: groups were tried together.
   - «Український мартиролог ХХ ст.» of the State Archival Service,
     `archives.gov.ua/um.php`: life dates, occupation, arrest,
     rehabilitation, and the archive that holds the file; about 57,000
     people at launch (2020); ДАПО added over 5,100 in 2021–2023.
   - «Національний банк репресованих» of the «Реабілітовані історією»
     project, `reabit.org.ua/nbr/` (over 370,000 people; search by name,
     birthplace, residence). In the browser the search takes an address:
     `reabit.org.ua/nbr/?st=4&f1_type=begins&f1_str=<surname>`; a person is
     `reabit.org.ua/nbr/?ID=<number>` (used 22.12.2026): put that link into the
     ledger. Pages of reabit.org.ua have carried spam
     blocks: use only its own search and book files.
   - The printed oblast volumes of «Реабілітовані історією» give the case
     number. Sumy book 3 part 1 and Kharkiv book 3 parts 1–2 are on
     archive.org (item `reabilitirovany_istoriyeyu_x`): use them for
     places of the old Kharkiv governorate; all Kharkiv parts are also in the
     item `kharkiv-1-2`. **All five books of the Poltava oblast are there too**
     (opened 22.12.2026): `archive.org/details/poltava-1-2`, `poltava-2-2`
     (А–К), `poltava-3-2` (К–П), `poltava-4-2` (П–Я), `poltava-5-2`. Use
     «Search inside» on the page of the book, first for the surname, then for
     the village: each book ends with an index of places. The text under the
     pages comes from automatic recognition: it misreads digits (1895 → 1995)
     and loses entries, so an empty answer proves nothing, and a find is quoted
     from the page itself. An entry gives birth year and place, occupation,
     arrest, sentence and often the number of the case.
   - Memorial's «Жертвы политического террора в СССР» (`base.memo.ru`,
     3.1 million records, no longer updated) and «Открытый список»
     (`openlist.wiki`, Ukrainian version `ua.openlist.wiki`; WebFetch reads
     its pages): mainly people
     convicted or exiled in Russia; Ukrainian-language memory books are not
     in Memorial's base. A namesake there is a lead, not a link (reasoning
     pattern 15).
2. **One request to several archives:** the form of the Archive of
   National Memory (ГДА УІНП),
   `hdauinp.org.ua/ua/poshuk-represovanoho/zvernennia-do-inshykh-arkhiviv`,
   sends one request to ГДА СБУ, ГДА МВС, up to three oblast state
   archives (birth, residence, arrest) and the regional police liquidation
   commissions; a copy goes to the applicant's e-mail. Prepare: full name,
   birth date and place, places of residence and arrest, the arresting
   body and date if known. The person sends it, not the agent.
3. **Direct requests:** ГДА СБУ (Kyiv) or the archive of the SBU
   directorate of the oblast of arrest — a written request to the
   director. ГДА СБУ's annotated index of its «Припинений фонд» (cases of
   1917–1925, published 2021 on ssu.gov.ua) cites Poltava cases as ф. 6
   and ф. 7, оп. 1, case numbers with «-п». Court and prosecutor fonds are
   in the oblast state archive (ДАПО ф. 5464, 6038), and some oblast
   archives hold files transferred from the SBU (ДАЧО ф. Р-8840).
4. **Family papers first.** A rehabilitation certificate or a family memoir
   often gives the date of arrest and the arresting body (ГПУ, НКВД):
   put them in the request, they shorten the search. Group cases of
   1929–1933 list every accused: read the whole list; neighbours and
   in-laws often stand together.

## Dekulakization (розкуркулення) and special settlers

Dekulakization (1929–1933) left records at several levels. Look in the
oblast archive that holds the place **for those years**: raions and
okruhas changed in 1930 and 1932.
- **Village council, raion executive committee and комнезам fonds:**
  lists of «куркульських» households and of households taxed individually
  (індивідуальне оподаткування), protocols of the commissions that seized
  property and evicted families. Search the опис by raion and village
  council; most are not on FamilySearch.
- **Election commission fonds:** files on people deprived of the vote
  («позбавлені виборчих прав», «лишенці») — property, former occupation,
  family, often the person's own appeal.
- **Criminal cases** when the head of the family was arrested (section
  above). Many families were exiled by an administrative decision
  without a case: no case is not evidence of no repression.
- **Rehabilitation (from 1991):** ask the oblast archive which fond holds
  the rehabilitation files of the dekulakized; ДАПО names the oblast
  prosecutor's fond 5464 among its repression sources.

Exiled families («куркулі 2-ї категорії», 1930–1931) went to special
settlements in the Northern Krai (Arkhangelsk, Vologda, Komi), the Urals,
Siberia and Kazakhstan. Their personal files are in regional archives and
MVD information centres in Russia, out of reach from Ukraine for now.
Use what is published: the Memorial and «Открытый список»
databases and regional memory books of special settlers. A family memoir
that names the place of exile tells which region's book to open. ГДА МВС
(Ukraine) publishes online deportation lists of 1949–1950 (western
Ukraine), not of the 1930s.

## Soviet civil registry (ЗАГС / РАЦС) after 1919

From 1919–1920 births, marriages, divorces and deaths were registered by
the civil registry (ЗАГС, later РАЦС), first at the volost or village
council. Church metric books went on in some parishes into the 1920s and
1930s: check both.
- **Older than 75 years:** the registry books are in the state archive of
  the oblast (or of Kyiv city). It issues an archival certificate
  (архівна довідка) or a copy on request: the person's name, the date and
  place of the event, the applicant's contacts; usually within 30 days,
  at most 45. If the book is lost, the archive says so in writing (Мін'юст,
  as reported by ЮрЛіга, 04.02.2026).
- **Younger than 75 years:** the book is still with the civil registry
  (відділ ДРАЦС). An extract (витяг) is given to the person or to
  relatives with a passport and documents proving the relationship, for a
  state fee. Books already digitized into the State Register of civil
  status acts can be requested at any ДРАЦС office or through Дія.
- **On FamilySearch** many 1919–1930 books were filmed and catalogued per
  village as «Акты гражданского состояния, <years>» (e.g. ДАСО ф. 7720
  for villages now in Sumy oblast, including former Poltava governorate
  ones): search the catalog by the village name. For Poltava oblast also
  check what collection 4440335 (to 1937) holds for the village.
- **ДАПО ф. Р-9126 on Wikimedia Commons** (checked 21.12.2026): about 4,100
  of the fond's books as PDF, ordered by raion and city. The index is
  `uk.wikisource.org/wiki/Архів:ДАПО/Р-9126`: 32 описи, one per raion or city,
  1919–1950. Опис 32 is the Kotelva raion: 41 books of 1938–1950, all scanned
  (village councils Більськ, Велика Рублівка, Дібрівка, Матвіївка and others,
  the raion office, and «поновлені» entries: births restored after the war).
  Find the raion of that year, open its опис, then the book. The archive's own
  list of the fond is longer in years (1891–1947 and later transfers): a book
  not on Commons is asked for at the archive.
- **ДАСО ф. Р-7720 on Commons:** about 11,500 files, the index by raion is
  `uk.wikisource.org/wiki/Архів:ДАСО/Р-7720` (опис 3 Велика Писарівка,
  опис 11 Охтирка).
- **Restored births («поновлені записи») are among the best sources where the
  metric books are lost.** In 1944–1950 grown people registered their birth
  again: the books hold births of the 1870s–1940s with the names and patronymics
  of both parents, and residents of the whole raion, not only of the village
  council that keeps the book. In an inventory look for «поновлені»,
  «відновлені», «восстановленные», and for books whose years of birth are much
  earlier than the year of the book.
- **Pages 1–3 of every book first.** The title often names only the raion; the
  village councils stand on the contents page («Зміст книги», usually page 3).
  Go through these pages of all the books of the raion, then read only the books
  that have the council: `commons_pages.py get "<file>" --pages 1-3 --out …`.
- **The raion changed.** Books of one village for different years lie in
  different inventories: one raion in 1938, another in 1945. Write down the raion
  for each period first and look in every one.
- **A married woman stands under her husband's surname** as the mother in a
  child's record; her maiden name is in her own birth and marriage entries.
- **1948 books of Poltava oblast** were passed to ДАПО in spring 2025: write
  to the archive, not to the registry office.
- These books name people who may be living: births after about 1915 are read
  for the family's own question only and not published.
- A khutir was registered by the village council it belonged to in that
  year: find the council first (a council list, a memoir or a 1920s
  census list names it).

## Holodomor of 1932–1933: the memory book

The Poltava volume of the «Національна книга пам'яті жертв Голодомору» (2008) is
online as PDF: the site of the Holodomor Museum and
`archive.org/details/poltavska_obl` (1,200 pages, opened 22.12.2026). The first
has a broken text layer (letters come out as other signs), the second next to
none, so neither a search inside nor WebFetch finds a name, and an empty search
means nothing. Take the pages of the raion as pictures and read
them. For the deaths of those years look also for the death books of the civil
registry of the raion.

## Ostarbeiters, filtration files and displaced persons (1942–1950s)

Nearly five million people were deported from the USSR to forced labour
in the Reich, about half of them from Ukraine (Arolsen Archives,
22.08.2025). Sources by stage:
1. **Deportation (1942–1943):** lists made by village councils and labour
   offices under the occupation — look in the oblast archive's «Н» fonds
   (occupation administration) and in raion fonds; letters home.
2. **Work in the Reich and DP camps (1942–1950s):** Arolsen Archives
   online, `collections.arolsen-archives.org`, search by name: foreign
   workers registered by firms and health insurance, DP registration cards
   and CM/1 forms, emigration lists. A free written inquiry:
   `arolsen-archives.org/en/search-explore/inquiries`. Try German and
   Polish spellings of the name too (Шевченко → Schewtschenko,
   Szewczenko; Федір → Fedor, Feodor, Theodor).
   - **Search by the village too.** The search field also finds the birthplace,
     so people whose surname was written beyond recognition, and neighbours of one
     transport, come up. Try every German spelling: for Котельва «Kotelwa» gave
     268 rows, «Katelwa» 49 others, «Kotelewa» 14, «Kotelva» 7; for names in
     -ове and -івка try -owo, -owe, -owka, -iwka, -ewka.
   - Address: `collections.arolsen-archives.org/en/search?s=<word>`, a document:
     `/en/document/<number>`. Before reading a new list press «First page»: the
     site keeps the page number of the last search and shows an empty table.
     Dates in the index are month/day/year. «Reference Code» tells which list
     it is. «The service is unavailable» may last for hours: that is «не бачили».
   - **Name and surname may be swapped or cut short** on a card and in the
     index. When the usual order finds nothing, put the given name into the
     surname field and the surname (or its first letters) into the other; a
     German index of a book may file a person under the given name's letter.
     Log every form tried: they are the limits of the search.
   - **The online collection is not the whole archive.** When the cards name a
     town and an employer but stop there, the written inquiry may bring more.
     The inquiry page has moved before: if the address above does not open,
     find «Inquiry» from the archive's home page.
   - **After the town and the employer are known:** the death books of the
     German registry office (Standesamt) of that place, now usually in the
     town or state archive, give date, cause, birthplace and sometimes parents;
     deaths in air raids and in camps may be in separate volumes. Town archives
     (Stadtarchiv) keep lists of foreign workers by employer, hospital books and
     post-war registration lists. Find the archive by the town, read what it
     says about its «Zwangsarbeit» holdings, and prepare a short request in
     German for the person to send. Nothing found in one volume bounds only
     that town, period and volume.
   - A personal file or card may name the employer, the place of work and the
     parents and carry a photograph: open all its pages, one document at a time.
3. **Return and filtration (1945–1950s):** every repatriate was screened
   by the NKVD/NKGB. The filtration file holds a registration sheet,
   questionnaire, interrogation record and often an autobiography that
   names parents and siblings. About 1.37 million such files went from the
   SBU to central and oblast state archives in the 1990s (ГДА СБУ
   guide). FamilySearch collection «Ukraine, Soviet Population Filtration
   Records, 1943–1991» (5000364): 271,000 records from the Poltava, Kyiv,
   Khmelnytskyi and Kropyvnytskyi oblast archives, searchable by name
   (checked 21.12.2026; more archives to come). Arolsen holds the ДАКО
   (Kyiv) filtration files, not Poltava's. What reading them taught
   (22.12.2026):
   - **The index is wrong about places.** A town a hundred kilometres away stood
     there for a man of the right village. Never reject a namesake by the place
     in the index: open the scan first.
   - **A file is 6–11 images in a row; the index leads to one of them.** Go to
     the neighbours. The cover has the stamp «ф., оп., спр.»; in the
     questionnaire the item on close relatives (no. 25 in the files read) names
     parents, brothers and sisters with their addresses; the protocols repeat it.
   - **One person may stand in the index twice**, under two given names, when a
     protocol in the same file wrote another one. Signs: neighbouring images,
     the same year, village and patronymic. It is not a sister.
   - **Download is switched off by the contract with the archive.** Do not work
     around it: keep the crop and the link, and put the file, by the number on the
     cover, on the list for the archive request.
   - The index does not cover every file: a person who is not there is «не
     бачили», and the inventory of ф. Р-9106 or a request decides.
4. **Compensation claims (1990s–2000s):** former forced labourers applied
   to the Ukrainian National Foundation «Взаєморозуміння і примирення»
   with questionnaires and copies of documents. The foundation was ordered
   liquidated by Cabinet resolution № 455 of 27.04.2011; where its
   applicant files are kept now was not established (21.12.2026). Ask
   ЦДАВО before writing a request, and ask the family for its own copies
   (certificates, letters, payment papers).
Someone who stayed in the West after 1945 is in the DP and emigration
records (stage 2), not in a filtration file.

## Other online sources

- **Wikimedia Commons / Wikisource (uk)**: scanned cases of several
  oblast archives, among them ДАПО ф. Р-9126, ДАСО ф. Р-7720, ДАКО revision
  tales (ф. 280), ДАХО ф. 40 and some 1782 Chernihiv revisions.
  - **Go through the index, not the search.** Wikisource keeps a page per
    archive, fond, опис and case: `Архів:<архів>/<фонд>/<опис>/<справа>`
    (e.g. `Архів:ДАХО/40/110/162`), with years, page counts and links to the
    files; `Архів:Архіви` lists the archives. The wiki's own search often
    answers «too busy» (21.12.2026), and it finds only words of the title.
  - **Files** are PDF, named by reference: `ДАПО Р-9126-32-…`. List them with
    `commons_pages.py list "ДАПО Р-9126-32"`, save the pages needed with
    `commons_pages.py get` (`scan-transcribe`): a page as a picture weighs far
    less than the book.
  - The title and the index are volunteers' work: check the cover and the
    first page before citing the reference, place and year.
- **pra.in.ua** (3.9 million inhabitants born 1650–1920) and **shliakh.org**
  (152,000 people of 17th–18th-century documents; the Sloboda and Hetmanate
  regiments are still to be indexed): leads only, their coverage by place is
  not published. The 1897 census catalog `metrics.tilda.ws/perepis1897` has
  nothing for the Poltava governorate.
- **Інститут історії України** (resource.history.org.ua): published
  sources, e.g. «Генеральне слідство про маєтності Ніжинського полку
  1729–1730» (Василенко, 1901) — estates, not rank-and-file names.
- **WWI**: gwar.mil.ru — casualty cards, loss lists (birthplace given).
- **WWII**: pamyat-naroda.ru, obd-memorial.ru, podvignaroda.ru (on
  22.12.2026 pamyat-naroda.ru showed a robot check: the person opens it
  themselves). Did not work that day: memory-book.com.ua (the host says that
  the site is unavailable) and the Poltava «Книга Пам'яті» on histpol.pl.ua
  (invalid certificate: do not go past the browser's warning). Forced labour and filtration: «Ostarbeiters,
  filtration files…» above.

## Access notes for the agent

- Sandboxed shells usually cannot download from these hosts; read
  scans through the browser (screenshots + zoom) or WebFetch where an
  image URL is public. The exception is Wikimedia Commons: where the shell may
  reach commons.wikimedia.org, `commons_pages.py` saves the pages as files,
  and several readers can then work without a browser. If the host is closed
  there, the person can run the script on their own computer.
- Record every location as: archive, ф.-оп.-спр., арк./image number,
  DGS (if FamilySearch), direct link. A finding without a location is
  not usable.
- Some sites refuse automated fetching (robots rules or errors):
  `archives.gov.ua/um.php`, `reabit.org.ua`, `poltava.archives.gov.ua`
  (its catalog PDF was read only up to the letter Д),
  `undiasd.archives.gov.ua`, `daso.archives.gov.ua` and the Archive of
  National Memory's form (21.12.2026). Open them in
  the browser; a refused WebFetch says nothing about whether the page
  exists.
- **Public APIs** (no login; WebFetch or one `curl` loop, never the
  person's session): Duck Inspector (above), MediaWiki `api.php` of
  Wikimedia Commons / Wikisource and of «Открытый список»
  (`ru.openlist.wiki/api.php`, with `opensearch`). The other databases
  here — FamilySearch, the martyrology, reabit, Memorial, Arolsen — are
  searched through their normal pages only.

## Other regions — checked last (ДАКО, ЦДІАЛ, ДАЧО)

For Poltava-region research these archives come last: open them only when
the place lay in their governorate in the period of the question, or a
record shows the family moved there.
- **ДАКО** (Kyiv oblast): revision lists of Kyiv governorate villages
  (Cherkasy region before 1932); its ф. 280 revision tales are scanned on
  Wikimedia Commons / Wikisource. Places of the old Pereiaslav povit of
  the Poltava governorate now lie in Kyiv oblast: check ДАПО and ДАКО.
- **ЦДІАЛ** (Lviv): Galicia only (Austrian until 1918).
- **ДАЧО** (Chernihiv): the worked example below, from the plugin's first
  research case.

## Worked example: ДАЧО — State Archive of Chernihiv Oblast

Use these facts only for places of the former Chernihiv governorate.

- Digital repository ("хмара"): `y2lmcmetyxjjaa.cg.gov.ua` — a folder
  listing behind **Cloudflare**: it opens only in the browser; WebFetch and
  shell downloads fail (checked 16.11.2026). Large images take 3–5 s.
  Folders:
  - `!_ОПИСИ` — scanned **описи** (finding aids). Typewritten описи have no
    text layer: search them by paging, not by Ctrl+F.
  - `!_СПРАВИ (оцифровані ДАЧО)` → `1_Давніх актів` (pre-1917 fonds, e.g.
    132, 152, 185, 679, 805) and `2_Нових актів` (Soviet fonds, e.g.
    Р-4609, Р-8840). **The archive's own scans** — many of these cases are
    neither on FamilySearch nor in Duck Inspector, so check this folder
    before writing «онлайн немає». File path pattern:
    `…/Фонд 132/Ф.132 Оп.2 Спр.348/Ф.132 Оп.2 Спр.348_00001.jpg`; some
    cases are named after the FamilySearch film
    (`804-03494474-l-a-w-152-1-154`).
  - `!_СПРАВИ (оцифровані ГТ Family search)` (and `… 2023-2026`) — copies of
    FamilySearch films, sorted by DGS.
  - «Каталог метричних книг» (which church, which year, which справа, and
    whether it survived), «Науково-довідковий апарат», ordering info.
  - The folder name is the only title; open the cover image before relying
    on it (152-1-154 turned out to be Березна, not Борзна).
- Key fonds for the Chernihiv governorate (Chernihiv only):
  - **ф. 679** Chernihiv Spiritual Consistory — metric books (оп. 10 for
    1880s–1910s of many districts; оп. 1, 4, 9, 14 older), confession
    registers (сповідні розписи), 1782 clergy revision (оп. 5).
  - **ф. 132** Treasury Chamber (казенна палата) — revision lists
    (ревізькі казки) 1795–1858 for the governorate, tax books.
  - **ф. 805** Borzna district treasury — revision lists of Borzna
    district 1816–1858; **ф. 805–820** series also includes volost
    administrations (check the опис).
  - **ф. 133** Noble deputies' assembly — noble genealogies only.
  - **ф. 185** — post-1861 lists of former serfs by landowner.
  - **ф. Р-8998** etc. — Soviet civil registry (ЗАГС) 1919–1930s.
  - **ф. Р-8840** (case files of the repressed, оп. 1–3) and **ф. Р-4609**
    (gubernia revolutionary tribunal, 1919–1922) — arrest files with a
    questionnaire that lists the family. Find the case number first in the
    regional volume of «Реабілітовані історією»; only part of the cases is
    in the cloud, the rest are ordered.
- Practical rule: open the **опис** (finding aid) before concluding that
  something is missing — FamilySearch catalog titles are sometimes wrong
  (e.g. Borzna Troitska "1887/1888" were in fact 1877/1878).
