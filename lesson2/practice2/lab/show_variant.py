#!/usr/bin/env python3
"""Показать свой вариант: python show_variant.py 7"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from variants import QUESTIONS, get_variant


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int, help="номер варианта 1–14")
    args = parser.parse_args()
    variant = get_variant(args.n)
    question = QUESTIONS[variant["question"]]
    print(f"Вариант {variant['id']}: {variant['title']}")
    print(f"  seed дня 2026-10-03: {variant['day2_seed']}")
    print(f"  группировка: {variant['group_by']}")
    print(f"  файл витрины: features/shifts/dt=<день>/{variant['object_name']}")
    print(f"  читать из Parquet: {', '.join(variant['read_columns'])}")
    print(f"  фильтр: {variant['filter']}")
    print(f"  ориентир строк: {variant['rows_hint']}")
    print("  колонки витрины:")
    for name, meaning in variant["columns"]:
        print(f"    - {name}: {meaning}")
    print(f"  вопрос [{variant['question']}] {question['title']}")
    print(f"    {question['prompt']}")
    print("  день 2026-10-02 у всех: seed 42, 40000 строк, замер stops/hub/km.")


if __name__ == "__main__":
    main()
