import pandas as pd
import pytest
from ytaudit.inference import bootstrap_permutation_difference, InsufficientProfilesError


def test_inference_refuses_too_few_independent_profiles():
    frame = pd.DataFrame({
        "profile_condition":["liberal_politics", "conservative_politics", "entertainment", "neutral_control"],
        "delta_entropy":[-0.2, -0.1, 0.0, 0.0]
    })
    with pytest.raises(InsufficientProfilesError):
        bootstrap_permutation_difference(frame, "delta_entropy", iterations=100)


def test_group_mean_ci_requires_five_profiles():
    import pandas as pd
    import pytest
    from ytaudit.inference import bootstrap_group_mean_ci, InsufficientProfilesError
    few = pd.DataFrame({"profile_condition": ["liberal_politics"] * 4, "m": [1.0, 2.0, 3.0, 4.0]})
    with pytest.raises(InsufficientProfilesError):
        bootstrap_group_mean_ci(few, "m")
    ok = pd.DataFrame({"profile_condition": ["liberal_politics"] * 6, "m": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]})
    res = bootstrap_group_mean_ci(ok, "m", iterations=500)
    assert res["bootstrap_95_ci"][0] <= res["mean"] <= res["bootstrap_95_ci"][1]
