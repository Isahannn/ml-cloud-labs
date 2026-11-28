from pathlib import Path

from active_variant import current
from feature import order_sum
from staging import read_raw
from variants import checkpoints, hidden_checkpoints

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "orders.csv"


def _frame():
    return read_raw(RAW)


def test_card_examples():
    frame = _frame()
    for client_id, moment, expected in checkpoints(current()):
        assert order_sum(frame, client_id, moment) == expected


def test_other_moments_follow_the_same_card():
    frame = _frame()
    for client_id, moment, expected in hidden_checkpoints(current()):
        assert order_sum(frame, client_id, moment) == expected
