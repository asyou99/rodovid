# Reading 18th–19th century Ukrainian church and census records

## Script and orthography
- Pre-1918 Russian: ѣ (=е), і (=и before vowels), ъ at word end, ѳ (=ф),
  ѵ (=и). Which spelling to write where — modern in index workbooks, the
  record's letters in ledger transcripts and quotations — is fixed in
  `schema.md`, «Spelling».
- 18th-century hands: titlo abbreviations (сн҃ъ = сынъ, дщ҃и = дщерь,
  іѡаннъ), superscript letters (о҃, вдова → "вдва"), Cyrillic numerals
  (а=1, в=2, г=3, д=4, є=5, ѕ=6, з=7, и=8, ѳ=9, і=10, к=20, л=30, м=40,
  н=50, ѯ=60, ѻ=70, п=80, ч=90, р=100; ҂ before a letter = thousands).
  `old_dates.py number ҂аѱѯє` (in `metric-index-search/scripts`) adds them up
  and refuses a combination that cannot be a number: a sign of a misreading.
- Months: "генварь" = январь; dates are Julian (Old Style). Do not
  convert unless asked; say "ст. ст." when giving them.
- **A feast or a weekday instead of a date** («на Покровъ», «въ неделю»):
  `old_dates.py feast Покрова 1893` gives the day in both calendars with the
  weekday. A weekday beside a date checks the reading of both; if they do not
  agree, read the date, the month heading and the year again.

## Layout of a metric spread (1830s–1918 printed forms)
- Births: left page — counters мужеска / женска пола, month and day of
  birth and baptism, child's name; right page — estate and names of
  parents, faith, godparents, who baptized. Read both pages of one row.
- Marriages: number, date, groom (estate, name, faith, which marriage,
  age), bride (same), who married them, guarantors for each side.
- Deaths: counters, dates of death and burial, estate/name (children as
  "<father> сын/дочь <name>"), age, cause, who buried.
- Each month ends with "Итого в <месяце> родилось мужеска пола N, женска
  M" — use it to check you have every record.
- Refilmed spreads ("INTENTIONALLY REFILMED") and "SOILED DOCUMENT"
  labels are filming artefacts; note them, do not create records twice.

## Soviet forms (ЗАГС books, files, cards)
- **A ЗАГС entry takes a whole page, often both sides.** Birth: number and date of
  the entry, child's surname, given name, patronymic, date and place of birth;
  father and mother each with surname, name, patronymic, age, nationality, work
  and address; who reported it; the number of the certificate. Read the place on
  the back too. Marriages give the surnames before and after, deaths the age,
  the cause and who reported.
- **Two dates.** The date of the entry and the date of the event are different
  things; in a restored entry («поновлений», «восстановленная») they are decades
  apart. Look for this mark and for the ground of the restoration in the margin.
- **Numbers run on through boys and girls**, by village council and year, not
  apart as in a metric book. An index hit shows the number, not the page.
- **Fields that point to other records** (birth entries of the 1920s–1940s):
  «скільки років у шлюбі» / how long the parents have lived together gives the
  year to look for their marriage; «котра дитина», «скільки народилося /
  скільки живих» says how many brothers and sisters to look for. Copy the
  wording: the count may be of this mother, of this marriage, or of the living
  only, and a number alone dates no sibling. A marriage entry often has the
  exact birth dates of both; a death entry may list the living relatives and
  name who reported it (it may be a hospital, not kin).
- **Alphabetical journals (алфавітні книги).** Some raion offices kept an index
  to their acts by first letter. It gives the act number and the date of
  registration when the book itself is hard to reach; it is not the act. Find
  out first which office, years and kinds of acts the volume covers, and how
  entries are ordered inside a letter (usually by date of registration). Look
  under the mother's and the stepfather's surname too.
- **The front of an act is not always the even image.** When reading every
  second image, check the act numbers: after a new gathering the front may move
  to the other half. Count acts read, not images, and do not take the last act
  number for the number of acts in the copy.
- **The back of an act is on the next image.** In a book of forms filmed as
  spreads the front of act N is on the right, and its back (work, address,
  documents shown, signatures) on the left half of the next image; the left
  half you see beside it belongs to the act before. Never join the two halves
  of one image without checking the numbers.
