from __future__ import annotations

import argparse
import json

from variants import get_variant


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("number", type=int, help="Номер варианта: 1–15")
    variant = get_variant(parser.parse_args().number)
    variant["task"] = [
        "Использовать указанный seed и размер учебной выборки.",
        "Назначить COST_FN и COST_FP из варианта.",
        "Выбрать модель и порог только на Validation.",
        "Открыть Test один раз после фиксации решения.",
        "Оценить float64 и float32 для промышленного rows × columns.",
        "Обосновать вычислительный ресурс и состав внешних артефактов.",
    ]
    print(json.dumps(variant, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
