# The record is not where it should be

Use this when a birth, marriage or death was looked for in the expected
parish and years and did not turn up. A long row of years read proves only
that the event is not in *those pages*.

## Before going anywhere else

1. **Write down what was really covered**, in the search log
   (`searchlog.py`, sheet «Журнал пошуків»): church, years, sections
   (births / marriages / deaths), images read, pages that could not be read,
   roles the index covers. Missing years and torn pages are a gap, not an
   answer.
2. **Check the window.** Bounds that hold: the parents' marriage, brothers'
   and sisters' births, ages in later records (±2 years, often rounded). None
   is firm: a child may be born before the marriage, and an age may err either
   way.
3. **Check the reading.** The surname may be there in another spelling: search
   the transcriptions with `search_texts.py` (`metric-index-search`), and the
   index by the father's name and patronymic without the surname.

## Where else, in this order

Take only the steps the case gives a ground for, cheapest first. Stop at the
first one that answers.

| Step | Why the record may be there | Ground needed |
|---|---|---|
| 1. The end and the margins of the same book | Late entries, entries added after the year's total, corrections | always |
| 2. The second copy of the year | The parish kept one copy, the consistory another; a page lost in one may survive in the other. Look in the consistory fond and in the archive of the old governorate | a year or section missing or unreadable |
| 3. Other churches of the same village, and the church its khutir belonged to | Large slobodas had several parishes; khutirs changed parish | the village had more than one church, or the family lived on a khutir |
| 4. Neighbouring parishes | The nearest church, a closed church, a flood or an epidemic | a parish guide or a map of the period |
| 5. The bride's parish | The wedding was usually held where the bride lived | a marriage is sought; the bride's village is known or can be guessed from godparents |
| 6. Where the mother's relatives lived | A first child was often born at the mother's parents' | a birth is sought; the mother's origin is known; no earlier child is known (say that this is a guess: two years after the wedding there may have been one) |
| 7. Premarital inquiries (обшуки) and the confession register of that year | They name the couple, or show the family present and the child's age | a marriage or a birth is missing |
| 8. A late, restored or court-ordered registration | After 1919 births were registered years later; after the war burnt books were restored («поновлені» books), sometimes under another year or raion | years 1917–1950 |
| 9. The books of the former volost or raion centre, and of a neighbouring raion now in another oblast | In 1918–1930s the village belonged to another volost, raion or okruha, and the books stayed with that office | the jurisdiction for the exact year is known («place» section of the source map) |
| 10. Where the family served, worked or fled | Army, factory, resettlement, exile, evacuation | a document that names the place |

A step without a ground goes to «Відкладені напрями» of the note with the
condition that would reopen it.

## Indirect bounds when the record is gone

- A remarriage that calls someone «вдова» or «вдівець» puts the first
  spouse's death before that day. Make sure which spouse is meant.
- «У крестьянина N» in a child's death entry does not say that N is alive;
  «умершій» missing before a name proves nothing by itself. A person who acts
  — stands as a godparent, signs — was alive that day.
- Missing from a later household list means missing from that list. It is not
  a death.
- A child born after the supposed death of the father does not disprove the
  death; compare conception, birth and registration dates.

## What to write

An earlier reading that found nothing but has no control goes into the log as
«не бачили», with what it does not cover.

«Не знайдено» names the churches, years, sections and images covered, the
gaps, and the steps of the table that remain. Never «не народився тут» or
«не помер у цій парафії». A range of years taken from ages is «гіпотеза» with
its ground.
