"""14 вариантов самостоятельной части лабораторной.

День 2026-10-02, генератор, замер и тест префикса одинаковые у всех.
Меняются витрина, seed дня 2026-10-03 и вопрос в отчёте.
Чужой номер сдавать нельзя.
"""

QUESTIONS = {
    "success_last": {
        "title": "Манифест",
        "prompt": (
            "Почему _SUCCESS пишут последним, а список объектов в консоли MinIO "
            "не заменяет манифест? Что увидит ночной пересчёт, если витрина уже "
            "лежит, а _SUCCESS вы положили до конца записи? 80–140 слов."
        ),
    },
    "two_hashes": {
        "title": "Два digest",
        "prompt": (
            "Почему SHA-256 raw CSV и staging Parquet разные и почему это не ошибка "
            "круга? Чем связка в metadata.json отличается от «одного хеша на всё озеро»? "
            "80–140 слов."
        ),
    },
    "raw_immutable": {
        "title": "Raw не переписывают",
        "prompt": (
            "Коллега хочет перезаписать raw, потому что zone прочитался как число. "
            "Почему так делать нельзя и какой ключ или какой день вы заведёте вместо "
            "правки? Что станет со staging? 80–140 слов."
        ),
    },
    "features_from_staging": {
        "title": "Откуда витрина",
        "prompt": (
            "Почему агрегация читает staging Parquet, а не CSV? Что ломается в обещании "
            "слоя, если features собраны из сырого текста? 80–140 слов."
        ),
    },
    "warmup": {
        "title": "Протокол замера",
        "prompt": (
            "Зачем выбрасывать первый прогон и писать медиану из трёх? Какой запрещённый "
            "вывод получится, если сравнить холодный CSV с уже прогретым Parquet или "
            "разные наборы колонок? 80–140 слов."
        ),
    },
    "idempotent_day": {
        "title": "Повторный приём",
        "prompt": (
            "Почему повторный запуск дня 03.10.2026 не должен удваивать part-0001 и какой префикс "
            "для этого стирают? Что произойдёт с днём 10, если стереть raw/shifts/ без даты? "
            "80–140 слов."
        ),
    },
    "same_columns": {
        "title": "Одни колонки",
        "prompt": (
            "Почему в замер не входит note, хотя она есть в файле? Объясните на своём "
            "прогоне, что именно сравнивают usecols и columns= в Parquet. 80–140 слов."
        ),
    },
    "endpoint_first": {
        "title": "Строка переноса",
        "prompt": (
            "Какая строка .env меняется первой при переходе на Object Storage и почему "
            "это не правка s3util.py? Что остаётся тем же в ключах объектов? 80–140 слов."
        ),
    },
    "unit_vs_minio": {
        "title": "Граница теста",
        "prompt": (
            "Зачем в фикстуре delenv(\"S3_ENDPOINT\")? Чем зелёный pytest при выключенном "
            "Docker отличается от теста, который ходит в живой MinIO? 80–140 слов."
        ),
    },
    "row_groups": {
        "title": "Row groups",
        "prompt": (
            "Что означает row_groups около 4 на 40 тысячах строк и почему row_groups=40000 "
            "сдавать нельзя? Свяжите это со схемой, а не с «файл просто появился». 80–140 слов."
        ),
    },
    "host_vs_container": {
        "title": "Два адреса",
        "prompt": (
            "Почему скрипт с хоста использует localhost:9000, а соседний контейнер "
            "обращался бы к http://minio:9000? Это один MinIO или два? 80–140 слов."
        ),
    },
    "no_card": {
        "title": "Без карты",
        "prompt": (
            "Почему лабораторная закрывается без бакета в Yandex Cloud? Что именно "
            "в NOTES доказывает переносимость, если кнопку в консоли вы не нажимали? "
            "80–140 слов."
        ),
    },
    "brand_outside": {
        "title": "Конфигурация снаружи",
        "prompt": (
            "Сформулируйте, что в вашем коде является глаголом API, а что конфигурацией. "
            "Почему смена бакета на Object Storage не требует новой функции upload. "
            "80–140 слов."
        ),
    },
    "note_unread": {
        "title": "Колонка, которую не читают",
        "prompt": (
            "Колонка note делает CSV толще. Почему колоночный читатель имеет право её "
            "не открывать и почему из этого не следует «Parquet всегда меньше в N раз»? "
            "80–140 слов."
        ),
    },
    "prefix_boundary": {
        "title": "Граница дня",
        "prompt": (
            "День ingest в ключе и shift_date внутри файла — разные вещи. Объясните на "
            "своих ключах, почему витрина по хабам всё равно лежит под dt= дня приёма, "
            "а не под каждой shift_date. 80–140 слов."
        ),
    },
}


