# Отчёт. Лабораторная N.3 «Данные в облаке, ETL/ELT и Feature Store»

**Вариант:** 2 (`python show_variant.py 2 --apply`)

**Каталог:** `lesson3/practice3/lab/`, сданные модули — `src/staging.py`, `src/publish.py`, `src/feature.py`, `src/store.py`, `src/dag_tasks.py`. Логи — `logs/pytest.txt`, `logs/check.txt`.

## Паспорт среды

- ОС / машина: macOS-26.6-arm64-arm-64bit, Apple M1 Pro
- Python: 3.12.12
- pandas / pyarrow: 2.2.3 / 17.0.0 (numpy 2.0.2)

## Лента варианта 2

День `ds = 2026-09-02`. Клиенты: основной `c120`, второй `c220`, тихий `c320`, нет в ленте `c902`.

| order_id | client_id | event_time | amount | status | city_code |
|---|---|---|---|---|---|
| 1 | c120 | 05:30 | 114 | delivered | 000202 |
| 2 | c120 | 09:00 | 12 | delivered | 000202 |
| 3 | c120 | 10:30 | 19 | delivered | 000202 |
| 4 | c120 | 11:00 | 46 | hold | 000202 |
| 5 | c120 | 12:00 | 22 | delivered | 000202 |
| 6 | c120 | 15:00 | 5 | delivered | 000202 |
| 7 | c220 | 08:00 | 10 | delivered | 000012 |
| 8 | c220 | 14:00 | 52 | cancelled | 000012 |
| 9 | c320 | 08:00 | 6 | delivered | 000002 |

## Часть A. Слои дня 2026-09-02

`read_raw` читает CSV со словарём `DTYPES`: `city_code` остаётся строкой `000202`, `event_time` — текстом `2026-09-02T05:30:00`. `write_staging` пишет один Parquet: zstd, `row_group_size=64000`, без индекса pandas — на 9 строках одна row group.

`publish_day` стирает только `raw/orders/dt=2026-09-02/` и `staging/orders/dt=2026-09-02/`, затем пишет:

| Ключ | Что это |
|---|---|
| `raw/orders/dt=2026-09-02/part-0001.csv` | побайтовая копия сырья (ELT: лёг как пришёл) |
| `staging/orders/dt=2026-09-02/part-0001.parquet` | типизированный Parquet (ETL: схема посчитана в коде) |
| `staging/orders/dt=2026-09-02/metadata.json` | паспорт дня |
| `staging/orders/dt=2026-09-02/_SUCCESS` | `ok\n`, пишется последним |

Паспорт дня:

```json
{
  "layer": "staging",
  "dt": "2026-09-02",
  "rows": 9,
  "sha256": "a2480398c4e118423386ef0cdc47f2e713ff5b6607f7e560a415d3ce0bfafbaf",
  "compression": "zstd",
  "raw_step": "elt",
  "staging_step": "etl"
}
```

Два запуска подряд дали один sha256 (`IDEMPOTENT_OK`); лишний `part-0002` после повтора исчезает, соседний `dt=` не трогается (тест `test_rewrite_replaces_only_this_day`). Исходный `data/raw/orders.csv` не переписывается.

## Часть B. Признак order_sum_6h

Окно `(as_of − 6 ч; as_of]`, только `delivered`; клиента нет → `None`, клиент есть без заказов в окне → `0.0`. `as_of` приходит аргументом, `datetime.now()` не вызывается.

| client_id | as_of | значение | почему |
|---|---|---|---|
| c120 | 11:30 | 31 | 12 + 19; 114 в 05:30 ровно на левой границе — не входит; hold 46 не входит; 12:00 ещё не наступил |
| c120 | 12:00 | 53 | 12 + 19 + 22 |
| c120 | 05:30 | 114 | событие ровно в as_of входит |
| c120 | 10:30 | 145 | 114 + 12 + 19: левая граница 04:30 раньше 05:30 |
| c120 | 15:00 | 46 | 19 + 22 + 5; 09:00 ровно на левой границе — не входит |
| c220 | 12:00 | 10 | доставка в 08:00; отмена в 14:00 не входит |
| c220 | 14:00 | 0 | доставка 08:00 на левой границе, отмена не считается |
| c320 | 16:00 | 0 | доставка в 08:00 старше шести часов, клиент известен |
| c320 | 08:00 | 6 | доставка ровно в момент решения |
| c902 | 12:00 | пусто | клиента нет в ленте — это не ноль |

## Онлайн-полка и граф

`put_online` делает upsert (`INSERT … ON CONFLICT DO UPDATE`): два раза положить 53 — остаётся 53, не 106. `get_online` для отсутствующего клиента возвращает `None`.

Офлайн (история на момент решения) `c120 @ 11:30 = 31.0`; онлайн (последнее положенное на 12:00) `= 53.0`.

`dag_tasks.py`: `sense_raw` возвращает `ds` или бросает `FileNotFoundError`; `to_staging` вызывает `publish_day`; `to_online` считает `order_sum` на 12:00 и кладёт через `put_online`. Порядок `run_day` и граф `to_online(to_staging(sense_raw()))` не менялись.

## Вывод `python src/check.py`

```text
Вариант 2  ds=2026-09-02
macOS-26.6-arm64-arm-64bit
3.12.12
pandas 2.2.3
pyarrow 17.0.0
OK  c120 @ 11:30:00  got=31.0  expected=31.0
OK  c120 @ 12:00:00  got=53.0  expected=53.0
OK  c120 @ 05:30:00  got=114.0  expected=114.0
OK  c220 @ 12:00:00  got=10.0  expected=10.0
OK  c320 @ 16:00:00  got=0.0  expected=0.0
OK  c320 @ 08:00:00  got=6.0  expected=6.0
OK  c902 @ 12:00:00  got=None  expected=None
sha256=a2480398c4e118423386ef0cdc47f2e713ff5b6607f7e560a415d3ce0bfafbaf
raw_step=elt staging_step=etl
IDEMPOTENT_OK
офлайн c120 @ 11:30 = 31.0
онлайн последнее @ 12:00 = 53.0
STORE_OK
DAG_OK
LAYERS_OK
```

## Вывод `pytest -q`

```text
.............                                                            [100%]
13 passed in 17.97s
```

## Выводы

1. Raw и staging — разные обещания: raw хранит байты как пришли (ELT), staging — проверенную схему (ETL), где `city_code` не теряет нули.
2. Повтор дня идемпотентен: стирается только свой `dt=`, `_SUCCESS` последний, sha256 повторяется.
3. Офлайн-признак считается на момент решения (31 в 11:30), онлайн-полка хранит последнее значение (53 на 12:00); это два разных чтения одного признака, и upsert не даёт им удваиваться.
