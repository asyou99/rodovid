# Vanished khutirs and distorted place names

Use this when a place is not on today's map, not in the catalogs, or is
written so that several villages fit.

## 1. Fix the place in its year

For every event write: date → village or khutir → parish → volost → povit →
governorate; after 1919: village council → volost or raion → okruha → oblast.
Raions and okruhas changed in 1923, 1930 and 1932 (`archives.md`). A raion that
is not on the map was merged, not misspelt.

**Former names first.** Before the first search find out what the place was
called earlier (Wikipedia, «Історія міст і сіл», the handbooks of 1946–1947, the
catalogs of metric books) and write down every name with its years. Villages were
renamed in the 1920s–1960s and after 2016. A search under today's name that gives
nothing is repeated under the old one before anything is concluded; the note and
the search log keep both.

Same-named villages are told apart by neighbours, river, parish, povit and
estate taken together, never by the name alone.

## 2. A khutir that is gone

Khutirs were moved into villages in the 1930s–1950s, flooded by the Dnipro
reservoirs (Kremenchuk from 1959, Kakhovka from 1955), or renamed. Look in:

1. **The parish guide**: the catalog of metric books of the Poltava governorate
   lists the khutirs of each parish as of 1902 (`archives.md`, ДАПО).
2. **Lists of settlements** for the nearest year: governorate lists of the
   1850s–1860s, volost lists of 1885–1912, lists of the 1920s and the 1926
   census, administrative handbooks of 1946 and later. A place missing from one
   list may be in the next: write which lists were read.
3. **Maps of the period**: Schubert's three-verst map (from 1846 on), Red Army
   maps (1920s–1940s), German aerial photographs (1941–1944). Find the khutir
   by its neighbours and the road or stream, then mark the spot on today's map.
4. **The village council** it belonged to: its fond in the oblast archive, and
   the case titles in `searcharchives.net.ua`.
5. **People**: whoever remembers the name (`relatives-interview` skill), and
   the family's own plans and drawings.

The khutir's people are in the books of its parish church, later of its
village council. The spot on the map is `гіпотеза` until a document or two
independent accounts agree on it.

## 3. A distorted name

Sounding alike is not enough. Do it in this order:

1. **Keep the word as written** («так у документі») beside your reading. Look
   at the scan: is it the clerk's spelling, or a misreading by the index?
2. **Collect other spellings from the same unit**: other people of the same
   volost, the same clerk, the same list. Ten cards copied from one list are
   one spelling, not ten.
3. **Compare with a list of settlements** of that povit or volost for that
   year. The candidate must have existed there then.
4. **Name the change** that leads from the candidate to the written form:
   Russified («Опішня» → «Опошня»), і/и/ы and г/ґ, letters alike by hand
   (т/п/н, и/н, ш/щ, к/ш), a lost Велика / Мала / Нова / Стара, -івка / -овка /
   -евка, two words run together. If the change has to be invented, the
   candidate is wrong.
5. **Convergent spellings decide.** Several independent forms that differ in
   different ways and point to one listed place are strong; one form that fits
   three villages is weak: keep all three.
6. **Test the candidate**: look for the family in its parish books. Until it is
   found there, the identification stays `гіпотеза`. If it is not found, only
   that candidate is weakened.

Write the candidates tried and the lists read into the search log
(`searchlog.py`); when a place name turns out to be another village, mark the
earlier searches with `searchlog.py redo --text "<old name>"`.