VARIANTS = [
    {
        "id": 1,
        "title": "Хабы, доля ночных",
        "day2_seed": 43,
        "group_by": "hub",
        "object_name": "by-hub.parquet",
        "read_columns": ["hub", "stops", "km", "night"],
        "columns": [
            ("hub", "string, город"),
            ("n_shifts", "число смен"),
            ("mean_stops", "среднее число остановок"),
            ("sum_km", "сумма километров, целое"),
            ("night_share", "доля ночных смен, 0..1"),
        ],
        "filter": "без фильтра",
        "rows_hint": "6 хабов",
        "question": "success_last",
    },
    {
        "id": 2,
        "title": "Зоны, ведущие нули",
        "day2_seed": 44,
        "group_by": "zone",
        "object_name": "by-zone.parquet",
        "read_columns": ["zone", "stops", "km", "night"],
        "columns": [
            ("zone", "string, четыре цифры, нули на месте"),
            ("n_shifts", "число смен"),
            ("mean_km", "средние километры"),
            ("sum_stops", "сумма остановок, целое"),
            ("night_share", "доля ночных смен, 0..1"),
        ],
        "filter": "без фильтра",
        "rows_hint": "десятки зон, не 40000",
        "question": "two_hashes",
    },
    {
        "id": 3,
        "title": "Даты смен, не день ingest",
        "day2_seed": 45,
        "group_by": "shift_date",
        "object_name": "by-shift-date.parquet",
        "read_columns": ["shift_date", "stops", "km"],
        "columns": [
            ("shift_date", "string, дата смены"),
            ("n_shifts", "число смен"),
            ("mean_stops", "среднее число остановок"),
            ("mean_km", "средние километры"),
        ],
        "filter": "без фильтра",
        "rows_hint": "не больше 14 дат",
        "question": "raw_immutable",
    },
    {
        "id": 4,
        "title": "Только ночные смены по хабам",
        "day2_seed": 46,
        "group_by": "hub",
        "object_name": "by-hub-night.parquet",
        "read_columns": ["hub", "stops", "km", "night"],
        "columns": [
            ("hub", "string"),
            ("n_shifts", "число ночных смен"),
            ("sum_km", "сумма километров, целое"),
            ("mean_stops", "среднее число остановок"),
        ],
        "filter": "до группировки оставить строки с night == True",
        "rows_hint": "не больше 6 хабов",
        "question": "features_from_staging",
    },
    {
        "id": 5,
        "title": "Хабы, максимум и минимум",
        "day2_seed": 47,
        "group_by": "hub",
        "object_name": "by-hub.parquet",
        "read_columns": ["hub", "stops", "km", "night"],
        "columns": [
            ("hub", "string"),
            ("n_shifts", "число смен"),
            ("max_stops", "максимум остановок, целое"),
            ("min_km", "минимум километров, целое"),
            ("night_share", "доля ночных смен, 0..1"),
        ],
        "filter": "без фильтра",
        "rows_hint": "6 хабов",
        "question": "warmup",
    },
    {
        "id": 6,
        "title": "Зоны, где смен достаточно",
        "day2_seed": 48,
        "group_by": "zone",
        "object_name": "by-zone.parquet",
        "read_columns": ["zone", "stops", "km"],
        "columns": [
            ("zone", "string"),
            ("n_shifts", "число смен"),
            ("mean_stops", "среднее число остановок"),
            ("sum_km", "сумма километров, целое"),
        ],
        "filter": "после группировки оставить зоны с n_shifts >= 30",
        "rows_hint": "меньше, чем всех зон",
        "question": "idempotent_day",
    },
    {
        "id": 7,
        "title": "Даты по порядку",
        "day2_seed": 49,
        "group_by": "shift_date",
        "object_name": "by-shift-date.parquet",
        "read_columns": ["shift_date", "stops", "night"],
        "columns": [
            ("shift_date", "string"),
            ("n_shifts", "число смен"),
            ("sum_stops", "сумма остановок, целое"),
            ("night_share", "доля ночных смен, 0..1"),
        ],
        "filter": "без фильтра, строки отсортировать по shift_date по возрастанию",
        "rows_hint": "не больше 14 дат",
        "question": "same_columns",
    },
    {
        "id": 8,
        "title": "Хабы, доля дневных",
        "day2_seed": 50,
        "group_by": "hub",
        "object_name": "by-hub.parquet",
        "read_columns": ["hub", "stops", "km", "night"],
        "columns": [
            ("hub", "string"),
            ("n_shifts", "число смен"),
            ("mean_km", "средние километры"),
            ("sum_stops", "сумма остановок, целое"),
            ("day_share", "доля смен, где night ложь, 0..1"),
        ],
        "filter": "без фильтра",
        "rows_hint": "6 хабов",
        "question": "endpoint_first",
    },
    {
        "id": 9,
        "title": "Ночь и день как две строки",
        "day2_seed": 51,
        "group_by": "night",
        "object_name": "by-night.parquet",
        "read_columns": ["night", "stops", "km"],
        "columns": [
            ("night", "boolean"),
            ("n_shifts", "число смен"),
            ("mean_stops", "среднее число остановок"),
            ("mean_km", "средние километры"),
            ("sum_km", "сумма километров, целое"),
        ],
        "filter": "без фильтра",
        "rows_hint": "2 строки",
        "question": "unit_vs_minio",
    },
    {
        "id": 10,
        "title": "Занятые смены по хабам",
        "day2_seed": 52,
        "group_by": "hub",
        "object_name": "by-hub-busy.parquet",
        "read_columns": ["hub", "stops", "km"],
        "columns": [
            ("hub", "string"),
            ("n_shifts", "число смен после фильтра"),
            ("mean_stops", "среднее число остановок"),
            ("sum_km", "сумма километров, целое"),
        ],
        "filter": "до группировки оставить строки с stops >= 20",
        "rows_hint": "не больше 6 хабов",
        "question": "row_groups",
    },
    {
        "id": 11,
        "title": "Длинные рейсы по зонам",
        "day2_seed": 53,
        "group_by": "zone",
        "object_name": "by-zone-long.parquet",
        "read_columns": ["zone", "stops", "km"],
        "columns": [
            ("zone", "string, нули на месте"),
            ("n_shifts", "число смен после фильтра"),
            ("mean_km", "средние километры"),
            ("sum_stops", "сумма остановок, целое"),
        ],
        "filter": "до группировки оставить строки с km >= 40",
        "rows_hint": "десятки зон или меньше",
        "question": "host_vs_container",
    },
    {
        "id": 12,
        "title": "Километры на остановку",
        "day2_seed": 55,
        "group_by": "hub",
        "object_name": "by-hub.parquet",
        "read_columns": ["hub", "stops", "km"],
        "columns": [
            ("hub", "string"),
            ("n_shifts", "число смен"),
            ("sum_km", "сумма километров, целое"),
            ("mean_stops", "среднее число остановок"),
            ("km_per_stop", "sum_km / sum_stops, дробное"),
        ],
        "filter": "без фильтра",
        "rows_hint": "6 хабов",
        "question": "brand_outside",
    },
    {
        "id": 13,
        "title": "Десять самых загруженных зон",
        "day2_seed": 56,
        "group_by": "zone",
        "object_name": "by-zone.parquet",
        "read_columns": ["zone", "stops", "night"],
        "columns": [
            ("zone", "string"),
            ("n_shifts", "число смен"),
            ("mean_stops", "среднее число остановок"),
            ("night_share", "доля ночных смен, 0..1"),
        ],
        "filter": "после группировки оставить 10 зон с наибольшим n_shifts",
        "rows_hint": "10 строк",
        "question": "note_unread",
    },
    {
        "id": 14,
        "title": "Доля хаба во всём приёме",
        "day2_seed": 57,
        "group_by": "hub",
        "object_name": "by-hub.parquet",
        "read_columns": ["hub", "stops", "km", "night"],
        "columns": [
            ("hub", "string"),
            ("n_shifts", "число смен"),
            ("mean_stops", "среднее число остановок"),
            ("sum_km", "сумма километров, целое"),
            ("night_share", "доля ночных смен, 0..1"),
            ("share", "n_shifts / число смен в прочитанном Parquet, 0..1"),
        ],
        "filter": "без фильтра",
        "rows_hint": "6 хабов, сумма share близка к 1",
        "question": "prefix_boundary",
    },
]


def get_variant(n: int) -> dict:
    if n < 1 or n > len(VARIANTS):
        raise SystemExit(f"номер варианта от 1 до {len(VARIANTS)}")
    return VARIANTS[n - 1]
