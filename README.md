# Kazakhstan Power Sector Principles Framework (KZPS DPF)

**v0.4-seed · Research preview · 11 December 2026**

An independent, Russian-language research framework for analytical work and digital decision support in the electricity sector, with a separate Kazakhstan regulatory profile. Grounded in the [FPF Library](https://github.com/ailev/FPF/tree/21e22aa1bf4ee869b829f212c303137fdbbd6422). Eight candidate patterns; no formal admission, engineering certification, or endorsement by FPF authors or any electricity-sector organization. Not an operational guide, regulatory interpretation, or authority to control a power system.

## Назначение

Исследовательская помощь аналитикам и архитекторам: квалификация данных, сравнение моделей и сценариев, проверка оснований решений и причинных эффектов. Применять только на разрешённых материалах; все демонстрационные значения синтетические. Профессиональная, правовая и инженерная пригодность не подтверждена. Не использовать для оперативного управления или официальных расчётов.

## С чего начать

Аналитик получает проверяемый результат для конкретного вопроса, а не инженерное разрешение. Сначала используйте готовое пригодное заключение; если его достаточно, повторный метод не нужен.

| Вопрос | Первый результат | Если основания не хватает |
|---|---|---|
| Можно ли сравнить два показателя? | Установить объект, единицу, период, версию и назначение (MET). | Вернуть известную часть и точный пробел. |
| Можно ли сложить мощности или сравнить ремонтные варианты? | Выяснить условия возможности, модели и сценария (GEN, NET, MNT). | Запросить заключение о совместимости для той же версии. |
| Почему изменился остаток? | Различить измерение, баланс и возможные причины (MET, BAL, LOS). | Отделить наблюдаемую разность от причинного объяснения. |
| Улучшение прогноза дало выгоду? | Сравнить ошибку, использование, позицию и расчёт (FOR, MKT). | Не приписывать прогнозу неподтверждённый эффект. |

Начните со [сквозного разбора](WORKED_CASE.md) или [короткой памятки](COMPACT_GUIDE.md). Путь к первым выводам — [архитектура](01_ARCHITECTURE.md#12-методологический-синтез-c39433--получение-и-пересмотр-обоснованного-вывода). Исследовательские примеры не дают полномочий на управление системой.

## Восемь паттернов-кандидатов

| PatternID | Метод |
|---|---|
| EPS-GEN.01 | Квалификация возможностей генерации |
| EPS-NET.01 | Достаточность модели для принимающего вывода |
| EPS-MNT.01 | Сопоставление ремонтных сценариев |
| EPS-FOR.01 | Ценность прогноза для решения |
| EPS-MET.01 | Квалификация измерений и учёта |
| EPS-BAL.01 | Квалификация баланса и отклонения |
| EPS-LOS.01 | Потери и причины их изменения |
| EPS-MKT.01 | Связь учётного результата с обязательством |

## Документы

- [Единая читательская редакция](KZ-Power-Sector-Principles-Framework.md)
- [Архитектура](01_ARCHITECTURE.md) · [Тела паттернов](02_PATTERNS.md)
- [Профиль Казахстана](03_KZ_PROFILE.md) · [Источники и закреплённая версия FPF](04_SOURCE_INDEX.md)
- [Программа пилота](05_PILOT.md) · [Результаты авторской апробации](PILOT_RESULTS.md)
- [Материалы оценки](08_ASSESSMENT.md) · [Проверка публичной сборки](07_CHECK_REPORT.md)
- [Сквозной разбор S05](WORKED_CASE.md) · [Короткая памятка](COMPACT_GUIDE.md) · [Новый пилот](PILOT_PROTOCOL.md)
- [Учёт рецензии](REVIEW_RESPONSE.md) · [Атрибуция и права](ATTRIBUTION.md) · [История изменений](CHANGELOG.md)

Приоритет — проверить пригодность имеющегося метода или результата. Не создавать дополнительный паттерн без обоснования нового полезного действия. Прямая работа с FPF и компактный маршрут остаются альтернативами.

## Статус и вклад

В v0.4 усилены восемь кандидатов: получение достаточного положительного или отрицательного вывода, совместимость результатов и адресный пересмотр при изменении оснований. Исходные ограничения сохраняются. Авторские синтетические пробы не доказывают преимущества перед FPF, экономии времени или формального допуска E.21/E.4.DPF.DA. Предложения об улучшении должны указывать версию, PatternID, ситуацию, ожидаемое действие и воспроизводимый безопасный пример. Не отправляйте закрытые сведения или данные реальных объектов в Issues/PR.

## Атрибуция

Adapted from Anatoly Levenchuk, FPF Library, commit `21e22aa1bf4ee869b829f212c303137fdbbd6422`, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: Russian-language domain adaptation, original synthetic examples, domain patterns, relationships, regulatory profile and assessment materials. Attribution does not imply endorsement. See [ATTRIBUTION.md](ATTRIBUTION.md) for licensing boundaries. The rights holder must confirm publication and licensing of original KZPS contributions before public distribution.
