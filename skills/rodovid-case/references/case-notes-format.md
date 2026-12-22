# Case notes format

One markdown note per working session or sub-question, kept in the
person's project (or files) so the next session starts where this one
ended. Title: `<Лінія/місце> — <питання або знахідка> (<дата>)`.
The evidence ledger (xlsx) is saved next to it with the same title stem.

```
# <Лінія> — <питання> (<DD.MM.YYYY>)

<дата> · <хто> · продовження нотаток «…» (не повторювати перевірене там)

Стан: <продовжуємо | чекаємо на вас | вперлися в ліміт | лишилося малокорисне>: <одне речення: що саме>

Позначки: скан — відкрито зображення; індекс — лише індекс; перевірено —
незалежно перечитав верифікатор на іншій моделі (або людина). Рівні: підтверджено /
ймовірно / гіпотеза / не знайдено — інших немає.

## Головне
1. <знахідка або висновок, з рівнем і посиланням>
2. …

## <Підпитання>
| Хто | За записом (дослівно) | Скан / індекс | Джерело |
|---|---|---|---|

Висновок: <ланцюг доводів>; рівень: <гіпотеза/ймовірно/підтверджено>.

## Аномалії й суперечності
| Запис | Що не сходиться | Як пояснити / що перевірити |

## Відкинуті кандидати
| Хто | Чому не він | Джерело |

## Виправлення
| Дата | Рядок | Було | Стало | Чому | Що переглянуто |

## Перевірка
| Запис | Перший читач | Верифікатор | Збіг? |
Що не перевірено і чому (немає браузера, агент недоступний тощо).

## Реєстр доказів
<таблиця з ledger.py export-md>; файл: <назва>.xlsx

## Карта джерел (оновлення)
| Справа | Що | DGS / посилання | Стан |

## Що лишилося
**Онлайн:** - [ ] … (з номерами знімків, де зупинились; які пошукові
запити не завершено)
**Запит до архіву:** 1. …

## Побічні зачіпки
(не головна лінія; беремо по одній, коли головну закінчено або вона стоїть)
| Хто | Можливий зв'язок | Що вже є (посилання) | Наступний крок | Чи веде до найдавнішого предка |
|---|---|---|---|---|

## Відкладені напрями
| Напрям | Чому відкладено | Що поверне до нього |
|---|---|---|

## Дерево
<що змінено за згодою / що можна змінити — лише перевірене або з позначкою «гіпотеза»>
```

Rules: every factual line has a source (ф.-оп.-спр., image, link);
corrections to earlier notes go in a «Виправлення» section, never by
silently rewriting old notes; record decisions the person made
("закрито: не шукати далі …") so future sessions respect them.

## The state line
One of four, so that whoever opens the note sees at once whose move it is:

- **продовжуємо** — useful steps are left that need nobody's answer; name the
  first one. The next session starts with it.
- **чекаємо на вас** — the next step is the person's: a choice, a sign-in, a
  comparison of a fragment, a talk with a relative, sending a request. Say
  exactly what, and what goes on meanwhile if anything can.
- **вперлися в ліміт** — a site's limit, a robot check, the session's or the
  week's budget stopped the work. Say where it stopped (source, image, query)
  and when it can go on.
- **лишилося малокорисне** — what is left online is unlikely to answer the
  question (far parishes, unindexed volumes with no reason to open them). List
  it in «Відкладені напрями» with what would bring it back; the main way on is
  the archive request or a relative.

Do not write «завершено» while a step that could answer the question is open.

## A look back during a long search
After every three or four blocks of search or reading, and whenever two blocks
in a row gave nothing new, stop and write three lines into the note (not into
the conversation only):

1. **What gave new leads** since the last look, and what gave none.
2. **Which assumption could be hiding the record**: the spelling, the parish,
   the confession, the year range, the father's name, «she was born where she
   lived», one church per village. Name the one you would bet against.
3. **What changes**: the next block, or a different source, or stop with the
   state «лишилося малокорисне».

A look back is not a new check of what is settled: closed questions and
verified readings stay as they are.

## Starting from old notes
The note is the state; do not redo what it records. Take as done every search
row with its limits and every reading with its check; reopen one only when a
new fact contradicts it, the old row has no limits («не знайдено» with no
place or range), or the person asks. Say in the first message what you took
as done and what you will do, in three or four lines. If an old note cites a
reference that the catalogue no longer knows, it is a changed number, not a
lost case (`source-map-ua`, `references/archives.md`, «A reference that
changed»).
