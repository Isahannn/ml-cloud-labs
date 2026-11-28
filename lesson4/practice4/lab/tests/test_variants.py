import pytest

from variants import VARIANTS, get_variant


def test_fifteen_unique_variants():
    assert len(VARIANTS) == 15
    assert {item["id"] for item in VARIANTS} == set(range(1, 16))
    assert len({item["seed"] for item in VARIANTS}) == 15
    assert len({(item["fn"], item["fp"]) for item in VARIANTS}) == 15


def test_variant_contract_and_range():
    required = {"id", "case", "seed", "fn", "fp", "sample", "rows", "columns"}
    for number in range(1, 16):
        variant = get_variant(number)
        assert required == set(variant)
        assert variant["id"] == number
        assert variant["fn"] > variant["fp"] > 0
        assert variant["sample"] >= 1000
        assert variant["rows"] > variant["sample"]
    with pytest.raises(ValueError):
        get_variant(0)
    with pytest.raises(ValueError):
        get_variant(16)
