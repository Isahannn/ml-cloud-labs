# Лабораторная работа

Python 3.9 или новее, Docker, свободные порты 9000 и 9001. `numpy` в зависимостях зафиксирован на 2.0.2.

Перед началом работы смотрите пример в папке `example/`: там обращения `tickets` и один день. Здесь сущность другая — смены курьеров `shifts`. Ключи примера вставлять нельзя.

Код общей части уже лежит в этой папке. Его запускают и читают. Писать с нуля нужно самостоятельную часть: витрину своего варианта, второй день ingest и тест, что день 02.10.2026 пережил день 03.10.2026.

Номер варианта по списку. День 02.10.2026, замер и тест префикса одинаковые у всех. Витрина, seed дня 03.10.2026 и вопрос в отчёте — из карточки варианта:

```bash
python show_variant.py 7
```

## Что сдаёте при показе лабораторной

- заполненный `REPORT.md`

В отчёте на проверку: ссылка на каталог, вывод `upload_day1.py` со строкой `LAYERS_OK`, вывод `benchmark.py`, вывод `pytest -q` (два passed, skip снят), вывод `run_day2.py` со строками `DAY10_STILL_THERE` и `INDEPENDENT_OK`.

## Данные
40 000 строк, seed дня 02.10.2026 равен 42. Колонки:

| Колонка    | Тип     | Смысл |
|------------|---------|--------------------------------------------------|
| courier_id | string  | `c` и шесть цифр, ведущие нули храним |
| shift_date | string  | дата смены внутри октября 2026, это не ключ слоя |
| hub        | string  | один из шести городов |
| stops      | int64   | число остановок |
| km         | int64   | километры |
| note       | string  | текст, в замер не читаем |
| night      | boolean | ночная смена |
| zone       | string  | четыре цифры, ведущие нули храним |

Ключ партиции — день ingest, не `shift_date`. День 02.10.2026 и день 03.10.2026 — два приёма данных, а не две строки внутри одного файла.

## Часть A.

Работайте из каталога `lab/`.

