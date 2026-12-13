# Возврат к средней на MOEX · M5

**Тот же сигнал, два эксперимента.** В первом мы взяли 100 финалистов H1 без изменения чисел в настройках. Во втором повторили весь подбор по пятиминутным свечам. Период 24 теперь означает 24 пятиминутных бара, то есть два часа при непрерывных торгах. На H1 это были 24 часовых бара. Модели видят разную глубину истории.

|Проверка за 2024 год|Положительных из 100|Медиана результата|Медиана Шарпа|Медиана сделок|
|---|---:|---:|---:|---:|
|Исходный H1|42|−1,01%|−0,18|36|
|Настройки H1 на M5|7|−9,13%|−1,68|486|
|Новый подбор на M5|25|-2.26%|-0.41|219.5|

Лидер рейтинга M5 на проверке — **CNYRUBF**, SMA 23, ширина 3.5σ, допустимое изменение средней 1.5%, стоп 0.1%, цель 1.1%. Итог +4.71%, Шарп 0.82, максимальная дневная просадка 5.40 п.п., сделок 228. Положительный итог ещё на 3 из 15 других рынков. По результатам за 2024 год у 100 вариантов всего 65 различных дневных кривых. После поправки на выбор из 100 моделей ни одна не прошла порог 5% для блоков по 20 дней. Результат лучшего варианта может быть завышен из-за выбора по 2024 году.

[Журнал лидера](results/top_001_CNYRUBF/trades.csv) · [График](results/top_001_CNYRUBF/chart.svg) · [Все метрики](top100.csv) · [Таблицы](tables) · [Папки](results)

**Что случилось с лидером H1.** Фьючерс ED, SMA 64, граница 2,1σ, порог 0,5%, стоп 0,5% и цель у средней. На H1 +5,54% за 68 сделок. На M5 до затрат +7,22%, после затрат −5,59% за 641 сделку. Затраты съели 12,82 п.п. Порог безубыточности при тех же исполнениях — 0,564 базисного пункта на сторону. Среди всех перенесённых настроек лишь 43 были прибыльными до издержек.

[Параметры H1](h1_reference.csv) · [Прямое сравнение](h1_on_m5.csv) · [Затраты при переносе](costs_original.csv) · [Затраты после подбора](costs_m5.csv)

## План проверки

Подбор — 2020–2023. Внутренняя проверка вне подбора — 2024 год. Тест 2025–2026 не запускался. Для этой гипотезы параметры заморожены в [locked.csv](locked.csv) до оценки 2024 года. Рынки в целом уже изучались в других экспериментах. После сортировки по 2024 году он больше не является независимым тестом для выбранного лидера.

При переобучении ученик заучивает ответы к знакомым задачам, но теряется на новой контрольной. Поэтому все варианты стопов и целей мы сравниваем до 2024 года. Для каждого из 100 каналов на проверку идёт ровно один способ выхода. Данные 2024 года используются для описания переносимости, без подбора новых настроек.

[Открыть Jupyter Notebook](research.ipynb) · [Параметры](config.json) · [Таблица показателей](top100.csv)

