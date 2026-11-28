from variants import checkpoints, get_variant, grade_key, hidden_checkpoints


def test_fifteen_variants_have_different_morning_sums():
    sums = []
    for n in range(1, 16):
        variant = get_variant(n)
        morning = checkpoints(variant)[0][2]
        sums.append(morning)
        at_1030 = hidden_checkpoints(variant)[0][2]
        at_1500 = hidden_checkpoints(variant)[1][2]
        at_1400 = hidden_checkpoints(variant)[3][2]
        assert morning == float(variant["morning"] + variant["mid"])
        assert morning != morning + variant["hold"]
        assert at_1030 == float(variant["left"] + variant["morning"] + variant["mid"])
        assert at_1500 == float(variant["mid"] + variant["noon"] + variant["late"])
        assert at_1400 == 0
        assert grade_key(variant, variant["missing"], f"{variant['ds']}T12:00:00") is None
        assert grade_key(variant, variant["quiet"], f"{variant['ds']}T16:00:00") == 0
    assert len(set(sums)) == 15
