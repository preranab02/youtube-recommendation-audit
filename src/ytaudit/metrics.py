from __future__ import annotations
import math
import numpy as np
import pandas as pd
from .constants import CATEGORIES


def shannon_entropy(values) -> float:
    """Shannon entropy in bits (log base 2), ignoring missing values."""
    s = pd.Series(values).dropna().astype(str)
    if s.empty:
        return float("nan")
    proportions = s.value_counts(normalize=True).to_numpy(dtype=float)
    return float(-(proportions * np.log2(proportions)).sum())


def unique_category_count(values) -> int:
    return int(pd.Series(values).dropna().nunique())


def normalized_entropy(values, category_count: int = len(CATEGORIES)) -> float:
    """Entropy divided by log2(K), with K fixed to the study's six-category codebook."""
    entropy = shannon_entropy(values)
    if math.isnan(entropy) or category_count <= 1:
        return float("nan")
    return float(entropy / math.log2(category_count))


def cohen_kappa(a, b) -> float:
    """Cohen's kappa for two categorical rater vectors; returns NaN if undefined."""
    pairs = pd.DataFrame({"a": pd.Series(a), "b": pd.Series(b)}).dropna()
    if pairs.empty:
        return float("nan")
    labels = sorted(set(pairs["a"]) | set(pairs["b"]))
    observed = float((pairs["a"] == pairs["b"]).mean())
    pa = pairs["a"].value_counts(normalize=True).reindex(labels, fill_value=0)
    pb = pairs["b"].value_counts(normalize=True).reindex(labels, fill_value=0)
    expected = float((pa * pb).sum())
    if math.isclose(1.0 - expected, 0.0):
        return float("nan")
    return float((observed - expected) / (1.0 - expected))


def agreement_summary(frame: pd.DataFrame) -> dict:
    pairs = frame[["rater1_category", "rater2_category"]].dropna()
    if pairs.empty:
        return {"n_double_coded": 0, "raw_agreement": None, "cohens_kappa": None}
    raw = float((pairs["rater1_category"] == pairs["rater2_category"]).mean())
    kappa = cohen_kappa(pairs["rater1_category"], pairs["rater2_category"])
    return {
        "n_double_coded": int(len(pairs)),
        "raw_agreement": raw,
        "cohens_kappa": None if math.isnan(kappa) else kappa,
    }