Секции ноутбука — [данные](research.ipynb#1.-Данные-и-повторный-запуск), [перебор](research.ipynb#3.-Полный-перебор-канала), [проверка](research.ipynb#5.-Проверка-на-2024-год), [рейтинг](research.ipynb#6.-Рейтинг-100-конфигураций). В некоторых просмотрщиках переход к заголовку работает только в Jupyter.

Работайте в папке m5. В отдельном окружении выполните `python -m pip install -r requirements.txt jupyterlab`, затем `jupyter lab research.ipynb`. Полные результаты формируются в full/*.parquet и full_stage2.parquet. В репозитории сохранены агрегаты и все журналы 100 финалистов.

## 1. Данные и повторный запуск

Источник — MOEX AlgoPack TradeStats по фьючерсам. Время конца пятиминутного бара сдвинуто на 5 минут назад к началу. По результатам сверки с H1 пропуски и расхождения дополнены настоящими минутными свечами, агрегированными по московскому времени. В день перехода сверены обе серии. Свечи без торгов не создавались. На входе 3 102 395 баров, представлены все 275 905 часов прежней выборки. В 15 часах на стыках серия различается. В сопоставленных часах одно отличие цены открытия NG, закрытия совпали. Все 16 отличий пришлись на переходы между сериями. [Список отличий](differences.csv). [Покрытие](coverage.csv) · [Серии](contracts.csv) · [Интервалы восстановления](patches.csv) · [Обе серии в дни переходов](roll_minutes.csv).

 Критерий ликвидности — медиана максимального числа сделок одной серии каждого корня по 12 контрольным дням 2023 года не ниже 10 000. [Срез рынка](liquidity.csv) и [даты наблюдений](universe.py). Порог прошли 15 рынков. Добавлен CNYRUBF для сопоставимости с прошлым опытом. Такой отбор ретроспективен внутри периода обучения, он не воспроизводит известный на начало 2020 года список.

Исходные свечи и ключи не опубликованы. По умолчанию ячейки используют сохранённые результаты. Чтобы повторить весь расчёт, запустите ноутбук из каталога m5 в Python 3.11 после установки requirements.txt и Jupyter. Задайте MOEX_ALGOPACK_KEY через окружение и переключите FULL на True. Для дополнительного доверенного корня TLS используйте MOEX_CA_FILE. Для уже загруженных Parquet укажите каталог BB_RAW и поставьте DOWNLOAD=False. Не вводите секрет в ячейку.

[Загрузка](download.py) → [Минутные интервалы](repair.py) → [Объединение](merge.py) → [склейка](chain.py) → [сигналы и исполнение](engine.py) → [оптимизация](optimize.py) → [проверка VectorBT](validate.py) → [перенос](transfer.py) → [графики](charts.py) → [тесты](checks.py).

## 2. Правила входа и выхода

Представьте прогулку с собакой на длинном поводке. Человек — средняя цена, собака — текущая. Если человек стоит на месте, собака иногда возвращается к нему. Когда человек быстро идёт, старая точка становится плохой целью. Эту идею проверяем на ценах.

- **Полосы Боллинджера.** Центр — SMA или EMA, то есть простая средняя или средняя с большим весом недавних цен. Прибавляем и вычитаем k стандартных отклонений цен закрытия за тот же период, с делением дисперсии на N. Чем шире разброс цен, тем длиннее «поводок».
- **Флэт.** Берём абсолютное изменение средней за 24 доступных бара в процентах. Если оно выше порога, вход запрещён и открытая позиция закрывается на следующем открытии. Часы без торгов пропускаются.
- **Лонг.** Предыдущий бар закрылся под своей нижней границей. Следующий закрылся внутри полос, ниже центра, при подтверждённом флэте. Вход на следующем открытии, если центр ещё выше цены. Для шорта условия зеркальны. Одного прокола тенью недостаточно.
- На рынке не более одной позиции по модели. Вторая сделка в час выхода исключена. Фиксированный стоп и цель считаются от цены входа. ATR 14 измеряет обычный диапазон движения с учётом разрывов цены, словно линейка, подстраивающаяся под рынок. Берём известный накануне ATR и фиксируем на входе. Цель у средней обновляем по последней закрытой свече.
- При гэпе через уровень исполняем по открытию. При касании обоих уровней внутри часа первым считаем стоп. При смене режима выходим на открытии. Переход на новую серию и конец выборки имеют приоритет. Неизвестный порядок цен внутри свечи остаётся ограничением.
- В расчёте используются скорректированные вперёд цены. Смена серии — первый общий час с 12:00 МСК 10-го числа месяца исполнения для квартальных контрактов, 20-го для NG и 24-го предыдущего месяца для BR. Закрываем старую позицию по цене старого контракта, рассчитанной через отношение цен на переходе. В журнале цены приведены к масштабу серии входа. У ВТБ между 20 июня и 16 июля 2024 года разрыв. Позиции закрыты на последнем доступном открытии перед ним, после перерыва индикаторы прогреваются заново.
- Комиссия и проскальзывание вместе условно заданы как **0,01% за сторону**. Размер входа равен одной исходной базе без реинвестирования. Поэтому для сильно убыточных настроек расчётный убыток может превысить 100%, принудительная ликвидация не моделируется. Считаем дневную переоценку открытых позиций. Проверка 2024 начинается без позиции с доступной историей индикаторов. В конце каждого отрезка закрываем позицию на открытии последнего бара.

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

### Контроль по одному каналу на рынок

В общую сотню могут попасть соседние периоды одного контракта. Поэтому отдельно сравниваем все 16 рынков. Для каждого берём лучший по Шарпу канал первого этапа с минимум 50 сделками. Выход у средней, при тренде или смене контракта. Эта таблица показывает каналы без оптимизации стопов. Ниже отдельно проверены их варианты выхода. [Показатели всех рынков](per_market.csv).


## 4. Стопы и цели для каждой из 100 моделей

Для каждого канала проверены все **1 421** варианта выхода. Всего **142 100** расчётов. Фиксированные стопы от 0,1 до 2% и цели от 0,1 до 6%, шаг 0,1 п.п. Отдельная сетка ATR — стопы 0,5–4 и цели 0,5–12 ATR с шагом 0,5. Для каждого стопа проверена также цель у средней. Есть исходный вариант без стопа с выходом у средней. Эти границы выбраны для эксперимента.

В таблицах строки — стоп, столбцы — цель. Значение TP = 0 обозначает выход у средней. Каждая ячейка — медиана по 100 каналам на обучении. Зелёная или светлая область не обещает, что настройка повторит результат.

|Сетка|Доходность|Шарп|Средняя сделка|Все показатели|
|---|---|---|---|---|
|Проценты|[Таблица](tables/fixed_return_pct.csv)|[Таблица](tables/fixed_sharpe.csv)|[Таблица](tables/fixed_expectancy_pct.csv)|[CSV](tables/fixed.csv)|
|ATR|[Таблица](tables/atr_return_pct.csv)|[Таблица](tables/atr_sharpe.csv)|[Таблица](tables/atr_expectancy_pct.csv)|[CSV](tables/atr.csv)|

При риске 1 и цели 3 мы готовы потерять одну единицу, чтобы получить три. На практике сделка может завершиться раньше. Отношения 1:1, 1:1,5, 1:2 и 1:3 изучены в обеих сетках. При цели у средней медиана обучающего результата по исходным 100 каналам и всем стопам составила +44.31% при фиксированном стопе и +45.90% со стопом ATR. Строка rr = 0 соответствует этой цели. [Фиксированные расстояния](tables/rr_fixed.csv) · [ATR](tables/rr_atr.csv).

Выбрали один выход на канал по Шарпу с тем же порогом 50 сделок. При равенстве выше ставим прибыль, затем меньшие коды сетки и уровни. Базовый выход оставили 9 моделей, фиксированный стоп выбрали 80, стоп в ATR — 11.

### Отдельная проверка каждого рынка

Из-за концентрации всей сотни на CNYRUBF добавлен диагностический расчёт. Для лучшего канала каждого из 16 рынков проверены те же 1 421 правила выхода на обучении. Параметры выбирались только по периоду до 2024 года. Вопрос о дополнительной проверке возник после просмотра предварительных результатов. Это сравнение не заменяет заранее запланированный тест. У серебра SV результат +13,85% за 409 сделок без стопа. У VB Шарп выше, но за год всего 12 сделок. После издержек положительный результат в 2024 году показали 6 рынков из 16. [Параметры](market_locked.csv) · [Все метрики](market_optimized.csv) · [Код](balanced.py)

|Рынок|Средняя|k|Наклон %|Стоп|Цель|Итог %|Шарп|Сделок|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|[VB](markets/VB/trades.csv)|SMA 24|4.3|0.5|4.0 ATR|5.0 ATR|[+4.39](markets/VB/equity.csv)|2.08|12|
|[SV](markets/SV/trades.csv)|SMA 25|3|3|нет|средняя|[+13.85](markets/SV/equity.csv)|1.22|409|
|[ED](markets/ED/trades.csv)|SMA 289|3.2|0.5|1.7%|1.0%|[+1.93](markets/ED/equity.csv)|0.37|19|
|[GD](markets/GD/trades.csv)|EMA 25|4.5|1|0.3%|0.7%|[+0.63](markets/GD/equity.csv)|0.23|27|
|[Si](markets/Si/trades.csv)|SMA 14|3.5|1.5|0.8%|5.0%|[+1.86](markets/Si/equity.csv)|0.23|16|
|[BR](markets/BR/trades.csv)|SMA 225|4.5|2.5|3.5 ATR|8.0 ATR|[+1.00](markets/BR/equity.csv)|0.19|15|
|[NG](markets/NG/trades.csv)|SMA 109|4.4|0.5|1.9%|4.1%|[-2.31](markets/NG/equity.csv)|-0.18|36|
|[SR](markets/SR/trades.csv)|SMA 22|4.3|2.5|1.9%|4.8%|[-2.05](markets/SR/equity.csv)|-0.26|9|
|[CR](markets/CR/trades.csv)|SMA 39|3.8|0.5|0.1%|2.0%|[-5.16](markets/CR/equity.csv)|-0.88|195|
|[GZ](markets/GZ/trades.csv)|SMA 271|4.5|1|2.5 ATR|1.5 ATR|[-4.12](markets/GZ/equity.csv)|-1.19|33|
|[MX](markets/MX/trades.csv)|SMA 290|4.2|3|0.8%|3.4%|[-8.33](markets/MX/equity.csv)|-1.58|16|
|[SF](markets/SF/trades.csv)|EMA 251|4.2|1.5|2.0%|средняя|[-7.00](markets/SF/equity.csv)|-1.63|31|
|[Eu](markets/Eu/trades.csv)|SMA 137|4.3|1.5|0.4%|5.1%|[-10.92](markets/Eu/equity.csv)|-1.82|28|
|[MM](markets/MM/trades.csv)|SMA 298|4.3|2.5|0.3%|4.0%|[-6.22](markets/MM/equity.csv)|-1.87|21|
|[RI](markets/RI/trades.csv)|SMA 244|3.2|1.5|нет|средняя|[-26.19](markets/RI/equity.csv)|-2.09|67|
|[CNYRUBF](markets/CNYRUBF/trades.csv)|SMA 31|3.5|1|2.5 ATR|средняя|[-13.90](markets/CNYRUBF/equity.csv)|-2.96|358|


## 7. Что ограничивает выводы

Среди заново подобранных M5 до затрат в плюсе 64 из 100, при 1 б.п. за сторону — 25, при 2 б.п. — 3. У лидера при двойных затратах остаётся +0.15% начальной базы.

### Мог ли лидер возникнуть случайно?

Представим, что тасуем стопки карточек с дневными результатами, сохраняя порядок внутри каждой стопки. Во всех моделях берём одни и те же даты, чтобы общий рыночный шок оставался общим. Из дней проверки 2024 года составлено 10 000 новых выборок с возвращением. Длина блока 10, 20 и 40 торговых дней, начальное значение генератора 42. Если в конкретный день торгов нет, вклад равен нулю.

При 20 днях центральные 95% таких сумм для лидера лежат между -7.81% и +16.75%. Это разброс повторных выборок, не прогноз. Для проверки гипотезы о нулевом среднем вычитаем наблюдённую сумму, делим центрированные отклонения на их стандартную ошибку и берём максимум по 100 моделям. Для наблюдаемого лидера одностороннее скорректированное p = 0.8747. Значение ниже 0,05 получили 0 моделей из 100. Этот расчёт учитывает сравнение финалистов, но не все предшествующие гипотезы, и опирается на короткую историю. [Результаты](tables/uncertainty.csv) · [Код](uncertainty.py)

### Ограничения исполнения

Фиксированный процент затрат не заменяет биржевые и брокерские тарифы, рыночный спред, очереди заявок или проскальзывание при резких движениях. Модель не учитывает гарантийное обеспечение, стоимость шага в рублях, целые лоты и финансирование вечного контракта. Во время остановки торгов нельзя было гарантировать исполнение. Просадка внутри дня может быть глубже дневной.

Число рынков в финальной сотне — 1 из 16. На CNYRUBF приходится 100 настроек. У CNYRUBF история начинается в апреле 2022 года. Медианный объём доступного пятиминутного бара вырос с 21 контракта в 2022 году до 1 592,5 в 2024 году. Условия исполнения могли меняться. Платежи за перенос вечного контракта не моделировались. Близкие настройки часто дают одни и те же сделки. Это не 100 независимых источников прибыли. Поправка по 100 финалистам не охватывает весь перебор. Прямой перенос на M5 показал высокую чувствительность к обороту. Сравнение двух рейтингов не является тестом значимости разницы. Данные финального периода не использовались.

Журналы содержат sample (train либо validation), контракт, время по Москве, направление, цены входа и выхода, стоп, цель на момент выхода, чистый результат и причину. Причины stop, target, trend, roll и end означают стоп, цель, смену режима, смену серии и завершение отрезка. В equity.csv каждая часть начинает с 100. В locked.csv mode 0 означает выход у средней без стопа, 1 — фиксированное расстояние в процентах, 2 — единицы ATR. Параметр tp 0 всегда означает цель у средней.

## 6. Рейтинг 100 конфигураций

Нажмите на место, чтобы открыть папку. Все показатели справа относятся к 2024 году. В начале списка — положительный итог и не менее 10 сделок, далее остальные. Внутри групп сортировка по Шарпу и прибыли. Отрицательные результаты оставлены видимыми. Единица процента в колонке наклона относится к изменению средней за 24 бара. Код id в таблицах связывает проверку с исходным местом на обучении.

|Место|Рынок|Средняя|k|Наклон %|Стоп|Цель|Итог %|Шарп|PF|Просадка п.п.|Сделок|Ссылки|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
|[1](results/top_001_CNYRUBF)|CNYRUBF|SMA 23|3.5|1.5|0.1%|1.1%|+4.71|0.82|1.19|5.40|228|[График](results/top_001_CNYRUBF/chart.svg) · [Сделки](results/top_001_CNYRUBF/trades.csv) · [Капитал](results/top_001_CNYRUBF/equity.csv)|
|[2](results/top_002_CNYRUBF)|CNYRUBF|SMA 23|3.3|2|0.1%|1.8%|+5.55|0.71|1.21|6.35|237|[График](results/top_002_CNYRUBF/chart.svg) · [Сделки](results/top_002_CNYRUBF/trades.csv) · [Капитал](results/top_002_CNYRUBF/equity.csv)|
|[3](results/top_003_CNYRUBF)|CNYRUBF|SMA 23|3.3|3|0.1%|1.8%|+5.55|0.71|1.21|6.35|237|[График](results/top_003_CNYRUBF/chart.svg) · [Сделки](results/top_003_CNYRUBF/trades.csv) · [Капитал](results/top_003_CNYRUBF/equity.csv)|
|[4](results/top_004_CNYRUBF)|CNYRUBF|SMA 19|3.5|2.5|0.1%|1.1%|+3.51|0.70|1.18|4.03|178|[График](results/top_004_CNYRUBF/chart.svg) · [Сделки](results/top_004_CNYRUBF/trades.csv) · [Капитал](results/top_004_CNYRUBF/equity.csv)|
|[5](results/top_005_CNYRUBF)|CNYRUBF|SMA 19|3.5|3|0.1%|1.1%|+3.51|0.70|1.18|4.03|178|[График](results/top_005_CNYRUBF/chart.svg) · [Сделки](results/top_005_CNYRUBF/trades.csv) · [Капитал](results/top_005_CNYRUBF/equity.csv)|
|[6](results/top_006_CNYRUBF)|CNYRUBF|SMA 22|3.6|3|0.1%|1.1%|+3.39|0.64|1.16|4.56|199|[График](results/top_006_CNYRUBF/chart.svg) · [Сделки](results/top_006_CNYRUBF/trades.csv) · [Капитал](results/top_006_CNYRUBF/equity.csv)|
|[7](results/top_007_CNYRUBF)|CNYRUBF|SMA 31|3.5|2|0.1%|0.9%|+3.28|0.57|1.11|3.71|292|[График](results/top_007_CNYRUBF/chart.svg) · [Сделки](results/top_007_CNYRUBF/trades.csv) · [Капитал](results/top_007_CNYRUBF/equity.csv)|
|[8](results/top_008_CNYRUBF)|CNYRUBF|SMA 31|3.5|3|0.1%|0.9%|+3.28|0.57|1.11|3.71|292|[График](results/top_008_CNYRUBF/chart.svg) · [Сделки](results/top_008_CNYRUBF/trades.csv) · [Капитал](results/top_008_CNYRUBF/equity.csv)|
|[9](results/top_009_CNYRUBF)|CNYRUBF|SMA 31|3.5|2.5|0.1%|0.9%|+3.28|0.57|1.11|3.71|292|[График](results/top_009_CNYRUBF/chart.svg) · [Сделки](results/top_009_CNYRUBF/trades.csv) · [Капитал](results/top_009_CNYRUBF/equity.csv)|
|[10](results/top_010_CNYRUBF)|CNYRUBF|SMA 28|3.4|1|0.1%|2%|+3.63|0.43|1.15|6.28|214|[График](results/top_010_CNYRUBF/chart.svg) · [Сделки](results/top_010_CNYRUBF/trades.csv) · [Капитал](results/top_010_CNYRUBF/equity.csv)|
|[11](results/top_011_CNYRUBF)|CNYRUBF|SMA 25|3.4|1.5|0.1%|1.1%|+2.44|0.40|1.08|6.11|277|[График](results/top_011_CNYRUBF/chart.svg) · [Сделки](results/top_011_CNYRUBF/trades.csv) · [Капитал](results/top_011_CNYRUBF/equity.csv)|
|[12](results/top_012_CNYRUBF)|CNYRUBF|SMA 25|3.4|2|0.1%|1.1%|+2.44|0.40|1.08|6.11|277|[График](results/top_012_CNYRUBF/chart.svg) · [Сделки](results/top_012_CNYRUBF/trades.csv) · [Капитал](results/top_012_CNYRUBF/equity.csv)|
|[13](results/top_013_CNYRUBF)|CNYRUBF|SMA 34|3.5|2|0.1%|0.9%|+2.24|0.38|1.07|3.65|309|[График](results/top_013_CNYRUBF/chart.svg) · [Сделки](results/top_013_CNYRUBF/trades.csv) · [Капитал](results/top_013_CNYRUBF/equity.csv)|
|[14](results/top_014_CNYRUBF)|CNYRUBF|SMA 23|3.8|2|0.1%|1.1%|+1.20|0.26|1.07|5.16|159|[График](results/top_014_CNYRUBF/chart.svg) · [Сделки](results/top_014_CNYRUBF/trades.csv) · [Капитал](results/top_014_CNYRUBF/equity.csv)|
|[15](results/top_015_CNYRUBF)|CNYRUBF|SMA 23|3.8|1.5|0.1%|1.1%|+1.20|0.26|1.07|5.16|159|[График](results/top_015_CNYRUBF/chart.svg) · [Сделки](results/top_015_CNYRUBF/trades.csv) · [Капитал](results/top_015_CNYRUBF/equity.csv)|
|[16](results/top_016_CNYRUBF)|CNYRUBF|SMA 23|3.8|3|0.1%|1.1%|+1.20|0.26|1.07|5.16|159|[График](results/top_016_CNYRUBF/chart.svg) · [Сделки](results/top_016_CNYRUBF/trades.csv) · [Капитал](results/top_016_CNYRUBF/equity.csv)|
|[17](results/top_017_CNYRUBF)|CNYRUBF|SMA 24|3.3|1|0.1%|1.8%|+1.13|0.14|1.04|6.58|258|[График](results/top_017_CNYRUBF/chart.svg) · [Сделки](results/top_017_CNYRUBF/trades.csv) · [Капитал](results/top_017_CNYRUBF/equity.csv)|
|[18](results/top_018_CNYRUBF)|CNYRUBF|SMA 33|3.5|2|0.1%|0.9%|+0.72|0.13|1.02|3.38|305|[График](results/top_018_CNYRUBF/chart.svg) · [Сделки](results/top_018_CNYRUBF/trades.csv) · [Капитал](results/top_018_CNYRUBF/equity.csv)|
|[19](results/top_019_CNYRUBF)|CNYRUBF|SMA 33|3.5|3|0.1%|0.9%|+0.72|0.13|1.02|3.38|305|[График](results/top_019_CNYRUBF/chart.svg) · [Сделки](results/top_019_CNYRUBF/trades.csv) · [Капитал](results/top_019_CNYRUBF/equity.csv)|
|[20](results/top_020_CNYRUBF)|CNYRUBF|SMA 33|3.5|2.5|0.1%|0.9%|+0.72|0.13|1.02|3.38|305|[График](results/top_020_CNYRUBF/chart.svg) · [Сделки](results/top_020_CNYRUBF/trades.csv) · [Капитал](results/top_020_CNYRUBF/equity.csv)|
|[21](results/top_021_CNYRUBF)|CNYRUBF|SMA 24|3.3|1.5|0.1%|1.1%|+0.76|0.12|1.02|7.31|301|[График](results/top_021_CNYRUBF/chart.svg) · [Сделки](results/top_021_CNYRUBF/trades.csv) · [Капитал](results/top_021_CNYRUBF/equity.csv)|
|[22](results/top_022_CNYRUBF)|CNYRUBF|SMA 29|3.4|1|0.1%|2%|+0.93|0.11|1.04|6.40|219|[График](results/top_022_CNYRUBF/chart.svg) · [Сделки](results/top_022_CNYRUBF/trades.csv) · [Капитал](results/top_022_CNYRUBF/equity.csv)|
|[23](results/top_023_CNYRUBF)|CNYRUBF|SMA 29|3.6|1.5|0.1%|1.1%|+0.60|0.11|1.02|6.60|244|[График](results/top_023_CNYRUBF/chart.svg) · [Сделки](results/top_023_CNYRUBF/trades.csv) · [Капитал](results/top_023_CNYRUBF/equity.csv)|
|[24](results/top_024_CNYRUBF)|CNYRUBF|SMA 22|3.2|1|0.1%|1.8%|+0.31|0.04|1.01|9.61|249|[График](results/top_024_CNYRUBF/chart.svg) · [Сделки](results/top_024_CNYRUBF/trades.csv) · [Капитал](results/top_024_CNYRUBF/equity.csv)|
|[25](results/top_025_CNYRUBF)|CNYRUBF|SMA 28|3.5|1|0.1%|1.9%|+0.23|0.03|1.01|8.12|214|[График](results/top_025_CNYRUBF/chart.svg) · [Сделки](results/top_025_CNYRUBF/trades.csv) · [Капитал](results/top_025_CNYRUBF/equity.csv)|
|[26](results/top_026_CNYRUBF)|CNYRUBF|SMA 24|3.4|2|0.1%|1.1%|-0.08|-0.01|1.00|6.72|268|[График](results/top_026_CNYRUBF/chart.svg) · [Сделки](results/top_026_CNYRUBF/trades.csv) · [Капитал](results/top_026_CNYRUBF/equity.csv)|
|[27](results/top_027_CNYRUBF)|CNYRUBF|SMA 27|3.8|1.5|0.1%|1.1%|-0.09|-0.02|1.00|4.44|188|[График](results/top_027_CNYRUBF/chart.svg) · [Сделки](results/top_027_CNYRUBF/trades.csv) · [Капитал](results/top_027_CNYRUBF/equity.csv)|
|[28](results/top_028_CNYRUBF)|CNYRUBF|SMA 27|3.8|2|0.1%|1.1%|-0.09|-0.02|1.00|4.44|188|[График](results/top_028_CNYRUBF/chart.svg) · [Сделки](results/top_028_CNYRUBF/trades.csv) · [Капитал](results/top_028_CNYRUBF/equity.csv)|
|[29](results/top_029_CNYRUBF)|CNYRUBF|SMA 27|3.8|3|0.1%|1.1%|-0.09|-0.02|1.00|4.44|188|[График](results/top_029_CNYRUBF/chart.svg) · [Сделки](results/top_029_CNYRUBF/trades.csv) · [Капитал](results/top_029_CNYRUBF/equity.csv)|
|[30](results/top_030_CNYRUBF)|CNYRUBF|SMA 28|3.6|1.5|0.1%|1.1%|-0.45|-0.08|0.98|6.24|241|[График](results/top_030_CNYRUBF/chart.svg) · [Сделки](results/top_030_CNYRUBF/trades.csv) · [Капитал](results/top_030_CNYRUBF/equity.csv)|
|[31](results/top_031_CNYRUBF)|CNYRUBF|SMA 28|3.6|2|0.1%|1.1%|-0.45|-0.08|0.98|6.24|241|[График](results/top_031_CNYRUBF/chart.svg) · [Сделки](results/top_031_CNYRUBF/trades.csv) · [Капитал](results/top_031_CNYRUBF/equity.csv)|
|[32](results/top_032_CNYRUBF)|CNYRUBF|SMA 28|3.6|3|0.1%|1.1%|-0.45|-0.08|0.98|6.24|241|[График](results/top_032_CNYRUBF/chart.svg) · [Сделки](results/top_032_CNYRUBF/trades.csv) · [Капитал](results/top_032_CNYRUBF/equity.csv)|
|[33](results/top_033_CNYRUBF)|CNYRUBF|SMA 32|3.5|1.5|0.1%|1.1%|-0.60|-0.10|0.98|3.10|286|[График](results/top_033_CNYRUBF/chart.svg) · [Сделки](results/top_033_CNYRUBF/trades.csv) · [Капитал](results/top_033_CNYRUBF/equity.csv)|
|[34](results/top_034_CNYRUBF)|CNYRUBF|SMA 32|3.5|2|0.1%|1.1%|-0.60|-0.10|0.98|3.10|286|[График](results/top_034_CNYRUBF/chart.svg) · [Сделки](results/top_034_CNYRUBF/trades.csv) · [Капитал](results/top_034_CNYRUBF/equity.csv)|
|[35](results/top_035_CNYRUBF)|CNYRUBF|SMA 32|3.5|3|0.1%|1.1%|-0.60|-0.10|0.98|3.10|286|[График](results/top_035_CNYRUBF/chart.svg) · [Сделки](results/top_035_CNYRUBF/trades.csv) · [Капитал](results/top_035_CNYRUBF/equity.csv)|
|[36](results/top_036_CNYRUBF)|CNYRUBF|SMA 32|3.5|2.5|0.1%|1.1%|-0.60|-0.10|0.98|3.10|286|[График](results/top_036_CNYRUBF/chart.svg) · [Сделки](results/top_036_CNYRUBF/trades.csv) · [Капитал](results/top_036_CNYRUBF/equity.csv)|
|[37](results/top_037_CNYRUBF)|CNYRUBF|SMA 32|3.6|1.5|0.1%|1.1%|-0.60|-0.11|0.98|4.44|266|[График](results/top_037_CNYRUBF/chart.svg) · [Сделки](results/top_037_CNYRUBF/trades.csv) · [Капитал](results/top_037_CNYRUBF/equity.csv)|
|[38](results/top_038_CNYRUBF)|CNYRUBF|SMA 29|3.5|1|0.1%|1.9%|-0.97|-0.12|0.96|8.41|224|[График](results/top_038_CNYRUBF/chart.svg) · [Сделки](results/top_038_CNYRUBF/trades.csv) · [Капитал](results/top_038_CNYRUBF/equity.csv)|
|[39](results/top_039_CNYRUBF)|CNYRUBF|SMA 29|3.9|1.5|0.1%|1.1%|-0.68|-0.15|0.97|4.32|183|[График](results/top_039_CNYRUBF/chart.svg) · [Сделки](results/top_039_CNYRUBF/trades.csv) · [Капитал](results/top_039_CNYRUBF/equity.csv)|
|[40](results/top_040_CNYRUBF)|CNYRUBF|SMA 28|3.9|1.5|0.1%|1.1%|-0.81|-0.18|0.96|4.08|174|[График](results/top_040_CNYRUBF/chart.svg) · [Сделки](results/top_040_CNYRUBF/trades.csv) · [Капитал](results/top_040_CNYRUBF/equity.csv)|
|[41](results/top_041_CNYRUBF)|CNYRUBF|SMA 28|3.9|2|0.1%|1.1%|-0.81|-0.18|0.96|4.08|174|[График](results/top_041_CNYRUBF/chart.svg) · [Сделки](results/top_041_CNYRUBF/trades.csv) · [Капитал](results/top_041_CNYRUBF/equity.csv)|
|[42](results/top_042_CNYRUBF)|CNYRUBF|SMA 28|3.9|3|0.1%|1.1%|-0.81|-0.18|0.96|4.08|174|[График](results/top_042_CNYRUBF/chart.svg) · [Сделки](results/top_042_CNYRUBF/trades.csv) · [Капитал](results/top_042_CNYRUBF/equity.csv)|
|[43](results/top_043_CNYRUBF)|CNYRUBF|SMA 28|3.9|2.5|0.1%|1.1%|-0.81|-0.18|0.96|4.08|174|[График](results/top_043_CNYRUBF/chart.svg) · [Сделки](results/top_043_CNYRUBF/trades.csv) · [Капитал](results/top_043_CNYRUBF/equity.csv)|
|[44](results/top_044_CNYRUBF)|CNYRUBF|SMA 28|3.6|1|0.1%|1.8%|-1.64|-0.22|0.93|7.33|217|[График](results/top_044_CNYRUBF/chart.svg) · [Сделки](results/top_044_CNYRUBF/trades.csv) · [Капитал](results/top_044_CNYRUBF/equity.csv)|
|[45](results/top_045_CNYRUBF)|CNYRUBF|SMA 30|3.4|1|0.2%|2%|-2.64|-0.28|0.92|8.16|172|[График](results/top_045_CNYRUBF/chart.svg) · [Сделки](results/top_045_CNYRUBF/trades.csv) · [Капитал](results/top_045_CNYRUBF/equity.csv)|
|[46](results/top_046_CNYRUBF)|CNYRUBF|SMA 30|3.6|1|0.1%|1.8%|-2.39|-0.35|0.91|7.57|225|[График](results/top_046_CNYRUBF/chart.svg) · [Сделки](results/top_046_CNYRUBF/trades.csv) · [Капитал](results/top_046_CNYRUBF/equity.csv)|
|[47](results/top_047_CNYRUBF)|CNYRUBF|SMA 27|3.9|2|0.1%|1.1%|-1.77|-0.39|0.91|5.04|172|[График](results/top_047_CNYRUBF/chart.svg) · [Сделки](results/top_047_CNYRUBF/trades.csv) · [Капитал](results/top_047_CNYRUBF/equity.csv)|
|[48](results/top_048_CNYRUBF)|CNYRUBF|SMA 27|3.9|1.5|0.1%|1.1%|-1.77|-0.39|0.91|5.04|172|[График](results/top_048_CNYRUBF/chart.svg) · [Сделки](results/top_048_CNYRUBF/trades.csv) · [Капитал](results/top_048_CNYRUBF/equity.csv)|
|[49](results/top_049_CNYRUBF)|CNYRUBF|SMA 27|3.9|3|0.1%|1.1%|-1.77|-0.39|0.91|5.04|172|[График](results/top_049_CNYRUBF/chart.svg) · [Сделки](results/top_049_CNYRUBF/trades.csv) · [Капитал](results/top_049_CNYRUBF/equity.csv)|
|[50](results/top_050_CNYRUBF)|CNYRUBF|SMA 27|3.9|2.5|0.1%|1.1%|-1.77|-0.39|0.91|5.04|172|[График](results/top_050_CNYRUBF/chart.svg) · [Сделки](results/top_050_CNYRUBF/trades.csv) · [Капитал](results/top_050_CNYRUBF/equity.csv)|
|[51](results/top_051_CNYRUBF)|CNYRUBF|SMA 29|3.7|1|0.1%|1.8%|-2.92|-0.44|0.87|7.15|196|[График](results/top_051_CNYRUBF/chart.svg) · [Сделки](results/top_051_CNYRUBF/trades.csv) · [Капитал](results/top_051_CNYRUBF/equity.csv)|
|[52](results/top_052_CNYRUBF)|CNYRUBF|SMA 29|3.7|1.5|0.1%|1.1%|-2.37|-0.47|0.90|5.76|217|[График](results/top_052_CNYRUBF/chart.svg) · [Сделки](results/top_052_CNYRUBF/trades.csv) · [Капитал](results/top_052_CNYRUBF/equity.csv)|
|[53](results/top_053_CNYRUBF)|CNYRUBF|SMA 24|3.8|3|0.1%|1.1%|-2.16|-0.49|0.88|6.24|167|[График](results/top_053_CNYRUBF/chart.svg) · [Сделки](results/top_053_CNYRUBF/trades.csv) · [Капитал](results/top_053_CNYRUBF/equity.csv)|
|[54](results/top_054_CNYRUBF)|CNYRUBF|SMA 24|3.8|2|0.1%|1.1%|-2.16|-0.49|0.88|6.24|167|[График](results/top_054_CNYRUBF/chart.svg) · [Сделки](results/top_054_CNYRUBF/trades.csv) · [Капитал](results/top_054_CNYRUBF/equity.csv)|
|[55](results/top_055_CNYRUBF)|CNYRUBF|SMA 31|3.6|1|0.1%|1.8%|-3.59|-0.51|0.87|8.17|235|[График](results/top_055_CNYRUBF/chart.svg) · [Сделки](results/top_055_CNYRUBF/trades.csv) · [Капитал](results/top_055_CNYRUBF/equity.csv)|
|[56](results/top_056_CNYRUBF)|CNYRUBF|SMA 29|3.6|1|0.1%|1.8%|-3.69|-0.52|0.85|7.69|220|[График](results/top_056_CNYRUBF/chart.svg) · [Сделки](results/top_056_CNYRUBF/trades.csv) · [Капитал](results/top_056_CNYRUBF/equity.csv)|
|[57](results/top_057_CNYRUBF)|CNYRUBF|SMA 25|3.9|1.5|0.1%|1.1%|-2.51|-0.59|0.86|6.00|160|[График](results/top_057_CNYRUBF/chart.svg) · [Сделки](results/top_057_CNYRUBF/trades.csv) · [Капитал](results/top_057_CNYRUBF/equity.csv)|
|[58](results/top_058_CNYRUBF)|CNYRUBF|SMA 25|3.9|2|0.1%|1.1%|-2.51|-0.59|0.86|6.00|160|[График](results/top_058_CNYRUBF/chart.svg) · [Сделки](results/top_058_CNYRUBF/trades.csv) · [Капитал](results/top_058_CNYRUBF/equity.csv)|
|[59](results/top_059_CNYRUBF)|CNYRUBF|SMA 25|3.9|3|0.1%|1.1%|-2.51|-0.59|0.86|6.00|160|[График](results/top_059_CNYRUBF/chart.svg) · [Сделки](results/top_059_CNYRUBF/trades.csv) · [Капитал](results/top_059_CNYRUBF/equity.csv)|
|[60](results/top_060_CNYRUBF)|CNYRUBF|SMA 31|3.7|1|0.1%|1.8%|-4.75|-0.70|0.80|8.23|213|[График](results/top_060_CNYRUBF/chart.svg) · [Сделки](results/top_060_CNYRUBF/trades.csv) · [Капитал](results/top_060_CNYRUBF/equity.csv)|
|[61](results/top_061_CNYRUBF)|CNYRUBF|SMA 28|4|1.5|0.1%|1.1%|-3.08|-0.74|0.83|4.44|163|[График](results/top_061_CNYRUBF/chart.svg) · [Сделки](results/top_061_CNYRUBF/trades.csv) · [Капитал](results/top_061_CNYRUBF/equity.csv)|
|[62](results/top_062_CNYRUBF)|CNYRUBF|SMA 28|4|2|0.1%|1.1%|-3.08|-0.74|0.83|4.44|163|[График](results/top_062_CNYRUBF/chart.svg) · [Сделки](results/top_062_CNYRUBF/trades.csv) · [Капитал](results/top_062_CNYRUBF/equity.csv)|
|[63](results/top_063_CNYRUBF)|CNYRUBF|SMA 32|3.7|1|0.1%|1.8%|-5.47|-0.83|0.78|8.54|219|[График](results/top_063_CNYRUBF/chart.svg) · [Сделки](results/top_063_CNYRUBF/trades.csv) · [Капитал](results/top_063_CNYRUBF/equity.csv)|
|[64](results/top_064_CNYRUBF)|CNYRUBF|SMA 26|3.9|2|0.2%|0.8%|-4.66|-0.92|0.83|6.32|157|[График](results/top_064_CNYRUBF/chart.svg) · [Сделки](results/top_064_CNYRUBF/trades.csv) · [Капитал](results/top_064_CNYRUBF/equity.csv)|
|[65](results/top_065_CNYRUBF)|CNYRUBF|SMA 26|3.9|1.5|0.2%|0.8%|-4.66|-0.92|0.83|6.32|157|[График](results/top_065_CNYRUBF/chart.svg) · [Сделки](results/top_065_CNYRUBF/trades.csv) · [Капитал](results/top_065_CNYRUBF/equity.csv)|
|[66](results/top_066_CNYRUBF)|CNYRUBF|SMA 26|3.9|3|0.2%|0.8%|-4.66|-0.92|0.83|6.32|157|[График](results/top_066_CNYRUBF/chart.svg) · [Сделки](results/top_066_CNYRUBF/trades.csv) · [Капитал](results/top_066_CNYRUBF/equity.csv)|
|[67](results/top_067_CNYRUBF)|CNYRUBF|SMA 26|3.9|2.5|0.2%|0.8%|-4.66|-0.92|0.83|6.32|157|[График](results/top_067_CNYRUBF/chart.svg) · [Сделки](results/top_067_CNYRUBF/trades.csv) · [Капитал](results/top_067_CNYRUBF/equity.csv)|
|[68](results/top_068_CNYRUBF)|CNYRUBF|SMA 33|3.7|1|0.1%|1.8%|-6.19|-0.94|0.76|8.42|225|[График](results/top_068_CNYRUBF/chart.svg) · [Сделки](results/top_068_CNYRUBF/trades.csv) · [Капитал](results/top_068_CNYRUBF/equity.csv)|
|[69](results/top_069_CNYRUBF)|CNYRUBF|SMA 33|3.6|2|0.1%|0.9%|-4.88|-0.95|0.84|7.29|285|[График](results/top_069_CNYRUBF/chart.svg) · [Сделки](results/top_069_CNYRUBF/trades.csv) · [Капитал](results/top_069_CNYRUBF/equity.csv)|
|[70](results/top_070_CNYRUBF)|CNYRUBF|SMA 33|3.6|3|0.1%|0.9%|-4.88|-0.95|0.84|7.29|285|[График](results/top_070_CNYRUBF/chart.svg) · [Сделки](results/top_070_CNYRUBF/trades.csv) · [Капитал](results/top_070_CNYRUBF/equity.csv)|
|[71](results/top_071_CNYRUBF)|CNYRUBF|SMA 33|3.6|2.5|0.1%|0.9%|-4.88|-0.95|0.84|7.29|285|[График](results/top_071_CNYRUBF/chart.svg) · [Сделки](results/top_071_CNYRUBF/trades.csv) · [Капитал](results/top_071_CNYRUBF/equity.csv)|
|[72](results/top_072_CNYRUBF)|CNYRUBF|SMA 34|3.6|2|0.1%|0.9%|-6.73|-1.33|0.79|8.01|293|[График](results/top_072_CNYRUBF/chart.svg) · [Сделки](results/top_072_CNYRUBF/trades.csv) · [Капитал](results/top_072_CNYRUBF/equity.csv)|
|[73](results/top_073_CNYRUBF)|CNYRUBF|SMA 28|3.8|1|2.5 ATR|средняя|-6.17|-1.55|0.74|6.38|221|[График](results/top_073_CNYRUBF/chart.svg) · [Сделки](results/top_073_CNYRUBF/trades.csv) · [Капитал](results/top_073_CNYRUBF/equity.csv)|
|[74](results/top_074_CNYRUBF)|CNYRUBF|SMA 28|3.9|1|2.5 ATR|средняя|-5.69|-1.57|0.73|5.82|193|[График](results/top_074_CNYRUBF/chart.svg) · [Сделки](results/top_074_CNYRUBF/trades.csv) · [Капитал](results/top_074_CNYRUBF/equity.csv)|
|[75](results/top_075_CNYRUBF)|CNYRUBF|EMA 59|4.5|2.5|нет|средняя|-13.91|-1.60|0.53|15.62|133|[График](results/top_075_CNYRUBF/chart.svg) · [Сделки](results/top_075_CNYRUBF/trades.csv) · [Капитал](results/top_075_CNYRUBF/equity.csv)|
|[76](results/top_076_CNYRUBF)|CNYRUBF|EMA 59|4.5|2|нет|средняя|-13.91|-1.60|0.53|15.62|133|[График](results/top_076_CNYRUBF/chart.svg) · [Сделки](results/top_076_CNYRUBF/trades.csv) · [Капитал](results/top_076_CNYRUBF/equity.csv)|
|[77](results/top_077_CNYRUBF)|CNYRUBF|EMA 59|4.5|3|нет|средняя|-13.91|-1.60|0.53|15.62|133|[График](results/top_077_CNYRUBF/chart.svg) · [Сделки](results/top_077_CNYRUBF/trades.csv) · [Капитал](results/top_077_CNYRUBF/equity.csv)|
|[78](results/top_078_CNYRUBF)|CNYRUBF|SMA 29|3.9|1|2.5 ATR|средняя|-6.71|-1.69|0.71|6.93|204|[График](results/top_078_CNYRUBF/chart.svg) · [Сделки](results/top_078_CNYRUBF/trades.csv) · [Капитал](results/top_078_CNYRUBF/equity.csv)|
|[79](results/top_079_CNYRUBF)|CNYRUBF|EMA 58|4.5|2|нет|средняя|-16.02|-1.83|0.50|17.53|135|[График](results/top_079_CNYRUBF/chart.svg) · [Сделки](results/top_079_CNYRUBF/trades.csv) · [Капитал](results/top_079_CNYRUBF/equity.csv)|
|[80](results/top_080_CNYRUBF)|CNYRUBF|EMA 58|4.5|2.5|нет|средняя|-16.02|-1.83|0.50|17.53|135|[График](results/top_080_CNYRUBF/chart.svg) · [Сделки](results/top_080_CNYRUBF/trades.csv) · [Капитал](results/top_080_CNYRUBF/equity.csv)|
|[81](results/top_081_CNYRUBF)|CNYRUBF|EMA 58|4.5|3|нет|средняя|-16.02|-1.83|0.50|17.53|135|[График](results/top_081_CNYRUBF/chart.svg) · [Сделки](results/top_081_CNYRUBF/trades.csv) · [Капитал](results/top_081_CNYRUBF/equity.csv)|
|[82](results/top_082_CNYRUBF)|CNYRUBF|SMA 29|3.8|1|2.5 ATR|средняя|-7.38|-1.86|0.71|7.60|231|[График](results/top_082_CNYRUBF/chart.svg) · [Сделки](results/top_082_CNYRUBF/trades.csv) · [Капитал](results/top_082_CNYRUBF/equity.csv)|
|[83](results/top_083_CNYRUBF)|CNYRUBF|SMA 31|3.5|1.5|нет|средняя|-12.22|-2.08|0.69|13.60|331|[График](results/top_083_CNYRUBF/chart.svg) · [Сделки](results/top_083_CNYRUBF/trades.csv) · [Капитал](results/top_083_CNYRUBF/equity.csv)|
|[84](results/top_084_CNYRUBF)|CNYRUBF|SMA 28|3.7|1|2.5 ATR|средняя|-8.70|-2.17|0.68|8.90|252|[График](results/top_084_CNYRUBF/chart.svg) · [Сделки](results/top_084_CNYRUBF/trades.csv) · [Капитал](results/top_084_CNYRUBF/equity.csv)|
|[85](results/top_085_CNYRUBF)|CNYRUBF|SMA 20|3.6|1.5|0.1%|средняя|-4.17|-2.30|0.69|4.32|186|[График](results/top_085_CNYRUBF/chart.svg) · [Сделки](results/top_085_CNYRUBF/trades.csv) · [Капитал](results/top_085_CNYRUBF/equity.csv)|
|[86](results/top_086_CNYRUBF)|CNYRUBF|SMA 17|3.4|3|0.1%|средняя|-4.55|-2.44|0.67|4.57|198|[График](results/top_086_CNYRUBF/chart.svg) · [Сделки](results/top_086_CNYRUBF/trades.csv) · [Капитал](results/top_086_CNYRUBF/equity.csv)|
|[87](results/top_087_CNYRUBF)|CNYRUBF|SMA 32|3.6|1|2.5 ATR|средняя|-11.22|-2.49|0.67|11.40|324|[График](results/top_087_CNYRUBF/chart.svg) · [Сделки](results/top_087_CNYRUBF/trades.csv) · [Капитал](results/top_087_CNYRUBF/equity.csv)|
|[88](results/top_088_CNYRUBF)|CNYRUBF|SMA 33|3.5|1|нет|средняя|-16.56|-2.54|0.62|18.25|329|[График](results/top_088_CNYRUBF/chart.svg) · [Сделки](results/top_088_CNYRUBF/trades.csv) · [Капитал](results/top_088_CNYRUBF/equity.csv)|
|[89](results/top_089_CNYRUBF)|CNYRUBF|SMA 22|3.6|2|0.2%|средняя|-7.31|-2.54|0.66|7.94|225|[График](results/top_089_CNYRUBF/chart.svg) · [Сделки](results/top_089_CNYRUBF/trades.csv) · [Капитал](results/top_089_CNYRUBF/equity.csv)|
|[90](results/top_090_CNYRUBF)|CNYRUBF|SMA 33|3.6|1|2.5 ATR|средняя|-12.62|-2.66|0.65|12.62|330|[График](results/top_090_CNYRUBF/chart.svg) · [Сделки](results/top_090_CNYRUBF/trades.csv) · [Капитал](results/top_090_CNYRUBF/equity.csv)|
|[91](results/top_091_CNYRUBF)|CNYRUBF|SMA 32|3.5|1|нет|средняя|-17.25|-2.75|0.60|18.69|330|[График](results/top_091_CNYRUBF/chart.svg) · [Сделки](results/top_091_CNYRUBF/trades.csv) · [Капитал](results/top_091_CNYRUBF/equity.csv)|
|[92](results/top_092_CNYRUBF)|CNYRUBF|SMA 19|3.4|2.5|0.2%|средняя|-8.56|-2.84|0.63|9.26|252|[График](results/top_092_CNYRUBF/chart.svg) · [Сделки](results/top_092_CNYRUBF/trades.csv) · [Капитал](results/top_092_CNYRUBF/equity.csv)|
|[93](results/top_093_CNYRUBF)|CNYRUBF|SMA 19|3.5|1.5|0.1%|средняя|-5.16|-2.86|0.65|5.34|205|[График](results/top_093_CNYRUBF/chart.svg) · [Сделки](results/top_093_CNYRUBF/trades.csv) · [Капитал](results/top_093_CNYRUBF/equity.csv)|
|[94](results/top_094_CNYRUBF)|CNYRUBF|SMA 22|3.7|1.5|0.1%|средняя|-5.50|-2.95|0.61|5.73|184|[График](results/top_094_CNYRUBF/chart.svg) · [Сделки](results/top_094_CNYRUBF/trades.csv) · [Капитал](results/top_094_CNYRUBF/equity.csv)|
|[95](results/top_095_CNYRUBF)|CNYRUBF|SMA 34|3.6|1|2.5 ATR|средняя|-14.71|-2.95|0.62|14.90|343|[График](results/top_095_CNYRUBF/chart.svg) · [Сделки](results/top_095_CNYRUBF/trades.csv) · [Капитал](results/top_095_CNYRUBF/equity.csv)|
|[96](results/top_096_CNYRUBF)|CNYRUBF|SMA 31|3.5|1|2.5 ATR|средняя|-13.90|-2.96|0.63|14.10|358|[График](results/top_096_CNYRUBF/chart.svg) · [Сделки](results/top_096_CNYRUBF/trades.csv) · [Капитал](results/top_096_CNYRUBF/equity.csv)|
|[97](results/top_097_CNYRUBF)|CNYRUBF|SMA 23|3.4|1.5|1.5 ATR|средняя|-10.69|-3.32|0.61|11.17|334|[График](results/top_097_CNYRUBF/chart.svg) · [Сделки](results/top_097_CNYRUBF/trades.csv) · [Капитал](results/top_097_CNYRUBF/equity.csv)|
|[98](results/top_098_CNYRUBF)|CNYRUBF|SMA 22|3.3|1|1.5 ATR|средняя|-12.81|-3.91|0.58|13.21|374|[График](results/top_098_CNYRUBF/chart.svg) · [Сделки](results/top_098_CNYRUBF/trades.csv) · [Капитал](results/top_098_CNYRUBF/equity.csv)|
|[99](results/top_099_CNYRUBF)|CNYRUBF|SMA 22|3.3|1.5|0.2%|средняя|-14.92|-4.45|0.57|15.25|369|[График](results/top_099_CNYRUBF/chart.svg) · [Сделки](results/top_099_CNYRUBF/trades.csv) · [Капитал](results/top_099_CNYRUBF/equity.csv)|
|[100](results/top_100_CNYRUBF)|CNYRUBF|SMA 23|3.3|1.5|0.1%|средняя|-12.82|-5.50|0.53|13.34|377|[График](results/top_100_CNYRUBF/chart.svg) · [Сделки](results/top_100_CNYRUBF/trades.csv) · [Капитал](results/top_100_CNYRUBF/equity.csv)|
