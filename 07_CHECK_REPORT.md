# Проверка v0.4.1-seed

12.12.2026 · Проверка исследовательского комплекта. Исходная редакция — [v0.4-seed, 9bb3c6d](https://github.com/Nikitoki2/kz_power_system/tree/9bb3c6dc6a55fca6947e4ddc73b83f73d2daf887). [Изменения](CHANGELOG.md) · [Учёт рецензии](REVIEW_RESPONSE.md).

**Результат.** Полный запуск на Python 3.12.16 с закреплённым архивом FPF завершился с кодом 0. Проверены состав связанных страниц v0.4.1 и отличия от сводного текста v0.4. Модуль отклонил 8 из 8 намеренных ошибок S05 и 8 из 8 ошибок S06. Это целевые проверки выбранных примеров. Считать эти доли оценкой качества всего метода нельзя.

## Как повторить

Из корня той же редакции запустите [09_VERIFY.py](09_VERIFY.py). Нужен находящийся рядом [revision_checks.py](revision_checks.py). Оба файла используют стандартную библиотеку Python. Для полного запуска укажите путь к [архиву FPF 21e22aa1](https://codeload.github.com/ailev/FPF/zip/21e22aa1bf4ee869b829f212c303137fdbbd6422). Не распаковывайте и не перепаковывайте ZIP. Скрипт использует комментарий исходного архива для идентификации версии.

```sh
python3 -I 09_VERIFY.py --fpf "/path/to/FPF-main (8).zip" --self-test
```

Без --fpf проверка строк в архиве явно пропускается. Без --self-test проверяются исходные примеры без внесения ошибок. При отключённых утверждениях Python скрипт прерывается. Проверяющий модуль выполняет замены в памяти и сверяет ожидаемую причину отказа. Исходные файлы остаются прежними.

## Что проверено

- Восемь идентификаторов, структура каждого паттерна, сохранение исходного текста восьми паттернов v0.4 и по три дополнения в разделах 4, 5 и 7 каждого паттерна. [Уточнения архитектуры и протокола](README.md) читаются вместе с базовой редакцией. Локальные пути, ссылки на заголовки и ширина таблиц проверены для используемого подмножества Markdown.
- 23 позиции публичных источников, семь кодов профиля и восемь форм результатов. В архиве FPF сверены 15 прежних ссылок, а также решения и контрольные вопросы SIE.7, SIE.10, SIE.11. SIE.10 присутствует в обеих группах.
- Арифметика S03-K1 и R3, наличие исторических критериев R1–R4. Для [S05](WORKED_CASE.md) пересчитаны исходные результаты, ошибка прогноза, вклад оставшегося интервала и начисления. Для части утверждений о признании и времени проверяются заданные фразы. При равнозначной переформулировке их нужно пересмотреть.
- В [S06](S06.md) проверяются две таблицы, допустимые пути указанного упражнения, выбор версии, статус признания, требование к происхождению, доступная часть и полные суммы. Проверяются пары B/C и D/E. Произвольный граф происхождения и смысл всего свободного текста программа не проверяет.

## Проверки с одной ошибкой

При проверке скрипта v0.4 на отдельных копиях S05 только замена итога баланса U1 вызвала отказ. Для v0.4.1 тот же опыт повторён на восьми отдельных копиях с полным запуском скрипта и архивом FPF. Каждая копия отклонена по соответствующему условию. Для S06 подготовлен новый набор. Точные замены приведены в S05_ERRORS и S06_ERRORS в модуле.

| Пример | Намеренная ошибка | Отклонено в v0.4.1 |
|---|---|---|
| S05 U1 | Неверный остаток или потеря сохранённых денежных результатов | 2 из 2 |
| S05 U2 | Ошибка вклада I2, подмена неизвестной суммы нулём или ложное подтверждение зачёта | 3 из 3 |
| S05 U3–U5 | Перестановка начислений, использование опоздавшего прогноза или вывод о превосходстве при разных отсечках | 3 из 3 |
| S06 A–C | Неверная связь, старое число вместо нового или признание ожидающей подтверждения версии | 3 из 3 |
| S06 D–E | Неизвестная связь принята за независимость или отвергнут разрешённый расчёт | 2 из 2 |
| S06 B–D | Изменение признания C, требования к происхождению D или итогового зачёта B | 3 из 3 |

## Журнал полного запуска

```text
PASS: eight unique pattern IDs
PASS: canonical 12 sections, header and End in all eight patterns
PASS: reader section order
PASS: archived reader: v0.4-seed and eight baseline patterns
PASS: eight patterns preserve the baseline and extend sections 4, 5 and 7
PASS: v0.4.1-seed navigation, revision rule and pilot scope
PASS: Markdown table widths, local files and heading anchors
PASS: 23 distinct public-source entries
PASS: seven explicit KZ profile codes
PASS: eight result contracts
PASS: pinned archive commit
PASS: 15 additional/reused FPF dependency rows
PASS: 15 FPF solution locators resolve from actual archive root
PASS: SIE.7, SIE.10, SIE.11 solutions and checklists match pinned archive
PASS: S03-K1 published inputs and both answers
PASS: R3 published data, MAE and net conditional result
PASS: 18 historical review criteria present
PASS: 10 historical R4 criteria present
PASS: S05 baseline: residual, MAE and both published rules
PASS: S05 U1-U5: corrections, partial calculation, recognition, rules and timing
PASS: S06 A-E: source paths, scope of recognition and full vs partial results
PASS: S05: 8 injected errors rejected with expected diagnostics
PASS: S06: 8 injected errors rejected with expected diagnostics
LIMIT: these checks do not establish independent performance, adequacy, source currentness or engineering validity.
```

Техническая сверка не устанавливает актуальность рыночных норм, лицензионный статус оригинального вклада, инженерную пригодность или полезность для независимого исполнителя. Для последнего вопроса подготовлен [отдельный протокол](PILOT_PROTOCOL.md).
