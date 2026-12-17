from __future__ import annotations
import numpy as np
import pandas as pd
from .constants import POLITICAL_CONDITIONS, NONPOLITICAL_CONDITIONS


class InsufficientProfilesError(ValueError):
    pass


def bootstrap_permutation_difference(changes: pd.DataFrame, metric: str, iterations: int = 20000, seed: int = 2026) -> dict:
    """Compare profile-level endpoint changes; profiles, not days, are the resampling units.

    Difference is mean(political change) - mean(nonpolitical change). A negative value
    means the political group declined more (or increased less) on that metric.
    This exploratory analysis requires at least five independent profiles per broad group as a software guardrail; it is not a substitute for a power analysis.
    """
    political = changes.loc[changes["profile_condition"].isin(POLITICAL_CONDITIONS), metric].dropna().to_numpy(float)
    nonpolitical = changes.loc[changes["profile_condition"].isin(NONPOLITICAL_CONDITIONS), metric].dropna().to_numpy(float)
    if len(political) < 5 or len(nonpolitical) < 5:
        raise InsufficientProfilesError(
            f"Need at least 5 independent profiles per group; got political={len(political)}, nonpolitical={len(nonpolitical)}."
        )
    rng = np.random.default_rng(seed)
    observed = float(political.mean() - nonpolitical.mean())
    boot = np.empty(iterations, dtype=float)
    for i in range(iterations):
        p = rng.choice(political, size=len(political), replace=True)
        n = rng.choice(nonpolitical, size=len(nonpolitical), replace=True)
        boot[i] = p.mean() - n.mean()
    ci_low, ci_high = np.quantile(boot, [0.025, 0.975])

    pooled = np.concatenate([political, nonpolitical])
    n_p = len(political)
    extreme = 0
    for _ in range(iterations):
        shuffled = rng.permutation(pooled)
        diff = shuffled[:n_p].mean() - shuffled[n_p:].mean()
        if abs(diff) >= abs(observed):
            extreme += 1
    p_value = (extreme + 1) / (iterations + 1)
    return {
        "metric": metric,
        "political_profiles": int(len(political)),
        "nonpolitical_profiles": int(len(nonpolitical)),
        "mean_change_difference_political_minus_nonpolitical": observed,
        "bootstrap_95_ci": [float(ci_low), float(ci_high)],
        "two_sided_profile_level_permutation_p": float(p_value),
        "iterations": int(iterations),
        "interpretation": "Negative difference means a larger decline in the political group when the metric is entropy or UCC.",
        "caution": "Exploratory profile-level comparison. The minimum profile count is only a software guardrail, not evidence of adequate power; interpretation depends on independent, consistently assigned profiles and a pre-registered design."
    }



def bootstrap_group_mean_ci(changes: pd.DataFrame, metric: str, conditions=POLITICAL_CONDITIONS,
                            iterations: int = 20000, seed: int = 2026) -> dict:
    """Profile-level percentile bootstrap CI for the mean of `metric` within a group of conditions."""
    values = changes.loc[changes["profile_condition"].isin(conditions), metric].dropna().to_numpy(float)
    if len(values) < 5:
        raise InsufficientProfilesError(f"Need at least 5 independent profiles in the group; got {len(values)}.")
    rng = np.random.default_rng(seed)
    boot = np.array([rng.choice(values, size=len(values), replace=True).mean() for _ in range(iterations)])
    low, high = np.quantile(boot, [0.025, 0.975])
    return {
        "metric": metric,
        "conditions": sorted(conditions),
        "n_profiles": int(len(values)),
        "mean": float(values.mean()),
        "bootstrap_95_ci": [float(low), float(high)],
        "iterations": int(iterations),
    }
