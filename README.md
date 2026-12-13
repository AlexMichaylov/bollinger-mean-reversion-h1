# Возврат к средней на MOEX · H1

**Стоит ли покупать после возврата цены внутрь полос Боллинджера?** В 2024 году из 100 моделей после подбора заработали 42. Медианный итог −1,01%, медианный Шарп упал с 1,18 до −0,18. Мы не нашли подтверждения, что эта стратегия одинаково хорошо работает на разных рынках.

Лучший результат на проверке показал фьючерс ED (евро к доллару). Его простая средняя за 64 бара, граница 2,1 стандартного отклонения, фильтр 0,5%, стоп 0,5% и цель у средней дали **+5,54%**, Шарп **1,55**, просадку **1,69 п.п.** за 68 сделок. Из 15 остальных рынков в плюсе оказались только два. Итог лидера выбран после сравнения 100 вариантов, поэтому он может завышать будущий результат.

[Сделки ED](results/top_001_ED/trades.csv) · [График ED](results/top_001_ED/chart.svg) · [Рейтинг со всеми метриками](top100.csv) · [Все таблицы](tables) · [Результаты по папкам](results)

## План проверки

Подбор — 2020–2023. Внутренняя проверка вне подбора — 2024 год. Тест 2025–2026 не запускался. Для этой гипотезы параметры заморожены в [locked.csv](locked.csv) до оценки 2024 года. Рынки в целом уже изучались в других экспериментах. После сортировки по 2024 году он больше не является независимым тестом для выбранного лидера.

При переобучении ученик заучивает ответы к знакомым задачам, но теряется на новой контрольной. Поэтому все варианты стопов и целей мы сравниваем до 2024 года. Для каждого из 100 каналов на проверку идёт ровно один способ выхода. Данные 2024 года используются для описания переносимости, без подбора новых настроек.

[Открыть Jupyter Notebook](research.ipynb) · [Параметры](config.json) · [Таблица показателей](top100.csv)

