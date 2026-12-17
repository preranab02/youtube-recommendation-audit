import math
from ytaudit.metrics import shannon_entropy, unique_category_count, normalized_entropy, cohen_kappa


def test_entropy_uniform_two_categories_is_one_bit():
    assert math.isclose(shannon_entropy(["A", "B"]), 1.0)


def test_entropy_single_category_is_zero():
    assert math.isclose(shannon_entropy(["A", "A", "A"]), 0.0)


def test_ucc_counts_unique_categories():
    assert unique_category_count(["A", "A", "B"]) == 2


def test_normalized_entropy_uses_six_category_codebook():
    assert math.isclose(normalized_entropy(["A"] * 6 + ["B"] * 6), 1 / math.log2(6))


def test_cohen_kappa_perfect_agreement():
    assert math.isclose(cohen_kappa(["A", "B", "A"], ["A", "B", "A"]), 1.0)
