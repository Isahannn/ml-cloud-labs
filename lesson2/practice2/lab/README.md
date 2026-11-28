# Как запустить

Нужны Docker (Docker Desktop должен быть запущен) и Python 3.12.

## 1. Окружение и хранилище

```bash
cd /Users/isahan/Downloads/lesson2/practice2/lab
source .venv/bin/activate
docker compose up -d minio
docker compose ps
```

Если `.venv` нет или он сломан, создайте его заново. Нужен именно Python 3.12: на 3.13 не ставятся `numpy==2.0.2` и `pyarrow==17.0.0`.

```bash
uv venv --python 3.12
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Консоль хранилища: http://localhost:9001, логин `minio`, пароль `minio12345`. Бакет создаётся скриптом, вручную его создавать не нужно.

## 2. День 1 (2026-10-02)

```bash
python src/make_dataset.py
python src/to_parquet.py
PYTHONPATH=src python src/upload_day1.py   # в выводе должна быть строка LAYERS_OK
python src/benchmark.py
```

## 3. День 2 (2026-10-03, seed 44)

```bash
python src/make_dataset.py --seed 44 --out data/shifts-day2.csv
python src/to_parquet.py --src data/shifts-day2.csv --dst data/shifts-day2.parquet --meta data/metadata-day2.json --ingest-day 2026-10-03
PYTHONPATH=src python src/run_day2.py      # должны быть DAY10_STILL_THERE и INDEPENDENT_OK
```

## 4. Тесты

Docker для тестов не нужен: S3 подменяется `moto`.

```bash
PYTHONPATH=src pytest -q                   # ожидается: 2 passed
```

## Остановка

```bash
docker compose down
```

Вывод всех шагов из прошлого запуска лежит в `logs/`.
