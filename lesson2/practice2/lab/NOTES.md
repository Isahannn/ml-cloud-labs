# NOTES

- Окружение: venv на Python 3.12 (`uv venv --python 3.12`), потому что системный Python 3.13 не ставит зафиксированные `numpy==2.0.2` и `pyarrow==17.0.0` из колёс.
- Конфигурация снаружи кода: endpoint, ключи, регион и бакет приходят только из `.env`. При переносе на Object Storage меняются строки `.env` (первой — `S3_ENDPOINT`), а `s3util.py`, `publish.py` и ключи объектов (`raw/…`, `staging/…`, `features/…/dt=<день>/…`) остаются прежними.
- Изоляция дней: `publish_day` стирает только `raw/shifts/dt=<день>/` и `staging/shifts/dt=<день>/`, `publish_features` — только `features/shifts/dt=<день>/`. Префиксы без `dt=` нигде не удаляются.
- Тесты не ходят в Docker: фикстура снимает `S3_ENDPOINT`, S3 подменяется `moto`. `pytest -q` прогнан при остановленном MinIO — `2 passed`.
- Логи всех шагов: `logs/01…11_*.txt`.
