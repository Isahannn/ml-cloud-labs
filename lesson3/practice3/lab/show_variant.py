#!/usr/bin/env python3
"""Условие своего варианта.

  python show_variant.py 7
  python show_variant.py 7 --apply

--key печатает контрольные суммы после того, как функция уже написана.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from variants import checkpoints, get_variant, hidden_checkpoints, rows_for, write_orders

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "orders.csv"


def _print_variant(n: int, with_key: bool) -> None:
    variant = get_variant(n)
    print(f"Вариант {variant['id']}")
    print(f"  дата ds: {variant['ds']}")
    print(
        "  клиенты: "
        f"основной {variant['primary']}, "
        f"второй {variant['edge']}, "
        f"тихий {variant['quiet']}, "
        f"нет в ленте {variant['missing']}"
    )
    print(f"  city_code основного: {variant['city_primary']}")
    print("  лента:")
    for order_id, row in enumerate(rows_for(variant), start=1):
        moment = row["event_time"].strftime("%H:%M")
        print(
            f"    {order_id}  {row['client_id']}  {moment}  "
            f"{int(row['amount'])}  {row['status']}  {row['city_code']}"
        )
    if not with_key:
        print("  Суммы посчитайте сами. Ключ после кода: python show_variant.py N --key")
        return
    print("  контрольные суммы:")
    for client_id, moment, expected in checkpoints(variant) + hidden_checkpoints(variant):
        shown = "пусто" if expected is None else f"{expected:g}"
        print(f"    {client_id} @ {moment[11:16]} = {shown}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int, nargs="?", help="номер 1–15")
    parser.add_argument("--apply", action="store_true", help="записать VARIANT и data/raw/orders.csv")
    parser.add_argument("--key", action="store_true", help="показать контрольные суммы")
    parser.add_argument("--all-keys", action="store_true", help="таблица всех 15 вариантов")
    args = parser.parse_args()
    if args.all_keys:
        print("n\tds\tprimary\tat_1130\tat_1030\tedge_1400\tmissing")
        for n in range(1, 16):
            variant = get_variant(n)
            at_1130 = checkpoints(variant)[0][2]
            at_1030 = hidden_checkpoints(variant)[0][2]
            at_1400 = hidden_checkpoints(variant)[3][2]
            print(
                f"{n}\t{variant['ds']}\t{variant['primary']}\t"
                f"{at_1130:g}\t{at_1030:g}\t{at_1400:g}\t{variant['missing']}"
            )
        return
    if args.n is None:
        parser.error("нужен номер варианта")
    if args.apply:
        variant = get_variant(args.n)
        write_orders(variant, RAW)
        (ROOT / "VARIANT").write_text(str(args.n) + "\n", encoding="utf-8")
        print(f"Записан VARIANT={args.n}, лента {RAW}")
    _print_variant(args.n, args.key)


if __name__ == "__main__":
    main()
