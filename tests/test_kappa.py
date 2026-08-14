from basin_ledger.core.kappa import cohen_kappa


def test_perfect_agreement():
    assert cohen_kappa(["a", "b", "a"], ["a", "b", "a"]) == 1.0


def test_chance_level_is_near_zero():
    left = ["a", "a", "b", "b"]
    right = ["a", "b", "a", "b"]
    assert abs(cohen_kappa(left, right)) < 1e-9
