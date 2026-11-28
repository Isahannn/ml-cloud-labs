"""Номер варианта: LAB_VARIANT, иначе файл VARIANT, иначе 1."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from variants import get_variant


def variant_id() -> int:
    env = os.environ.get("LAB_VARIANT", "").strip()
    if env:
        return int(env)
    path = ROOT / "VARIANT"
    if path.exists():
        return int(path.read_text(encoding="utf-8").strip())
    return 1


def current() -> dict:
    return get_variant(variant_id())
