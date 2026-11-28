#!/usr/bin/env python3
"""Карточка своего варианта: python show_variant.py 7

Пишет variant.txt и обновляет seed и max_depth в params.yaml.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from variants import VARIANTS, get_variant


def render(v):
    fx = v["fixture"]
    lines = [
        "Вариант {0}".format(v["id"]),
        "Эксперимент: {0}".format(v["experiment"]),
        "Модель: {0}".format(v["model_name"]),
        "Seed: {0}".format(v["seed"]),
        "Строк в месяце: {0}".format(v["n_each"]),
        "Серия: {0} const, {1} logreg, {2} tree depth {3}".format(
            v["run_const"], v["run_logreg"], v["run_tree"], v["tree_depth"]
        ),
        "Фикстура {0}: distance_km={1}, hour={2}, items={3}, rain={4}, courier_load={5}".format(
            v["fixture_id"],
            fx["distance_km"],
            fx["hour"],
            fx["items"],
            fx["rain"],
            fx["courier_load"],
        ),
        "Хозяин: valid_cost, порог {0}, deny {1}, FN={2}, FP={3}".format(
            v["threshold"], v["deny"], v["fn_cost"], v["fp_cost"]
        ),
        "Fallback без модели: distance_km > {0} -> step-up, иначе allow".format(v["fallback_km"]),
    ]
    return "\n".join(lines)


def write_params(v):
    text = "prepare:\n  seed: {0}\ntrain:\n  max_depth: {1}\n".format(v["seed"], v["tree_depth"])
    (ROOT / "params.yaml").write_text(text)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("n", nargs="?", type=int, help="номер 1–15")
    parser.add_argument("--list", action="store_true", help="таблица всех вариантов")
    args = parser.parse_args()
    if args.list or args.n is None:
        print(" n  fixture   seed  fb_km  depth  fn  fp  threshold")
        for n in range(1, 16):
            v = VARIANTS[n]
            print(
                "{0:2d}  {1}  {2}  {3:5.0f}  {4:5d}  {5:3d}  {6:2d}  {7}".format(
                    n,
                    v["fixture_id"],
                    v["seed"],
                    v["fallback_km"],
                    v["tree_depth"],
                    v["fn_cost"],
                    v["fp_cost"],
                    v["threshold"],
                )
            )
        if args.n is None:
            return
    v = get_variant(args.n)
    (ROOT / "variant.txt").write_text("{0}\n".format(v["id"]))
    write_params(v)
    print(render(v))
    print("")
    print("Записано variant.txt и params.yaml. Дальше: pytest -q")


if __name__ == "__main__":
    main()
