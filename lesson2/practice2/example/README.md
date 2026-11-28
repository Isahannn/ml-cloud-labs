# Пример

Обращения в поддержку, один день ingest `2026-09-01`, 2000 строк. Клиент S3, два слоя, checksum, протокол замера, moto.

## Как прийти к результату

Кладём сырой CSV и рабочий Parquet так, чтобы завтра тот же код смотрел в Object Storage. Консоль MinIO — зеркало. Истина — строка `LAYERS_OK` и зелёный pytest.

`ticket_id` и `desk` — строки с ведущими нулями. Голый `read_csv` превратил бы `desk` в int. Колонку `body` в замер не берём: она делает CSV толще, а колоночный читатель имеет право её не открывать.

## Как запускать

Директория `example/`.
1. Окружение:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
На Windows активация: `.venv\Scripts\activate`.

2. MinIO.
```bash
docker compose up -d minio
docker compose ps
```
Консоль: http://localhost:9001 , логин `minio` / `minio12345`. На экране будет RustFS: образ `minio/minio`.

3. Сырой CSV и схема Parquet.
```bash
python src/make_dataset.py
python src/to_parquet.py
```
На экране должны быть `desk: string`, `ticket_id: string` и `row_groups=2`, не 2000.

4. Два слоя и круг checksum.

```bash
PYTHONPATH=src python src/upload_layers.py
```
Ждём `LAYERS_OK` и `success=True`. Два sha256 разные: байты CSV и Parquet разные. В консоли префиксы `raw/tickets/` и `staging/tickets/`, ключ `_SUCCESS` внутри дня. Повторный запуск не удваивает `part-0001`: префикс дня стирается перед записью.

5. Замер уже скачанных файлов. Download в таймер не входит.

```bash
python src/benchmark.py
```
Колонки: `priority`, `channel`, `wait_min`. Число строк совпадает.

6. Тест без Docker. Перед тестом клиент не должен видеть `S3_ENDPOINT`.

```bash
PYTHONPATH=src pytest -q
```
Один passed. Тест стирает staging дня и проверяет, что raw остался.
