# Лабораторная. Смены курьеров: два дня и витрина

Номер варианта: 2 — «Зоны, ведущие нули»

Seed дня 2026-10-03: 44

Файл витрины: `features/shifts/dt=<день>/by-zone.parquet`

Каталог: бакет `ml-lab` в локальном MinIO (RustFS), консоль http://localhost:9001/browser/ml-lab ; код — `practice2/lab/`, логи всех запусков — `practice2/lab/logs/`.

## Паспорт среды

- ОС / машина: macOS-26.6-arm64-arm-64bit, Apple M1 Pro
- Python: 3.12.12
- pandas / pyarrow: 2.2.3 / 17.0.0 (numpy 2.0.2)
- MinIO: compose `ml-course-lab`, образ `rustfs/rustfs:1.0.0`, Docker 27.5.1

## День 2026-10-02

| Слой | Ключ | Байты | SHA-256 |
|---|---|---|---|
| raw | raw/shifts/dt=2026-10-02/part-0001.csv | 2 774 534 | `b41087716aca5db6bfa331d63a68e0bae6ba7b306c93950aa38277b41469c40c` |
| staging | staging/shifts/dt=2026-10-02/part-0001.parquet | 298 686 | `8986ec2a1f958ad7f01ce272424cd2619290deddb8846d25b0e286503642bad1` |

row_groups: 4 (row_group_size=10000, сжатие zstd). Схема: `courier_id`, `shift_date`, `hub`, `note`, `zone` — string; `stops`, `km` — int64; `night` — bool.

_SUCCESS: да (`success=True`, записан последним)

Вывод `PYTHONPATH=src python src/upload_day1.py`:

```text
day=2026-10-02 bucket=ml-lab
raw_key=raw/shifts/dt=2026-10-02/part-0001.csv sha256=b41087716aca5db6bfa331d63a68e0bae6ba7b306c93950aa38277b41469c40c bytes=2774534
stg_key=staging/shifts/dt=2026-10-02/part-0001.parquet sha256=8986ec2a1f958ad7f01ce272424cd2619290deddb8846d25b0e286503642bad1 bytes=298686
success=True
LAYERS_OK
```

## Замер дня 2026-10-02

Колонки `stops`, `hub`, `km`. Warmup выброшен. Три прогона, в таблицу медиана. Время в секундах.

| Формат | Прогон 1 | Прогон 2 | Прогон 3 | Медиана | Строк |
|---|---|---|---|---|---|
| CSV | 0.0175 | 0.0174 | 0.0192 | 0.0175 | 40 000 |
| Parquet | 0.0070 | 0.0107 | 0.0063 | 0.0070 | 40 000 |

Parquet в 9.3 раза меньше по байтам (298 686 против 2 774 534) и на этих трёх колонках читается примерно в 2.5 раза быстрее.

Вывод `python src/benchmark.py`:

```text
row_groups=4
csv_bytes=2774534
parquet_bytes=298686
columns=['stops', 'hub', 'km']
rows csv=40000 parquet=40000
csv_s=[0.017484832998889033, 0.017351958000290324, 0.01915625000037835] median=0.0175
parquet_s=[0.0070355839998228475, 0.010703416999604087, 0.0063045000006241025] median=0.0070
```

## Что не утверждаю

- Сравнивал только три колонки `stops`, `hub`, `km` — про чтение всего файла или колонки `note` выводов не делаю.
- Коэффициент 9.3× по байтам и 2.5× по времени — для этих 40 000 строк, этого генератора и этой машины (M1 Pro), не закон.
- Абсолютные миллисекунды на другой машине будут другими; сравнивается только CSV против Parquet на одной машине.

## Самостоятельная часть

Витрина: читаю `staging` Parquet колонками `zone, stops, km, night` (без `note`), группирую по `zone` без фильтра, пишу `zone` (string, нули на месте: `0000`, `0001`, …), `n_shifts`, `mean_km`, `sum_stops` (int64), `night_share` (0..1). Сжатие zstd, рядом `metadata.json` с `dataset=shifts`, `layer=features`, `dt`, колонками, числом строк и `source_parquet`.

День 2026-10-03 не стёр день 2026-10-02: да (строка `DAY10_STILL_THERE`).

Число строк витрины: 80 в каждом дне (зоны `0000`–`0079`).

Повторный запуск не удвоил part: да — после второго запуска `part-0001 count: raw=2 staging=2` (по одному на день), в бакете ровно 14 объектов.

Вывод `PYTHONPATH=src python src/run_day2.py` (второй запуск, первый идентичен — `logs/08_run_day2_first.txt`):

```text
features dt=2026-10-02 path=data/features-day1.parquet rows=80
features dt=2026-10-03 path=data/features-day2.parquet rows=80
--- 1. features 2026-10-02
feat_key=features/shifts/dt=2026-10-02/by-zone.parquet sha256=ea249b1652530b6acde61449292e1c3ce7fe7a0150e524f0a6037f838eaf0148 bytes=5892
features_success=True
FEATURES_OK
--- 2. raw + staging 2026-10-03
day=2026-10-03 bucket=ml-lab
raw_key=raw/shifts/dt=2026-10-03/part-0001.csv sha256=d9ae7aebe365177fc2e34c2fd61485ac5d0419add6d0ce765f6e17a539ad54af bytes=2775725
stg_key=staging/shifts/dt=2026-10-03/part-0001.parquet sha256=f0bd878f83d21a858e03d2443a0ba470b1c376537ad8b3c193c3d8b567afa6d5 bytes=298818
success=True
LAYERS_OK
--- 3. features 2026-10-03
feat_key=features/shifts/dt=2026-10-03/by-zone.parquet sha256=6b4853e29d4b6384662c97025628d116177254a016c92b1a7c21487525ade82f bytes=5893
features_success=True
FEATURES_OK
--- 4. день 2026-10-02 на месте?
raw/shifts/dt=2026-10-02/part-0001.csv exists=True
staging/shifts/dt=2026-10-02/_SUCCESS exists=True
features/shifts/dt=2026-10-02/_SUCCESS exists=True
DAY10_STILL_THERE
part-0001 count: raw=2 staging=2
INDEPENDENT_OK
```

Вывод `PYTHONPATH=src pytest -q` (MinIO остановлен на время теста):

```text
..                                                                       [100%]
2 passed, 31 warnings in 4.57s
```

Предупреждения — `DeprecationWarning` от `datetime.utcnow()` внутри botocore, к лабораторной не относятся.

## Вопрос варианта

[two_hashes] Два digest.

SHA-256 считается от байтов файла, а не от смысла данных. Raw — это текст CSV (2 774 534 байта), staging — бинарный Parquet со схемой, zstd-сжатием и четырьмя row groups (298 686 байт). Одни и те же 40 000 смен закодированы по-разному, поэтому digest `b410…c40c` и `8986…bad1` обязаны различаться. Ошибкой круга было бы несовпадение скачанной копии со своим же исходником — именно это проверяет `LAYERS_OK`, сравнивая каждый слой с ним самим после download. Связка в `metadata.json` описывает происхождение: день `dt`, схему, `rows=40000` и источник, из которого собран Parquet; у витрины — `source_parquet`. Один хеш на всё озеро менялся бы от любого нового дня и не показывал бы, какой объект и откуда испорчен. Хеш на объект плюс метаданные локализуют проблему до ключа и дня приёма.

## NOTES

См. NOTES.md.