Секции ноутбука — [данные](research.ipynb#1.-Данные-и-повторный-запуск), [перебор](research.ipynb#3.-Полный-перебор-канала), [проверка](research.ipynb#5.-Проверка-на-2024-год), [рейтинг](research.ipynb#6.-Рейтинг-100-конфигураций). В некоторых просмотрщиках переход к заголовку работает только в Jupyter.

В отдельном окружении выполните `python -m pip install -r requirements.txt jupyterlab`, затем `jupyter lab research.ipynb`. Полные результаты формируются в full/*.parquet и full_stage2.parquet. В репозитории сохранены агрегаты и все журналы 100 финалистов.

## 1. Данные и повторный запуск

Источник — часовые свечи фьючерсов MOEX AlgoPack. Критерий ликвидности — медиана максимального числа сделок одной серии каждого корня по 12 контрольным дням 2023 года не ниже 10 000. [Срез рынка](liquidity.csv) и [даты наблюдений](universe.py). Порог прошли 15 рынков. Добавлен CNYRUBF для сопоставимости с прошлым опытом. Такой отбор ретроспективен внутри периода обучения, он не воспроизводит известный на начало 2020 года список.

Исходные свечи и ключи не опубликованы. По умолчанию ячейки используют сохранённые результаты. Чтобы повторить весь расчёт, запустите ноутбук из корня проекта в Python 3.11 после установки requirements.txt и Jupyter. Задайте MOEX_ALGOPACK_KEY через окружение и переключите FULL на True. Для дополнительного доверенного корня TLS используйте MOEX_CA_FILE. Для уже загруженных Parquet укажите каталог BB_RAW и поставьте DOWNLOAD=False. Не вводите секрет в ячейку.

[Загрузка](fetch.py) → [склейка](chain.py) → [сигналы и исполнение](engine.py) → [оптимизация](optimize.py) → [проверка VectorBT](validate.py) → [перенос](transfer.py) → [графики](charts.py) → [тесты](checks.py).

## 2. Правила входа и выхода

Представьте прогулку с собакой на длинном поводке. Человек — средняя цена, собака — текущая. Если человек стоит на месте, собака иногда возвращается к нему. Когда человек быстро идёт, старая точка становится плохой целью. Эту идею проверяем на ценах.

- **Полосы Боллинджера.** Центр — SMA или EMA, то есть простая средняя или средняя с большим весом недавних цен. Прибавляем и вычитаем k стандартных отклонений цен закрытия за тот же период, с делением дисперсии на N. Чем шире разброс цен, тем длиннее «поводок».
- **Флэт.** Берём абсолютное изменение средней за 24 доступных бара в процентах. Если оно выше порога, вход запрещён и открытая позиция закрывается на следующем открытии. Часы без торгов пропускаются.
- **Лонг.** Предыдущий бар закрылся под своей нижней границей. Следующий закрылся внутри полос, ниже центра, при подтверждённом флэте. Вход на следующем открытии, если центр ещё выше цены. Для шорта условия зеркальны. Одного прокола тенью недостаточно.
- На рынке не более одной позиции по модели. Вторая сделка в час выхода исключена. Фиксированный стоп и цель считаются от цены входа. ATR 14 измеряет обычный диапазон движения с учётом разрывов цены, словно линейка, подстраивающаяся под рынок. Берём известный накануне ATR и фиксируем на входе. Цель у средней обновляем по последней закрытой свече.
- При гэпе через уровень исполняем по открытию. При касании обоих уровней внутри часа первым считаем стоп. При смене режима выходим на открытии. Переход на новую серию и конец выборки имеют приоритет. Неизвестный порядок цен внутри свечи остаётся ограничением.
- В расчёте используются скорректированные вперёд цены. Смена серии — первый общий час с 12:00 МСК 10-го числа месяца исполнения для квартальных контрактов, 20-го для NG и 24-го предыдущего месяца для BR. Закрываем старую позицию по цене старого контракта, рассчитанной через отношение цен на переходе. В журнале цены приведены к масштабу серии входа. У ВТБ между 20 июня и 16 июля 2024 года разрыв. Позиции закрыты на последнем доступном открытии перед ним, после перерыва индикаторы прогреваются заново.
- Комиссия и проскальзывание вместе условно заданы как **0,01% за сторону**. Размер входа равен одной исходной базе без реинвестирования. Считаем дневную переоценку открытых позиций. Проверка 2024 начинается без позиции с доступной историей индикаторов. В конце каждого отрезка закрываем позицию на открытии последнего бара.

### Как читать цифры

|Показатель|Смысл|
|---|---|
|Total Return|Сколько прибавилось к начальным 100 единицам после затрат. Результат за весь отрезок.|
|Шарп|Сравниваем средний дневной прирост с обычным разбросом. Чем выше, тем больше награда за неровность пути. Множитель √252, ставка 0.|
|Sortino|Похож на Шарп, но штрафует только за отклонения ниже нуля. В знаменателе корень из среднего квадрата отрицательной части дневных приращений.|
|Max Drawdown|На сколько пунктов начальной базы капитал опустился с предыдущей вершины по итогам дня. Меньше лучше.|
|Кальмар|Годовой темп прироста, делённый на просадку. Здесь используем линейное приведение к 252 дням и просадку в долях начальной базы, без сложного процента.|
|Profit Factor, PF|Сумма прибылей, делённая на сумму потерь по модулю. При PF 1,5 на один потерянный рубль приходится полтора заработанных. Нет потерь — оставляем пустым.|
|Win Rate|Доля прибыльных сделок. Частые мелкие выигрыши могут не покрыть большой убыток.|
|trades и expectancy_pct|Число закрытых сделок и средняя прибыль одной сделки в процентах базы. Мало сделок — выше роль случайности.|
|Медиана|Расставляем результаты по порядку и смотрим в середину. Один рекорд не перетягивает оценку на себя.|

Пустые метрики не включены в медианы. В агрегатах этапа 1 показаны все варианты, включая редко торгующие. Поля runs и pf_defined показывают размер группы и число определённых PF.

## 3. Полный перебор канала

16 рынков × 2 вида средней × 287 периодов (14–300, шаг 1) × 26 множителей (2,0–4,5, шаг 0,1) × 6 порогов (0,5–3%, шаг 0,5 п.п.) = **1 432 704 прогона**. На этом этапе выход у средней, при тренде или смене контракта. Стопа нет. Порог допуска к рейтингу — 50 сделок. Сортируем по Шарпу, далее по прибыли. Одинаковые сигналы у соседних параметров возможны.

[Топ-100 первого этапа](tables/stage1_top100.csv) · [Лучший вариант каждого рынка](tables/best_per_root.csv) · [Итоги по рынкам](tables/by_root.csv) · [SMA и EMA](tables/by_ma.csv)

## 4. Стопы и цели для каждой из 100 моделей

Для каждого канала проверены все **1 421** варианта выхода. Всего **142 100** расчётов. Фиксированные стопы от 0,1 до 2% и цели от 0,1 до 6%, шаг 0,1 п.п. Отдельная сетка ATR — стопы 0,5–4 и цели 0,5–12 ATR с шагом 0,5. Для каждого стопа проверена также цель у средней. Есть исходный вариант без стопа с выходом у средней. Эти границы выбраны для эксперимента.

В таблицах строки — стоп, столбцы — цель. Значение TP = 0 обозначает выход у средней. Каждая ячейка — медиана по 100 каналам на обучении. Зелёная или светлая область не обещает, что настройка повторит результат.

|Сетка|Доходность|Шарп|Средняя сделка|Все показатели|
|---|---|---|---|---|
|Проценты|[Таблица](tables/fixed_return_pct.csv)|[Таблица](tables/fixed_sharpe.csv)|[Таблица](tables/fixed_expectancy_pct.csv)|[CSV](tables/fixed.csv)|
|ATR|[Таблица](tables/atr_return_pct.csv)|[Таблица](tables/atr_sharpe.csv)|[Таблица](tables/atr_expectancy_pct.csv)|[CSV](tables/atr.csv)|

При риске 1 и цели 3 мы готовы потерять одну единицу, чтобы получить три. На практике сделка может завершиться раньше. Отношения 1:1, 1:1,5, 1:2 и 1:3 изучены в обеих сетках. Лучшую медиану на обучении среди этих групп и выхода у средней дал выход у средней (+6,81% с фиксированным стопом и +8,49% с ATR-стопом). Строка rr = 0 соответствует этой цели. [Фиксированные расстояния](tables/rr_fixed.csv) · [ATR](tables/rr_atr.csv).

Выбрали один выход на канал по Шарпу с тем же порогом 50 сделок. При равенстве выше ставим прибыль, затем меньшие коды сетки и уровни. У 15 вариантов остался базовый выход, у 28 выбран фиксированный стоп, у 57 — стоп в ATR.

## 7. Что ограничивает выводы

Фиксированный процент затрат не заменяет биржевые и брокерские тарифы, рыночный спред, очереди заявок или проскальзывание при резких движениях. Модель не учитывает гарантийное обеспечение, стоимость шага в рублях, целые лоты и финансирование вечного контракта. Во время остановки торгов нельзя было гарантировать исполнение. Просадка внутри дня может быть глубже дневной.

В 100 лучших сочетаний канала и рынка попали 10 корней из 16. Близкие настройки часто дают одни и те же сделки. Это не 100 независимых источников прибыли. Перебор велик, формальной поправки на множественный отбор нет. Практический вывод — считать ED отдельной гипотезой для дальнейшего исследования. Данные финального периода не использовались.

Журналы содержат sample (train либо validation), контракт, время по Москве, направление, цены входа и выхода, стоп, цель на момент выхода, чистый результат и причину. Причины stop, target, trend, roll и end означают стоп, цель, смену режима, смену серии и завершение отрезка. В equity.csv каждая часть начинает с 100. В locked.csv mode 0 означает выход у средней без стопа, 1 — фиксированное расстояние в процентах, 2 — единицы ATR. Параметр tp 0 всегда означает цель у средней.

## 6. Рейтинг 100 конфигураций

Нажмите на место, чтобы открыть папку. Все показатели справа относятся к 2024 году. В начале списка — положительный итог и не менее 10 сделок, далее остальные. Внутри групп сортировка по Шарпу и прибыли. Отрицательные результаты оставлены видимыми. Единица процента в колонке наклона относится к изменению средней за 24 бара. Код id в таблицах связывает проверку с исходным местом на обучении.

|Место|Рынок|Средняя|k|Наклон %|Стоп|Цель|Итог %|Шарп|PF|Просадка п.п.|Сделок|Ссылки|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
|[1](results/top_001_ED)|ED|SMA 64|2.1|0.5|0.5%|средняя|+5.54|1.55|1.68|1.69|68|[График](results/top_001_ED/chart.svg) · [Сделки](results/top_001_ED/trades.csv) · [Капитал](results/top_001_ED/equity.csv)|
|[2](results/top_002_ED)|ED|SMA 40|2.5|0.5|нет|средняя|+4.13|1.50|1.72|2.41|64|[График](results/top_002_ED/chart.svg) · [Сделки](results/top_002_ED/trades.csv) · [Капитал](results/top_002_ED/equity.csv)|
|[3](results/top_003_GZ)|GZ|SMA 16|3.2|1.5|нет|средняя|+4.16|1.40|2.39|1.21|22|[График](results/top_003_GZ/chart.svg) · [Сделки](results/top_003_GZ/trades.csv) · [Капитал](results/top_003_GZ/equity.csv)|
|[4](results/top_004_ED)|ED|SMA 65|2.1|0.5|1.6%|средняя|+5.20|1.38|1.80|1.95|59|[График](results/top_004_ED/chart.svg) · [Сделки](results/top_004_ED/trades.csv) · [Капитал](results/top_004_ED/equity.csv)|
|[5](results/top_005_ED)|ED|SMA 54|2.7|0.5|1.7%|средняя|+3.84|1.35|2.01|2.12|36|[График](results/top_005_ED/chart.svg) · [Сделки](results/top_005_ED/trades.csv) · [Капитал](results/top_005_ED/equity.csv)|
|[6](results/top_006_ED)|ED|SMA 65|2.2|0.5|1.4%|средняя|+4.42|1.20|1.69|2.29|53|[График](results/top_006_ED/chart.svg) · [Сделки](results/top_006_ED/trades.csv) · [Капитал](results/top_006_ED/equity.csv)|
|[7](results/top_007_ED)|ED|SMA 66|2.1|0.5|1.6%|средняя|+4.12|1.07|1.59|2.06|57|[График](results/top_007_ED/chart.svg) · [Сделки](results/top_007_ED/trades.csv) · [Капитал](results/top_007_ED/equity.csv)|
|[8](results/top_008_ED)|ED|SMA 67|2.2|0.5|4 ATR|средняя|+3.76|1.05|1.47|2.27|57|[График](results/top_008_ED/chart.svg) · [Сделки](results/top_008_ED/trades.csv) · [Капитал](results/top_008_ED/equity.csv)|
|[9](results/top_009_NG)|NG|SMA 196|2|1|1 ATR|4.5 ATR|+14.08|1.03|1.55|4.72|31|[График](results/top_009_NG/chart.svg) · [Сделки](results/top_009_NG/trades.csv) · [Капитал](results/top_009_NG/equity.csv)|
|[10](results/top_010_ED)|ED|SMA 68|2.1|0.5|4 ATR|средняя|+3.65|1.02|1.42|2.14|64|[График](results/top_010_ED/chart.svg) · [Сделки](results/top_010_ED/trades.csv) · [Капитал](results/top_010_ED/equity.csv)|
|[11](results/top_011_NG)|NG|SMA 197|2|1|1 ATR|4.5 ATR|+13.61|1.00|1.53|4.72|30|[График](results/top_011_NG/chart.svg) · [Сделки](results/top_011_NG/trades.csv) · [Капитал](results/top_011_NG/equity.csv)|
|[12](results/top_012_ED)|ED|SMA 67|2.1|0.5|4 ATR|средняя|+3.24|0.90|1.36|2.11|66|[График](results/top_012_ED/chart.svg) · [Сделки](results/top_012_ED/trades.csv) · [Капитал](results/top_012_ED/equity.csv)|
|[13](results/top_013_ED)|ED|SMA 66|2.2|0.5|4 ATR|средняя|+3.10|0.88|1.37|2.15|59|[График](results/top_013_ED/chart.svg) · [Сделки](results/top_013_ED/trades.csv) · [Капитал](results/top_013_ED/equity.csv)|
|[14](results/top_014_ED)|ED|SMA 70|2.1|0.5|4 ATR|средняя|+2.74|0.87|1.33|2.27|62|[График](results/top_014_ED/chart.svg) · [Сделки](results/top_014_ED/trades.csv) · [Капитал](results/top_014_ED/equity.csv)|
|[15](results/top_015_ED)|ED|SMA 66|2|0.5|1.3%|средняя|+3.18|0.82|1.39|2.25|63|[График](results/top_015_ED/chart.svg) · [Сделки](results/top_015_ED/trades.csv) · [Капитал](results/top_015_ED/equity.csv)|
|[16](results/top_016_SF)|SF|SMA 110|2.6|2.5|3 ATR|2 ATR|+2.60|0.75|1.37|3.72|27|[График](results/top_016_SF/chart.svg) · [Сделки](results/top_016_SF/trades.csv) · [Капитал](results/top_016_SF/equity.csv)|
|[17](results/top_017_SF)|SF|SMA 110|2.6|3|3 ATR|2 ATR|+2.60|0.75|1.37|3.72|27|[График](results/top_017_SF/chart.svg) · [Сделки](results/top_017_SF/trades.csv) · [Капитал](results/top_017_SF/equity.csv)|
|[18](results/top_018_SF)|SF|SMA 94|2.9|3|нет|средняя|+3.44|0.72|1.87|3.50|20|[График](results/top_018_SF/chart.svg) · [Сделки](results/top_018_SF/trades.csv) · [Капитал](results/top_018_SF/equity.csv)|
|[19](results/top_019_GZ)|GZ|SMA 18|3.1|1.5|нет|средняя|+2.43|0.67|1.41|1.94|23|[График](results/top_019_GZ/chart.svg) · [Сделки](results/top_019_GZ/trades.csv) · [Капитал](results/top_019_GZ/equity.csv)|
|[20](results/top_020_SF)|SF|EMA 77|2|2|2.5 ATR|2 ATR|+2.27|0.48|1.14|3.49|64|[График](results/top_020_SF/chart.svg) · [Сделки](results/top_020_SF/trades.csv) · [Капитал](results/top_020_SF/equity.csv)|
|[21](results/top_021_SF)|SF|EMA 77|2|2.5|2.5 ATR|2 ATR|+2.27|0.48|1.14|3.49|64|[График](results/top_021_SF/chart.svg) · [Сделки](results/top_021_SF/trades.csv) · [Капитал](results/top_021_SF/equity.csv)|
|[22](results/top_022_ED)|ED|EMA 64|2.3|0.5|1.3%|средняя|+1.55|0.46|1.26|2.09|43|[График](results/top_022_ED/chart.svg) · [Сделки](results/top_022_ED/trades.csv) · [Капитал](results/top_022_ED/equity.csv)|
|[23](results/top_023_SF)|SF|SMA 92|2.9|3|нет|средняя|+2.00|0.38|1.34|5.30|21|[График](results/top_023_SF/chart.svg) · [Сделки](results/top_023_SF/trades.csv) · [Капитал](results/top_023_SF/equity.csv)|
|[24](results/top_024_ED)|ED|SMA 71|2.3|0.5|1.8%|средняя|+1.26|0.37|1.18|3.00|45|[График](results/top_024_ED/chart.svg) · [Сделки](results/top_024_ED/trades.csv) · [Капитал](results/top_024_ED/equity.csv)|
|[25](results/top_025_SF)|SF|SMA 93|2.9|3|нет|средняя|+1.92|0.36|1.34|5.24|21|[График](results/top_025_SF/chart.svg) · [Сделки](results/top_025_SF/trades.csv) · [Капитал](results/top_025_SF/equity.csv)|
|[26](results/top_026_GZ)|GZ|EMA 31|3.1|1|2.5 ATR|1.5 ATR|+1.11|0.33|1.19|2.22|23|[График](results/top_026_GZ/chart.svg) · [Сделки](results/top_026_GZ/trades.csv) · [Капитал](results/top_026_GZ/equity.csv)|
|[27](results/top_027_ED)|ED|SMA 68|2.2|0.5|нет|средняя|+1.10|0.32|1.15|2.96|48|[График](results/top_027_ED/chart.svg) · [Сделки](results/top_027_ED/trades.csv) · [Капитал](results/top_027_ED/equity.csv)|
|[28](results/top_028_SF)|SF|SMA 111|2.6|2.5|3 ATR|2 ATR|+1.09|0.31|1.14|3.70|27|[График](results/top_028_SF/chart.svg) · [Сделки](results/top_028_SF/trades.csv) · [Капитал](results/top_028_SF/equity.csv)|
|[29](results/top_029_SF)|SF|SMA 111|2.6|3|3 ATR|2 ATR|+1.09|0.31|1.14|3.70|27|[График](results/top_029_SF/chart.svg) · [Сделки](results/top_029_SF/trades.csv) · [Капитал](results/top_029_SF/equity.csv)|
|[30](results/top_030_ED)|ED|SMA 55|2.6|0.5|1.3%|0.2%|+0.93|0.31|1.13|3.91|44|[График](results/top_030_ED/chart.svg) · [Сделки](results/top_030_ED/trades.csv) · [Капитал](results/top_030_ED/equity.csv)|
|[31](results/top_031_ED)|ED|SMA 56|2.6|0.5|1.2%|0.2%|+0.90|0.30|1.13|3.73|42|[График](results/top_031_ED/chart.svg) · [Сделки](results/top_031_ED/trades.csv) · [Капитал](results/top_031_ED/equity.csv)|
|[32](results/top_032_ED)|ED|SMA 54|2.6|0.5|1.4%|0.2%|+0.78|0.25|1.12|4.96|39|[График](results/top_032_ED/chart.svg) · [Сделки](results/top_032_ED/trades.csv) · [Капитал](results/top_032_ED/equity.csv)|
|[33](results/top_033_NG)|NG|SMA 199|2|1|1 ATR|4.5 ATR|+2.84|0.23|1.10|8.28|30|[График](results/top_033_NG/chart.svg) · [Сделки](results/top_033_NG/trades.csv) · [Капитал](results/top_033_NG/equity.csv)|
|[34](results/top_034_ED)|ED|SMA 70|2.3|0.5|1.8%|средняя|+0.65|0.19|1.09|3.01|45|[График](results/top_034_ED/chart.svg) · [Сделки](results/top_034_ED/trades.csv) · [Капитал](results/top_034_ED/equity.csv)|
|[35](results/top_035_ED)|ED|SMA 68|2.3|0.5|нет|средняя|+0.58|0.17|1.08|3.08|46|[График](results/top_035_ED/chart.svg) · [Сделки](results/top_035_ED/trades.csv) · [Капитал](results/top_035_ED/equity.csv)|
|[36](results/top_036_GZ)|GZ|SMA 29|3|0.5|2%|1.7%|+0.59|0.15|1.10|4.82|18|[График](results/top_036_GZ/chart.svg) · [Сделки](results/top_036_GZ/trades.csv) · [Капитал](results/top_036_GZ/equity.csv)|
|[37](results/top_037_SF)|SF|SMA 105|2.7|3|3 ATR|2 ATR|+0.48|0.13|1.06|4.45|27|[График](results/top_037_SF/chart.svg) · [Сделки](results/top_037_SF/trades.csv) · [Капитал](results/top_037_SF/equity.csv)|
|[38](results/top_038_GZ)|GZ|SMA 17|3.2|1.5|нет|средняя|+0.33|0.11|1.06|2.52|19|[График](results/top_038_GZ/chart.svg) · [Сделки](results/top_038_GZ/trades.csv) · [Капитал](results/top_038_GZ/equity.csv)|
|[39](results/top_039_ED)|ED|SMA 36|2.4|0.5|1.2%|0.3%|+0.27|0.06|1.03|2.49|55|[График](results/top_039_ED/chart.svg) · [Сделки](results/top_039_ED/trades.csv) · [Капитал](results/top_039_ED/equity.csv)|
|[40](results/top_040_SF)|SF|SMA 112|2.6|2.5|3 ATR|2 ATR|+0.19|0.06|1.02|4.16|25|[График](results/top_040_SF/chart.svg) · [Сделки](results/top_040_SF/trades.csv) · [Капитал](results/top_040_SF/equity.csv)|
|[41](results/top_041_SF)|SF|SMA 112|2.6|3|3 ATR|2 ATR|+0.19|0.06|1.02|4.16|25|[График](results/top_041_SF/chart.svg) · [Сделки](results/top_041_SF/trades.csv) · [Капитал](results/top_041_SF/equity.csv)|
|[42](results/top_042_CR)|CR|EMA 24|2.5|0.5|0.5%|средняя|+0.02|0.01|1.00|1.41|46|[График](results/top_042_CR/chart.svg) · [Сделки](results/top_042_CR/trades.csv) · [Капитал](results/top_042_CR/equity.csv)|
|[43](results/top_043_SF)|SF|SMA 104|2.7|3|3 ATR|2 ATR|-0.02|-0.00|1.00|4.42|27|[График](results/top_043_SF/chart.svg) · [Сделки](results/top_043_SF/trades.csv) · [Капитал](results/top_043_SF/equity.csv)|
|[44](results/top_044_CNYRUBF)|CNYRUBF|SMA 23|2.6|0.5|2 ATR|1 ATR|-0.03|-0.01|1.00|2.11|63|[График](results/top_044_CNYRUBF/chart.svg) · [Сделки](results/top_044_CNYRUBF/trades.csv) · [Капитал](results/top_044_CNYRUBF/equity.csv)|
|[45](results/top_045_SF)|SF|SMA 109|2.6|3|3.5 ATR|2 ATR|-0.06|-0.02|0.99|6.54|28|[График](results/top_045_SF/chart.svg) · [Сделки](results/top_045_SF/trades.csv) · [Капитал](results/top_045_SF/equity.csv)|
|[46](results/top_046_SV)|SV|SMA 52|2.3|0.5|1.7%|1%|-0.20|-0.04|0.98|4.26|25|[График](results/top_046_SV/chart.svg) · [Сделки](results/top_046_SV/trades.csv) · [Капитал](results/top_046_SV/equity.csv)|
|[47](results/top_047_ED)|ED|SMA 40|2.3|0.5|1.2%|0.3%|-0.41|-0.09|0.96|2.62|47|[График](results/top_047_ED/chart.svg) · [Сделки](results/top_047_ED/trades.csv) · [Капитал](results/top_047_ED/equity.csv)|
|[48](results/top_048_ED)|ED|SMA 39|2.3|0.5|1.2%|0.3%|-0.46|-0.10|0.95|2.62|48|[График](results/top_048_ED/chart.svg) · [Сделки](results/top_048_ED/trades.csv) · [Капитал](results/top_048_ED/equity.csv)|
|[49](results/top_049_NG)|NG|SMA 198|2|1|1.5 ATR|4 ATR|-1.84|-0.14|0.94|14.22|26|[График](results/top_049_NG/chart.svg) · [Сделки](results/top_049_NG/trades.csv) · [Капитал](results/top_049_NG/equity.csv)|
|[50](results/top_050_CR)|CR|SMA 37|2.1|0.5|2.5 ATR|5 ATR|-1.02|-0.17|0.95|8.02|72|[График](results/top_050_CR/chart.svg) · [Сделки](results/top_050_CR/trades.csv) · [Капитал](results/top_050_CR/equity.csv)|
|[51](results/top_051_NG)|NG|EMA 28|2.5|1|2.5 ATR|2 ATR|-1.12|-0.20|0.83|6.43|13|[График](results/top_051_NG/chart.svg) · [Сделки](results/top_051_NG/trades.csv) · [Капитал](results/top_051_NG/equity.csv)|
|[52](results/top_052_BR)|BR|EMA 37|2.2|0.5|1.6%|средняя|-0.89|-0.23|0.90|5.61|30|[График](results/top_052_BR/chart.svg) · [Сделки](results/top_052_BR/trades.csv) · [Капитал](results/top_052_BR/equity.csv)|
|[53](results/top_053_BR)|BR|EMA 37|2.3|0.5|1.6%|средняя|-0.99|-0.27|0.87|5.03|25|[График](results/top_053_BR/chart.svg) · [Сделки](results/top_053_BR/trades.csv) · [Капитал](results/top_053_BR/equity.csv)|
|[54](results/top_054_SF)|SF|SMA 112|2.5|2.5|3 ATR|2 ATR|-1.22|-0.29|0.90|4.53|35|[График](results/top_054_SF/chart.svg) · [Сделки](results/top_054_SF/trades.csv) · [Капитал](results/top_054_SF/equity.csv)|
|[55](results/top_055_SF)|SF|SMA 112|2.5|3|3 ATR|2 ATR|-1.22|-0.29|0.90|4.53|35|[График](results/top_055_SF/chart.svg) · [Сделки](results/top_055_SF/trades.csv) · [Капитал](results/top_055_SF/equity.csv)|
|[56](results/top_056_Eu)|Eu|SMA 30|3.2|2.5|0.2%|3.4%|-1.02|-0.29|0.77|3.63|21|[График](results/top_056_Eu/chart.svg) · [Сделки](results/top_056_Eu/trades.csv) · [Капитал](results/top_056_Eu/equity.csv)|
|[57](results/top_057_Eu)|Eu|SMA 30|3.2|2|0.2%|3.4%|-1.02|-0.29|0.77|3.63|21|[График](results/top_057_Eu/chart.svg) · [Сделки](results/top_057_Eu/trades.csv) · [Капитал](results/top_057_Eu/equity.csv)|
|[58](results/top_058_SF)|SF|SMA 108|2.6|2.5|3.5 ATR|2 ATR|-1.27|-0.34|0.88|6.54|29|[График](results/top_058_SF/chart.svg) · [Сделки](results/top_058_SF/trades.csv) · [Капитал](results/top_058_SF/equity.csv)|
|[59](results/top_059_SF)|SF|SMA 103|2.8|3|3.5 ATR|средняя|-1.65|-0.34|0.86|7.21|23|[График](results/top_059_SF/chart.svg) · [Сделки](results/top_059_SF/trades.csv) · [Капитал](results/top_059_SF/equity.csv)|
|[60](results/top_060_SF)|SF|SMA 94|2.6|3|3.5 ATR|средняя|-1.68|-0.34|0.87|7.48|32|[График](results/top_060_SF/chart.svg) · [Сделки](results/top_060_SF/trades.csv) · [Капитал](results/top_060_SF/equity.csv)|
|[61](results/top_061_CNYRUBF)|CNYRUBF|SMA 21|2.7|0.5|2 ATR|1 ATR|-1.07|-0.41|0.87|2.75|53|[График](results/top_061_CNYRUBF/chart.svg) · [Сделки](results/top_061_CNYRUBF/trades.csv) · [Капитал](results/top_061_CNYRUBF/equity.csv)|
|[62](results/top_062_SF)|SF|SMA 101|2.5|3|3 ATR|6.5 ATR|-2.77|-0.43|0.86|11.92|34|[График](results/top_062_SF/chart.svg) · [Сделки](results/top_062_SF/trades.csv) · [Капитал](results/top_062_SF/equity.csv)|
|[63](results/top_063_SF)|SF|SMA 92|2.6|3|3 ATR|средняя|-2.29|-0.46|0.84|7.78|35|[График](results/top_063_SF/chart.svg) · [Сделки](results/top_063_SF/trades.csv) · [Капитал](results/top_063_SF/equity.csv)|
|[64](results/top_064_CNYRUBF)|CNYRUBF|SMA 25|2.3|0.5|нет|средняя|-2.28|-0.47|0.86|6.51|70|[График](results/top_064_CNYRUBF/chart.svg) · [Сделки](results/top_064_CNYRUBF/trades.csv) · [Капитал](results/top_064_CNYRUBF/equity.csv)|
|[65](results/top_065_SF)|SF|SMA 93|2.6|3|3 ATR|средняя|-2.50|-0.51|0.82|8.00|34|[График](results/top_065_SF/chart.svg) · [Сделки](results/top_065_SF/trades.csv) · [Капитал](results/top_065_SF/equity.csv)|
|[66](results/top_066_Eu)|Eu|SMA 30|3.1|2.5|0.2%|3.3%|-2.00|-0.51|0.62|5.35|25|[График](results/top_066_Eu/chart.svg) · [Сделки](results/top_066_Eu/trades.csv) · [Капитал](results/top_066_Eu/equity.csv)|
|[67](results/top_067_SF)|SF|SMA 108|2.7|3|3.5 ATR|средняя|-2.61|-0.54|0.81|8.71|25|[График](results/top_067_SF/chart.svg) · [Сделки](results/top_067_SF/trades.csv) · [Капитал](results/top_067_SF/equity.csv)|
|[68](results/top_068_Eu)|Eu|SMA 33|3.2|2.5|4 ATR|1.5 ATR|-1.74|-0.56|0.72|3.74|18|[График](results/top_068_Eu/chart.svg) · [Сделки](results/top_068_Eu/trades.csv) · [Капитал](results/top_068_Eu/equity.csv)|
|[69](results/top_069_SF)|SF|SMA 106|2.7|3|3.5 ATR|средняя|-2.94|-0.59|0.78|8.68|26|[График](results/top_069_SF/chart.svg) · [Сделки](results/top_069_SF/trades.csv) · [Капитал](results/top_069_SF/equity.csv)|
|[70](results/top_070_SF)|SF|SMA 108|2.6|3|3 ATR|средняя|-3.55|-0.59|0.74|8.13|28|[График](results/top_070_SF/chart.svg) · [Сделки](results/top_070_SF/trades.csv) · [Капитал](results/top_070_SF/equity.csv)|
|[71](results/top_071_CNYRUBF)|CNYRUBF|SMA 28|2.5|0.5|нет|средняя|-2.49|-0.60|0.81|6.13|53|[График](results/top_071_CNYRUBF/chart.svg) · [Сделки](results/top_071_CNYRUBF/trades.csv) · [Капитал](results/top_071_CNYRUBF/equity.csv)|
|[72](results/top_072_SF)|SF|SMA 107|2.7|3|3.5 ATR|средняя|-3.23|-0.65|0.76|8.67|25|[График](results/top_072_SF/chart.svg) · [Сделки](results/top_072_SF/trades.csv) · [Капитал](results/top_072_SF/equity.csv)|
|[73](results/top_073_CNYRUBF)|CNYRUBF|SMA 26|2.7|0.5|0.9%|средняя|-2.53|-0.67|0.78|4.90|46|[График](results/top_073_CNYRUBF/chart.svg) · [Сделки](results/top_073_CNYRUBF/trades.csv) · [Капитал](results/top_073_CNYRUBF/equity.csv)|
|[74](results/top_074_CNYRUBF)|CNYRUBF|SMA 23|2.7|0.5|2 ATR|1 ATR|-1.85|-0.70|0.80|3.18|57|[График](results/top_074_CNYRUBF/chart.svg) · [Сделки](results/top_074_CNYRUBF/trades.csv) · [Капитал](results/top_074_CNYRUBF/equity.csv)|
|[75](results/top_075_CR)|CR|SMA 43|2.3|0.5|4 ATR|11 ATR|-4.66|-0.88|0.69|6.87|35|[График](results/top_075_CR/chart.svg) · [Сделки](results/top_075_CR/trades.csv) · [Капитал](results/top_075_CR/equity.csv)|
|[76](results/top_076_SF)|SF|SMA 30|3.2|3|1.1%|2.2%|-7.39|-0.96|0.63|12.14|25|[График](results/top_076_SF/chart.svg) · [Сделки](results/top_076_SF/trades.csv) · [Капитал](results/top_076_SF/equity.csv)|
|[77](results/top_077_CNYRUBF)|CNYRUBF|SMA 24|2.7|0.5|3 ATR|1.5 ATR|-3.20|-0.96|0.72|5.23|53|[График](results/top_077_CNYRUBF/chart.svg) · [Сделки](results/top_077_CNYRUBF/trades.csv) · [Капитал](results/top_077_CNYRUBF/equity.csv)|
|[78](results/top_078_CNYRUBF)|CNYRUBF|SMA 24|2.6|0.5|0.7%|0.2%|-2.72|-0.99|0.71|3.74|58|[График](results/top_078_CNYRUBF/chart.svg) · [Сделки](results/top_078_CNYRUBF/trades.csv) · [Капитал](results/top_078_CNYRUBF/equity.csv)|
|[79](results/top_079_SF)|SF|SMA 102|2.5|3|3 ATR|средняя|-6.33|-0.99|0.64|8.36|36|[График](results/top_079_SF/chart.svg) · [Сделки](results/top_079_SF/trades.csv) · [Капитал](results/top_079_SF/equity.csv)|
|[80](results/top_080_CNYRUBF)|CNYRUBF|SMA 19|2.6|0.5|2.5 ATR|1 ATR|-2.83|-1.02|0.72|3.68|63|[График](results/top_080_CNYRUBF/chart.svg) · [Сделки](results/top_080_CNYRUBF/trades.csv) · [Капитал](results/top_080_CNYRUBF/equity.csv)|
|[81](results/top_081_SF)|SF|SMA 100|2.5|3|3 ATR|средняя|-6.51|-1.03|0.62|8.42|36|[График](results/top_081_SF/chart.svg) · [Сделки](results/top_081_SF/trades.csv) · [Капитал](results/top_081_SF/equity.csv)|
|[82](results/top_082_GZ)|GZ|SMA 29|2.9|0.5|2%|1.7%|-5.15|-1.06|0.50|7.16|19|[График](results/top_082_GZ/chart.svg) · [Сделки](results/top_082_GZ/trades.csv) · [Капитал](results/top_082_GZ/equity.csv)|
|[83](results/top_083_CR)|CR|EMA 35|2.4|0.5|2 ATR|2 ATR|-3.87|-1.07|0.69|5.18|49|[График](results/top_083_CR/chart.svg) · [Сделки](results/top_083_CR/trades.csv) · [Капитал](results/top_083_CR/equity.csv)|
|[84](results/top_084_NG)|NG|EMA 27|2.7|1|нет|средняя|-5.86|-1.08|0.22|8.52|10|[График](results/top_084_NG/chart.svg) · [Сделки](results/top_084_NG/trades.csv) · [Капитал](results/top_084_NG/equity.csv)|
|[85](results/top_085_CNYRUBF)|CNYRUBF|SMA 28|2|0.5|нет|средняя|-5.09|-1.11|0.72|7.26|76|[График](results/top_085_CNYRUBF/chart.svg) · [Сделки](results/top_085_CNYRUBF/trades.csv) · [Капитал](results/top_085_CNYRUBF/equity.csv)|
|[86](results/top_086_CR)|CR|SMA 42|2.3|0.5|1.5 ATR|12 ATR|-5.92|-1.11|0.60|7.04|47|[График](results/top_086_CR/chart.svg) · [Сделки](results/top_086_CR/trades.csv) · [Капитал](results/top_086_CR/equity.csv)|
|[87](results/top_087_CNYRUBF)|CNYRUBF|SMA 20|2.6|0.5|2 ATR|1 ATR|-3.16|-1.12|0.71|4.01|63|[График](results/top_087_CNYRUBF/chart.svg) · [Сделки](results/top_087_CNYRUBF/trades.csv) · [Капитал](results/top_087_CNYRUBF/equity.csv)|
|[88](results/top_088_SF)|SF|SMA 99|2.5|3|4 ATR|средняя|-5.96|-1.12|0.69|9.92|36|[График](results/top_088_SF/chart.svg) · [Сделки](results/top_088_SF/trades.csv) · [Капитал](results/top_088_SF/equity.csv)|
|[89](results/top_089_CR)|CR|SMA 44|2.3|0.5|1.5 ATR|12 ATR|-6.47|-1.27|0.57|6.95|49|[График](results/top_089_CR/chart.svg) · [Сделки](results/top_089_CR/trades.csv) · [Капитал](results/top_089_CR/equity.csv)|
|[90](results/top_090_RI)|RI|EMA 52|2|0.5|4 ATR|2.5 ATR|-5.24|-1.27|0.59|9.17|33|[График](results/top_090_RI/chart.svg) · [Сделки](results/top_090_RI/trades.csv) · [Капитал](results/top_090_RI/equity.csv)|
|[91](results/top_091_CNYRUBF)|CNYRUBF|SMA 28|2.7|0.5|3.5 ATR|1.5 ATR|-5.40|-1.63|0.57|6.57|48|[График](results/top_091_CNYRUBF/chart.svg) · [Сделки](results/top_091_CNYRUBF/trades.csv) · [Капитал](results/top_091_CNYRUBF/equity.csv)|
|[92](results/top_092_Eu)|Eu|SMA 33|3.2|2|нет|средняя|-10.08|-1.71|0.31|11.85|18|[График](results/top_092_Eu/chart.svg) · [Сделки](results/top_092_Eu/trades.csv) · [Капитал](results/top_092_Eu/equity.csv)|
|[93](results/top_093_CR)|CR|SMA 43|2.2|0.5|1.5 ATR|12 ATR|-10.28|-1.99|0.37|10.46|54|[График](results/top_093_CR/chart.svg) · [Сделки](results/top_093_CR/trades.csv) · [Капитал](results/top_093_CR/equity.csv)|
|[94](results/top_094_CR)|CR|SMA 42|2.2|0.5|1.5 ATR|12 ATR|-11.19|-2.14|0.34|11.36|53|[График](results/top_094_CR/chart.svg) · [Сделки](results/top_094_CR/trades.csv) · [Капитал](results/top_094_CR/equity.csv)|
|[95](results/top_095_CR)|CR|SMA 42|2.1|0.5|3.5 ATR|12 ATR|-12.80|-2.19|0.34|13.53|43|[График](results/top_095_CR/chart.svg) · [Сделки](results/top_095_CR/trades.csv) · [Капитал](results/top_095_CR/equity.csv)|
|[96](results/top_096_CNYRUBF)|CNYRUBF|SMA 25|2.7|0.5|0.7%|0.2%|-6.07|-2.23|0.43|6.25|49|[График](results/top_096_CNYRUBF/chart.svg) · [Сделки](results/top_096_CNYRUBF/trades.csv) · [Капитал](results/top_096_CNYRUBF/equity.csv)|
|[97](results/top_097_CR)|CR|SMA 41|2.2|0.5|2.5 ATR|12 ATR|-13.86|-2.34|0.32|15.62|51|[График](results/top_097_CR/chart.svg) · [Сделки](results/top_097_CR/trades.csv) · [Капитал](results/top_097_CR/equity.csv)|
|[98](results/top_098_SF)|SF|SMA 92|2.8|3|1 ATR|средняя|-6.18|-2.56|0.28|7.49|32|[График](results/top_098_SF/chart.svg) · [Сделки](results/top_098_SF/trades.csv) · [Капитал](results/top_098_SF/equity.csv)|
|[99](results/top_099_RI)|RI|SMA 119|2.4|0.5|нет|средняя|-11.84|-2.58|0.20|11.96|15|[График](results/top_099_RI/chart.svg) · [Сделки](results/top_099_RI/trades.csv) · [Капитал](results/top_099_RI/equity.csv)|
|[100](results/top_100_CR)|CR|SMA 40|2.2|0.5|2.5 ATR|8 ATR|-16.30|-2.73|0.28|17.23|55|[График](results/top_100_CR/chart.svg) · [Сделки](results/top_100_CR/trades.csv) · [Капитал](results/top_100_CR/equity.csv)|
