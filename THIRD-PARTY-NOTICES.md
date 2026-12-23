# Чужі матеріали, використані в плагіні

## genealogy-kit

Набір Андрія Поповича для дослідження родоводу з AI-агентом, версія
4.1.0-pilot: https://github.com/AndriiPopovych/genealogy-kit, сайт
https://rodovid.popovych.dev. Ліцензія MIT.

Звідти від версії 0.9.0 взято ідеї, пристосовані до наших рівнів і
Excel-файлів; код і тексти написано заново:

- окремі оцінки прочитання, тотожності й спорідненості, походження
  відомостей, залежні твердження після виправлення (`evidence-ledger`);
- завдання «розбіжність двох читань» і «чи це та сама людина»
  (`agents/evidence-verifier.md`);
- частина правил читання (порівняння з почерком писаря, граматичний
  суб'єкт, продовження на іншому аркуші, заборона домальовувати літери) і
  правил зупинки (`scan-transcribe`, `rodovid-case`);
- склад родинного видання: звіт, велике дерево, інтерактивна сторінка
  (`family-report`).
- від 0.12.0: читання книг РАЦС 1920–1940-х, сповідних розписів і ревізій,
  хто говорить у слідчій справі (походження «слова у справі»), стан роботи
  одним словом і погляд назад під час пошуку, сценарії про старі нотатки, чуже
  дерево й змінений шифр, таблиця «питання → запис».

Від версії 0.10.0, так само без копіювання коду й текстів: перше інтерв'ю з
родичами (`relatives-interview`), завантаження сторінок із Вікісховища
(`commons_pages.py`), вигадані справи для перевірки поведінки агента
(`evals/`).

Текст ліцензії набору:

```
MIT License

Copyright (c) 2026 Andrii
Copyright (c) 2026 new-research contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## ex-ussr-kinship-research

Набір Дениса Ширяєва (Denis Shiryaev) для пошуку рідні в колишньому СРСР,
версія 1.81.0 (коміт 986e8b2):
https://github.com/DenisSergeevitch/ex-ussr-kinship-research. Ліцензія MIT.

Звідти від версії 0.10.0 взято ідеї, пристосовані до наших рівнів, Excel-файлів
і Полтавщини; код і тексти написано заново:

- каталог джерел таблицею, яку можна запитати за місцем, роками й видом
  запису, і частина адрес у ньому (`source-map-ua`, `sources.tsv`); сторінки
  перевірено окремо, неперевірені позначено «не відкрито»;
- журнал пошуків із межами «не знайдено» (`searchlog.py`);
- порядок перевірок, коли запису немає в очікуваній парафії
  (`rodovid-case`, `missing-record.md`); зниклі хутори й перекручені назви
  (`source-map-ua`, `places.md`);
- запитання до родичів без підказок і робота з родинними фото
  (`relatives-interview`);
- нечіткий пошук імені в розшифровках (`search_texts.py`), експорт GEDCOM
  (`gedcom_export.py`), стовпець багатьох сторінок на одному аркуші
  (`column_strips.py`);
- правила для збігів ДНК (`evidence-ledger`, `dna.md`).
- від 0.12.0: погосподарські книги сільрад як вид запису, указ 1944 року про
  прізвище дитини, документи цивільного життя ХХ століття, переставлені ім'я
  і прізвище на німецьких картках, Standesamt і міські архіви.

Текст ліцензії набору:

```
MIT License

Copyright (c) 2026 Denis Shiryaev

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## open-genealogy-harness

Набір для дослідження родоводу, автор gutshotexist (коміт d2960fe):
https://github.com/gutshotexist/open-genealogy-harness. Ліцензія Apache 2.0
(https://www.apache.org/licenses/LICENSE-2.0).

Звідти від версії 0.13.0 взято ідеї з методики (`docs/methodology.md`); тексти й
код написано заново, жодного файлу не скопійовано:

- два проходи по блоку парафії, межі блоку, двори без прізвища; стани окремими
  блоками; обидві половини розвороту ревізії; порівняння двох ревізій таблицею
  (`scan-transcribe`, `reading-guide.md`; `agents/scan-reader.md`);
- стан «точну адресу знайдено, потрібен вхід чи оплата» (`sourcemap.py`).

Обхід перевірок «я не робот» (CapSolver, CamoFox) не взято.

## imennyk

Набір для індексування записів, автор solvek (коміт f155648):
https://github.com/solvek/imennyk, Copyright the Imennyk contributors.
Ліцензія Apache 2.0 (https://www.apache.org/licenses/LICENSE-2.0).

Від версії 0.13.0 взято спостереження про будову сторінок ревізій і актів
РАЦС (`references/document-types/`): зворот акта на наступному знімку,
нумерація за сільрадами, другий примірник, рядки-заголовки в ревізії, збіг
підсумків, який не доводить імен. Тексти написано заново.

## chytalnia і genealogy-mcp

- «Читальня» проєкту «Місток»: https://github.com/mistok-wiki/chytalnia. Від
  версії 0.13.0 взято правила пошуку в LIBRARIA (`source-map-ua`,
  `archives.md`, «Old newspapers»), переказані своїми словами.
- genealogy-mcp: https://github.com/igormel81/genealogy-mcp. Від версії 0.13.0
  взято ідею дати за церковним святом і буквених чисел (`old_dates.py`); перелік
  свят і код свої.

Обидва під ліцензією MIT, текст якої наведено вище:

```
Copyright (c) 2026 Volodymyr Stetsenko
Copyright (c) 2026 Igor Melnikov
```

## Сервіси й дані, які плагін лише називає

- Корені: https://github.com/undead404/koreni, дані під ODbL, код під MIT. У
  плагіні даних немає, є лише опис і одна адреса справи з таблиці.
- Нишпорка: https://github.com/SERGIUSH-UA/nyshporka, AGPL 3.0. Коду й текстів
  звідти немає; з довідника взято лише номери двох фондів ДАПО (Р-3465, Р-3749).
- Предок: https://github.com/solvek/predok, MIT. Адреси сервісів.
