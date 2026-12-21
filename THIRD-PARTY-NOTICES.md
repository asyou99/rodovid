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