- **The number of an act needs its council.** Numbers begin again at 1 for each
  village council of the raion: cite «сільрада, № акта, рік». The contents page
  («Зміст») gives the councils with their sheets; an act missing there may be
  bound elsewhere in the volume. A book marked «другий примірник» may repeat
  the acts of another case: compare the first and last act before reading it.
- **Forms from about 1949** ask for the year and place of birth of the bride
  and groom in the place of the age: read that field first.
- **The heading «сільрада» covers its khutirs and small villages.** If the
  village has no book of its own, look in the book of its council, of the old
  volost centre or of the raion office (`missing-record.md`, step 9).
- **The signatures** of parents and witnesses are the person's own hand: save the
  crop for the family.
- **A file (filtration, criminal case) is one document of many pages:** cover with
  ф.-оп.-спр., questionnaire, autobiography, protocols, a photograph. Read the
  cover for the reference and the item on close relatives first. For every
  statement you copy, note the leaf, **who speaks** (the person, a witness, the
  investigator, the court), the date and the kind of paper: these go into the
  ledger as «слова у справі» (reasoning pattern 18). A protocol is the
  investigator's wording of an answer; the person's own hand is in the
  questionnaire, the autobiography and the signatures.
- **German cards and lists:** the birth date is day.month.year; the birthplace is
  written by ear (Kotelwa, Katelwa); «gest.», «verst.» died, «led.» single,
  «verh.» married, «Arbeitgeber» employer, «Einsatzort» place of work. The back
  of the card and the other papers in the file may have another date: write each.

## Confession registers and revision lists
- **Two passes over the block of a parish or village.** First read it whole and
  write down its edges: first and last leaf, and what stands before and after.
  Then go through it for the question: the surname in its variants, **households
  with no surname** whose names and ages fit, widows, people moved from one
  household to another, notes of departure. In lists of the 18th century the
  surname of the very household you need is often not written, so a pass by
  surname alone gives «не бачили», not «не знайдено».
- **Estates stand in blocks of their own.** Cossacks, посполиті, a landlord's
  and the state peasants of one village are written apart, sometimes in
  separate files. A family missing from one block has not been looked for in
  the village until the others are read too: they changed estate.
- **Both halves of a revision spread are one record.** Men are on the left,
  women on the right, matched by the family number, not by height; a woman's
  row says whose wife or daughter she is. Read the age at the last revision,
  the age now and the reason of departure. A row like «Луки Демянова сыновья:»
  is a heading that names the father, not a person. The age then plus the years
  between (7 or 8 from 1850 to 1857–1858) checks the digits.
- **Totals that agree do not prove the names.** They count heads: every name is
  compared with the scan apart from that.
- **A line struck out of a household** is not a death. Look for the family in
  the section of military men («воинские», «солдатские жены и дети») of the same
  register: a recruit's wife and children were written there without him.
- **Small children may be missing by rule.** Before reading a child's absence
  as «not born yet» or «died», see how this register writes children of that age
  in other households.
- **The household number** may stand at fixed steps of the count of men, not at
  the start of each family. Find the edge of a family by the words («сын его»,
  «жена его», «вдова») and by the numbering of persons; a number alone neither
  splits nor joins families.
- **A revision file may be bound by the day each return was handed in**, villages
  mixed, no contents. Go by the title of each return (village, owner, date):
  read the headings first, and keep the images whose heading you did not see
  outside «не знайдено».
- **Peasants without surnames** (to the 1810s and later): start from the latest
  list where the family is certain and go back by the age «по прошлой ревизии»,
  the members and their ages, and the notes of arrivals and departures; check
  the owner and the village part at every step. Put the two lists side by side
  in a small table: name, age then, age expected, age found, brothers and
  cousins of one grandfather, owner, household number. Such a link rests on several
  signs together and keeps its other candidates.
- **Supplementary revisions** (додаткові ревізькі казки) lie after the main one
  or in their own file: people who were missed, moved or freed.
- **An age gives two years.** Someone aged A in year Y was born in Y−A−1 or
  Y−A (32 in 1850: 1817 or 1818). Two lists agree when their pairs overlap;
  write the age as it stands.