### 1. Окружение и MinIO

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d minio
docker compose ps
```

Windows: `.venv\Scripts\activate`.

Консоль: http://localhost:9001 , логин `minio` / `minio12345`. Интерфейс называется RustFS: публичный образ MinIO с Docker Hub удалён, API и порты те же. Бакет руками не создавайте: его создаст скрипт.

Прочитайте `src/s3util.py`. `load_dotenv` внутри клиента нет. Endpoint попадает в клиент только если переменная непустая. `delete_prefix` стирает объекты по префиксу и умеет листать страницы.

### 2. День 2026-10-02 на диске

```bash
python src/make_dataset.py
python src/to_parquet.py
```

В схеме `courier_id` и `zone` — string. `row_groups` около 4, не 40000. Если групп десятки тысяч, файл собран по строке: такой Parquet не сдаём.

`shift_date` внутри файла гуляет по октябрю. Ключ объекта всё равно `dt=2026-10-02`: это день, когда файл приняли.

### 3. Два слоя в бакет

```bash
PYTHONPATH=src python src/upload_day1.py
```

Успех: `LAYERS_OK` и `success=True`.

Ключи дня 02.10.2026:

- `raw/shifts/dt=2026-10-02/part-0001.csv`
- `staging/shifts/dt=2026-10-02/part-0001.parquet`
- `staging/shifts/dt=2026-10-02/metadata.json`
- `staging/shifts/dt=2026-10-02/_SUCCESS` пишется последним

Два sha256 разные. Это не ошибка: CSV и Parquet — разные байты. Повторный запуск не должен добавить второй `part`. Функция `publish_day` перед записью удаляет только префикс этого дня в `raw/` и `staging/`.

Скачанные копии лежат в `data/local/2026-10-02/`. Их съест замер. Не перезаписывайте эту папку файлами дня 03.10.2026.

### 4. Замер и паспорт

```bash
python src/benchmark.py
python - <<'PY'
import platform, pandas, pyarrow
print(platform.platform())
print(platform.python_version())
print("pandas", pandas.__version__)
print("pyarrow", pyarrow.__version__)
PY
```

Читаются уже скачанные файлы. Генерация, конвертация и download в таймер не входят. Колонки одни: `stops`, `hub`, `km`. Первое чтение каждого формата — warmup, в таблицу не пишется. Дальше три прогона, в отчёт — медиана. Число строк CSV и Parquet совпадает.

На 40 тысячах Parquet обычно меньше по байтам и не медленнее CSV на этих трёх колонках. Если у вас наоборот, не объявляйте формат бесполезным: приложите схему и `row_groups`. Абсолютные секунды соседа не опровергают ваши: это другая машина.

Заполните в `REPORT.md` паспорт, таблицу слоёв и таблицу замера.

### 5. Тест без живого MinIO

```bash
PYTHONPATH=src pytest -q
```

Сейчас ожидается `1 passed, 1 skipped`. Passed — день 02.10.2026: после удаления staging raw остаётся. Skipped — ваша самостоятельная часть. Тест не должен ходить в Docker. `S3_ENDPOINT` в фикстуре снимается. Если тест зелёный только при запущенном MinIO, это уже не юнит-тест.

## Часть B. Самостоятельно

Отталкиваемся от — `publish_day` в `src/publish.py` и тест `tests/test_day.py`.

### 6. Витрина своего варианта

Файл `src/features.py`, функция `build_summary`.

Сначала напечатайте карточку:

```bash
python show_variant.py 7
```

Подставьте свой номер. Читайте staging Parquet, не CSV. Колонки чтения — поле «читать из Parquet» в карточке. Текст `note` не открывайте.

Группируйте по указанному полю, примените фильтр из карточки и запишите перечисленные колонки. Имя файла в бакете — поле «файл витрины». В `src/publish.py` замените строку `name = "by-hub.parquet"` на имя своего варианта.

Запишите Parquet со сжатием `zstd` и рядом `metadata.json`: `dataset=shifts`, `layer=features`, `dt` равен дню ingest, список колонок, число строк витрины, путь к исходному parquet. Напечатайте путь и число строк. Ориентир числа строк тоже в карточке: у хабов это 6, у ночи — 2, у зон — десятки, не 40000.

День 02.10.2026 считайте из `data/shifts.parquet` в `data/features-day1.parquet` и `data/features-day1.json`.

Таблица всех 14 вариантов — в конце этого файла. Карточка `show_variant.py` дублирует одну строку вместе с текстом вопроса.

### 7. Опубликовать витрину и принять день 03.10.2026

Допишите `publish_features` в `src/publish.py`.

Образец — `publish_day`, но другие правила:

- удалять только `features/shifts/dt={day}/`;
- не вызывать `delete_prefix` для `raw/` и `staging/` и не стирать другой день;
- залить parquet и metadata;
- `_SUCCESS` с телом `ok\n` записать последним;
- скачать копию в `data/local/{day}/features.parquet`, сверить sha256;
- напечатать `FEATURES_OK` или `FEATURES_MISMATCH`.

Ключи уже собраны функциями `features_key`, `features_meta_key`, `features_ok_key`.

День 03.10.2026 — новый приём, другой seed. Из каталога `lab/`:

```bash
python src/make_dataset.py --seed SEED --out data/shifts-day2.csv
python src/to_parquet.py --src data/shifts-day2.csv --dst data/shifts-day2.parquet --meta data/metadata-day2.json --ingest-day 2026-10-03
```

`SEED` — число из карточки варианта, у варианта 1 это 43. День 02.10.2026 остаётся seed 42.

Витрину дня 03.10.2026 посчитайте из `data/shifts-day2.parquet` в `data/features-day2.parquet` и `data/features-day2.json`.

Файл `src/run_day2.py` должен по порядку:

1. Опубликовать features дня `2026-10-02`.
2. Опубликовать raw и staging дня `2026-10-03` через уже готовую `publish_day`.
3. Опубликовать features дня `2026-10-03`.
4. Проверить через `object_exists`, что у дня 02.10.2026 живы raw, staging `_SUCCESS` и features `_SUCCESS`.
5. Напечатать `DAY10_STILL_THERE` или `DAY10_LOST`.
6. Если день 03.10.2026 дал `LAYERS_OK`, обе витрины дали `FEATURES_OK` и день 02.10.2026 на месте — напечатать `INDEPENDENT_OK`, иначе `INDEPENDENT_FAIL`.

Запуск:

```bash
PYTHONPATH=src python src/run_day2.py
```

Повторите команду ещё раз. Число объектов `part-0001` не должно удвоиться: каждый день перед записью стирает только свой префикс.

Запрещённый префикс: `raw/shifts/` без `dt=...`. Он сотрёт оба дня. То же для `staging/shifts/` и `features/shifts/`.

### 8. Тест изоляции

В `tests/test_isolation.py` снимите `pytest.mark.skip`. Docker в тесте не нужен. Фикстуру окружения скопируйте по смыслу из `tests/test_day.py`: тестовые ключи и `delenv("S3_ENDPOINT")`.

Положите крошечные объекты, не настоящий Parquet на 40 тысяч строк. Достаточно `put_object` или `upload_file` короткого файла.

Ключи, которые должны существовать до удаления:

- `raw/shifts/dt=2026-10-02/part-0001.csv`
- `staging/shifts/dt=2026-10-02/_SUCCESS`
- `features/shifts/dt=2026-10-02/_SUCCESS`
- `raw/shifts/dt=2026-10-03/part-0001.csv`
- `staging/shifts/dt=2026-10-03/_SUCCESS`
- `features/shifts/dt=2026-10-03/_SUCCESS`

Дальше одна операция: `delete_prefix` только для `features/shifts/dt=2026-10-03/`.

Проверки:

- features `_SUCCESS` дня 03.10.2026 исчез;
- raw дня 02.10.2026 на месте;
- features `_SUCCESS` дня 02.10.2026 на месте;
- raw дня 03.10.2026 на месте.

```bash
PYTHONPATH=src pytest -q
```

Ожидание: `2 passed`, без skipped. Если тест падает при выключенном MinIO или проходит, ходя в него, ищите оставшийся `S3_ENDPOINT` и `load_dotenv` внутри `s3util.py`.

### 9. NOTES и отчёт

В `REPORT.md` допишите номер варианта, seed дня 03.10.2026, имя файла витрины, число строк витрины, что день 02.10.2026 пережил день 03.10.2026 и что повторный запуск не удвоил part. Туда же ответ на вопрос своего варианта, 80–140 слов.

## 14 вариантов

День 02.10.2026 у всех: seed 42, 40 000 строк, ключ `dt=2026-10-02`, замер колонок `stops`, `hub`, `km`. Ниже только самостоятельная витрина и день 03.10.2026. Полный текст вопроса: `python show_variant.py НОМЕР`.

| №  | Группировка| Файл витрины          | Seed дня 03.10.2026 | Фильтр      | Вопрос |
|----|------------|-----------------------|----|------------------------------|--------|
| 1  | hub        | by-hub.parquet        | 43 | нет                          | манифест `_SUCCESS` |
| 2  | zone       | by-zone.parquet       | 44 | нет, zone остаётся string    | два SHA-256 |
| 3  | shift_date | by-shift-date.parquet | 45 | нет                          | raw не переписывают |
| 4  | hub        | by-hub-night.parquet  | 46 | до группы: night == True     | витрина из staging |
| 5  | hub        | by-hub.parquet        | 47 | нет, метрики max и min       | warmup и медиана |
| 6  | zone       | by-zone.parquet       | 48 | после группы: n_shifts >= 30 | повторный приём |
| 7  | shift_date | by-shift-date.parquet | 49 | сортировка по дате           | одни колонки замера |
| 8  | hub        | by-hub.parquet        | 50 | нет, метрика day_share       | первая строка переноса |
| 9  | night      | by-night.parquet      | 51 | нет, две строки              | граница moto-теста |
| 10 | hub        | by-hub-busy.parquet   | 52 | до группы: stops >= 20       | row groups |
| 11 | zone       | by-zone-long.parquet  | 53 | до группы: km >= 40          | localhost и имя minio |
| 12 | hub        | by-hub.parquet        | 55 | нет, метрика km_per_stop     | конфигурация снаружи |
| 13 | zone       | by-zone.parquet       | 56 | топ-10 зон по n_shifts       | колонку note не читают |
| 14 | hub        | by-hub.parquet        | 57 | нет, метрика share           | граница дня ingest |
