from __future__ import annotations

VARIANTS = (
    {"id": 1, "case": "Онлайн-кинотеатр", "seed": 101, "fn": 80, "fp": 12, "sample": 1200, "rows": 2_000_000, "columns": 80},
    {"id": 2, "case": "Музыкальная подписка", "seed": 117, "fn": 72, "fp": 9, "sample": 1250, "rows": 3_500_000, "columns": 64},
    {"id": 3, "case": "Облачное хранилище", "seed": 133, "fn": 95, "fp": 15, "sample": 1300, "rows": 5_000_000, "columns": 96},
    {"id": 4, "case": "Платформа онлайн-курсов", "seed": 149, "fn": 60, "fp": 8, "sample": 1350, "rows": 1_200_000, "columns": 120},
    {"id": 5, "case": "Сервис доставки", "seed": 165, "fn": 110, "fp": 20, "sample": 1400, "rows": 8_000_000, "columns": 72},
    {"id": 6, "case": "B2B SaaS", "seed": 181, "fn": 140, "fp": 25, "sample": 1450, "rows": 900_000, "columns": 150},
    {"id": 7, "case": "Электронная библиотека", "seed": 197, "fn": 55, "fp": 7, "sample": 1500, "rows": 4_200_000, "columns": 48},
    {"id": 8, "case": "Игровая подписка", "seed": 213, "fn": 88, "fp": 14, "sample": 1550, "rows": 6_500_000, "columns": 110},
    {"id": 9, "case": "Сервис видеоконференций", "seed": 229, "fn": 125, "fp": 18, "sample": 1600, "rows": 10_000_000, "columns": 90},
    {"id": 10, "case": "Платформа вакансий", "seed": 245, "fn": 68, "fp": 11, "sample": 1650, "rows": 2_800_000, "columns": 140},
    {"id": 11, "case": "Подписка на аналитику", "seed": 261, "fn": 150, "fp": 30, "sample": 1700, "rows": 750_000, "columns": 200},
    {"id": 12, "case": "Сервис электронного документооборота", "seed": 277, "fn": 105, "fp": 16, "sample": 1750, "rows": 12_000_000, "columns": 60},
    {"id": 13, "case": "Фитнес-приложение", "seed": 293, "fn": 64, "fp": 10, "sample": 1800, "rows": 7_500_000, "columns": 128},
    {"id": 14, "case": "Сервис бронирования", "seed": 309, "fn": 118, "fp": 22, "sample": 1850, "rows": 15_000_000, "columns": 84},
    {"id": 15, "case": "Корпоративный мессенджер", "seed": 325, "fn": 132, "fp": 24, "sample": 1900, "rows": 20_000_000, "columns": 160},
)


def get_variant(number: int) -> dict:
    if not 1 <= number <= len(VARIANTS):
        raise ValueError(f"Номер варианта должен быть от 1 до {len(VARIANTS)}")
    return dict(VARIANTS[number - 1])