- **Stillborn children and infants who died at once** are in the births
  («мертворожденный»): count them into the family.

## Names and surnames
- Patronymic forms: "Антониев" = "Антонов" (Антон/Антоний); feminine
  "Антонова", "Данилова". Patronymic = father's given name — use it to
  connect generations.
- Feminine surnames: -ова/-ева/-ина ("Хоменкова", "Мисюрина" from
  Мисюра); widows -иха ("Грушукиха"); unmarried "девица".
- The same surname varies across books and priests: Грушук / Грушак /
  Грушач / Грушун; Бугай / Бугаенко; Шульга / Шулга / Шуга. Record what
  is written; link variants in the notes, not by silent normalisation.
- Church vs. vernacular names: Иоанн/Іван, Иаков/Яків, Феодор/Федір,
  Адария/Одарка/Дарія, Параскева/Параска.
- Misreading traps: А/Л/Д, И/Н/П, ш/щ/т in cursive, и/н; "Аврамиев" vs
  "Афанасьев" (a real case that rewrote a branch until re-read on a better
  scan). Re-read any patronymic that decides a link.

## Estates and ranks (Звание)
козак/козачка, малороссийский козак, мещанин, купец, крестьянин
(собственник, казенный, помещичий), солдат, запасный/отставной/билетный
рядовой, унтер-офицер, фельдфебель, дворянин, почетный гражданин,
"корнетский внук" (descendant of Cossack officers). Estate is part of
identity: two "Яков Антониев" with different estates may be different men.

## Deciding a doubtful word
- **Compare with this scribe, not with print.** Find two or three clear
  words by the same hand on the same page that contain the doubtful letter
  or digit (a month, an estate, a common name) and compare the strokes.
  Likeness to a printed letter, or to a name you expect, is weaker than
  that. Write in the note which words you compared with.
- **Whose action, whose relative?** Before writing down who left, died,
  married or is whose child, find the grammatical subject of the verb and
  the noun that «его», «ея», «их» and «онаго» stand for; check the case
  endings. In a sentence of the kind «Петръ … а жена его покинула» it is
  the wife who left. If a pronoun fits two people, keep both readings.
- **Look over the edge of the page.** A household, a sentence or a table
  row may go on over the leaf: read the next page before saying where a
  family ends or that a father is not named. The month of an entry often
  stands higher up or on an earlier page: with only «12 / 14» in the row,
  do not give a full date until you have found the month heading, and name
  the image where it stands.
- **Words of kinship in a fast hand** are the easiest to misread and change
  the family: «снъ» dropped, «з синами» read as «зять», «братъ» for «зять»,
  «вдова» for a name. Read such a word again on a larger crop of that line
  alone, with the line above and below, before a link rests on it.
- **An ending is not a surname.** «Петровъ», «Иванова» may be a patronymic.
  Write «прізвище: не вказано» rather than turning it into a surname.
- **The father may stand before or after the child.** «Петра Бугая сн Федор,
  понял себе девицу Марію Ивана Сороки дочь» is Федор, son of Петро Бугай, and
  Марія, daughter of Иван Сорока; «Марія дочь Ивана» is the same order as a
  modern patronymic. The genitive («Петра», «Ивана») is the father or the
  husband, the nominative or accusative the person of the entry. In Ukrainian
  books «Ковалівна», «Шульжівна» is an unmarried daughter of Коваль, Шульга: the
  surname, not the father's given name.

## Image quality
- Look for a better original first: another filming, the archive's own
  scan, the second copy of the book (church and consistory).
- Turning, contrast, cropping and plain enlargement are fine; check a
  disputed stroke on the untouched image.
- **Never use generative restoration, letter completion or AI
  super-resolution as grounds for a reading.** They draw plausible strokes
  that are not on the paper. If the person sends such a picture, say so and
  read from the original.
- When several attempts at one poor image give nothing, stop: what is
  needed is another copy or another record, not another attempt.

## Cross-checks that raise confidence
- Surname of a bride confirmed by a guarantor with the same surname and
  patronymic (likely brother).
- Same godparents for several children → same family.
- Ages across records consistent within ±2 years (ages were often
  rounded).
- Monthly totals match the number of records read.
