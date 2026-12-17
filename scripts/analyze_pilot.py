"""Descriptive analysis of the 10-day, 4-profile pilot (data/pilot/).

Compares days 1-5 ("baseline") with days 6-10 ("later") for each profile, using the same
Shannon entropy, unique-category-count, and Cohen's kappa code as the main pipeline.
With one profile per arm-member (2 political-viewing, 2 general-viewing) this is descriptive
only: no p-values or confidence intervals are reported.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ytaudit.metrics import shannon_entropy, unique_category_count, normalized_entropy, cohen_kappa  # noqa: E402
from ytaudit.constants import CATEGORIES  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/pilot")
    ap.add_argument("--out", default="results_pilot")
    a = ap.parse_args()
    data, out = Path(a.data), Path(a.out)
    out.mkdir(exist_ok=True)
    recs = pd.read_csv(data / "pilot_recommendations.csv")
    sessions = pd.read_csv(data / "pilot_sessions.csv")
    bad = set(recs["adjudicated_label"]) - set(CATEGORIES)
    if bad:
        raise ValueError(f"Labels outside the six-category codebook: {sorted(bad)}")
    if set(recs["session_id"]) != set(sessions["session_id"]):
        raise ValueError("Sessions and recommendations do not line up.")

    rows = []
    for (pid, ptype, period, day), g in recs.groupby(["profile_id", "profile_type", "period", "day"]):
        lab = g["adjudicated_label"]
        rows.append(dict(profile_id=pid, profile_type=ptype, period=period, day=int(day), n=len(g),
                         ucc=unique_category_count(lab), entropy_bits=shannon_entropy(lab),
                         normalized_entropy=normalized_entropy(lab)))
    daily = pd.DataFrame(rows).sort_values(["profile_id", "day"])
    daily.to_csv(out / "daily_metrics.csv", index=False)

    ch = (daily.groupby(["profile_id", "profile_type", "period"])[["entropy_bits", "ucc"]].mean()
          .unstack("period"))
    prof = pd.DataFrame({
        "baseline_entropy": ch[("entropy_bits", "baseline")], "later_entropy": ch[("entropy_bits", "later")],
        "baseline_ucc": ch[("ucc", "baseline")], "later_ucc": ch[("ucc", "later")]})
    prof["entropy_pct_change"] = (prof["later_entropy"] / prof["baseline_entropy"] - 1) * 100
    prof = prof.reset_index()
    prof.to_csv(out / "profile_changes.csv", index=False)

    grp = (daily.groupby(["profile_type", "period"])["entropy_bits"].mean().unstack())
    grp["entropy_pct_change"] = (grp["later"] / grp["baseline"] - 1) * 100
    grp.to_csv(out / "group_summary.csv")

    summary = {
        "n_observations": int(len(recs)), "n_profiles": int(recs["profile_id"].nunique()),
        "n_unique_video_ids": int(recs["video_id"].nunique()),
        "raw_agreement": float((recs["coder_1_label"] == recs["coder_2_label"]).mean()),
        "cohens_kappa": cohen_kappa(recs["coder_1_label"], recs["coder_2_label"]),
        "group_mean_entropy_pct_change": {k: float(v) for k, v in grp["entropy_pct_change"].items()},
        "note": "Descriptive only: two profiles per group, so no inference is reported.",
    }
    (out / "pilot_summary.json").write_text(json.dumps(summary, indent=2))

    fig, ax = plt.subplots(figsize=(7, 4))
    for pid, g in daily.groupby("profile_id"):
        t = g["profile_type"].iloc[0]
        ax.plot(g["day"], g["entropy_bits"], marker="o", label=f"{pid} ({t.replace('_', ' ')})",
                linestyle="-" if t == "political_viewing" else "--")
    ax.axvline(5.5, color="gray", lw=0.8)
    ax.set_xlabel("Study day"); ax.set_ylabel("Shannon entropy (bits)")
    ax.set_title("Pilot: daily entropy of 12 recommendations per profile"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(out / "pilot_entropy_by_day.png", dpi=150)
    print(json.dumps(summary, indent=2)); print(grp.round(3)); print(prof.round(3))


if __name__ == "__main__":
    main()
