from __future__ import annotations
import json
from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .metrics import shannon_entropy, unique_category_count, normalized_entropy, agreement_summary
from .inference import bootstrap_permutation_difference, bootstrap_group_mean_ci, InsufficientProfilesError


def load_records(conn: sqlite3.Connection) -> pd.DataFrame:
    query = """
    SELECT s.session_id, s.profile_id, s.profile_condition, s.study_day, s.observed_at,
           r.recommendation_id, r.source, r.position, r.recommended_video_id,
           r.rater1_category, r.rater2_category, r.final_category
    FROM audit_sessions s
    JOIN recommendations r ON r.session_id = s.session_id
    ORDER BY s.profile_id, s.study_day, r.source, r.position
    """
    frame = pd.read_sql_query(query, conn)
    if frame.empty:
        raise ValueError("Database contains no recommendation observations. Import completed, real sessions first.")
    return frame


def calculate_session_metrics(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (session_id, profile_id, condition, day), group in frame.groupby(
        ["session_id", "profile_id", "profile_condition", "study_day"], sort=True
    ):
        categories = group["final_category"].dropna()
        rows.append({
            "session_id": session_id,
            "profile_id": profile_id,
            "profile_condition": condition,
            "study_day": int(day),
            "n_recommendations": int(len(categories)),
            "ucc": unique_category_count(categories),
            "entropy_bits": shannon_entropy(categories),
            "normalized_entropy": normalized_entropy(categories),
            "homepage_n": int((group["source"] == "homepage").sum()),
            "up_next_n": int((group["source"] == "up_next").sum()),
        })
    return pd.DataFrame(rows)


def calculate_profile_changes(metrics: pd.DataFrame, planned_days: int) -> pd.DataFrame:
    rows = []
    for profile_id, group in metrics.sort_values("study_day").groupby("profile_id"):
        observed_days = set(int(x) for x in group["study_day"])
        expected_days = set(range(1, planned_days + 1))
        missing_days = sorted(expected_days - observed_days)
        if missing_days:
            raise ValueError(
                f"Profile {profile_id} is missing planned study days {missing_days[:10]}; "
                "no endpoint substitution or imputation is performed."
            )
        first = group.loc[group["study_day"] == 1].iloc[0]
        last = group.loc[group["study_day"] == planned_days].iloc[0]
        rows.append({
            "profile_id": profile_id,
            "profile_condition": first["profile_condition"],
            "first_day": int(first["study_day"]),
            "last_day": int(last["study_day"]),
            "entropy_start": float(first["entropy_bits"]),
            "entropy_end": float(last["entropy_bits"]),
            "delta_entropy": float(last["entropy_bits"] - first["entropy_bits"]),
            "entropy_percent_change": (float((last["entropy_bits"] - first["entropy_bits"]) / first["entropy_bits"] * 100)
                                       if first["entropy_bits"] != 0 else np.nan),
            "ucc_start": int(first["ucc"]),
            "ucc_end": int(last["ucc"]),
            "delta_ucc": float(last["ucc"] - first["ucc"]),
        })
    return pd.DataFrame(rows)


def _save_plots(metrics: pd.DataFrame, out: Path, data_label: str | None = None) -> None:
    grouped = metrics.groupby(["profile_condition", "study_day"], as_index=False).agg(
        entropy_bits=("entropy_bits", "mean"), ucc=("ucc", "mean")
    )
    for value, ylabel, filename, title in [
        ("entropy_bits", "Shannon entropy (bits)", "entropy_by_day.png", "Descriptive recommendation entropy by day"),
        ("ucc", "Unique Category Count", "ucc_by_day.png", "Descriptive UCC by day"),
    ]:
        fig, ax = plt.subplots(figsize=(9, 5.5))
        for condition, group in grouped.groupby("profile_condition"):
            group = group.sort_values("study_day")
            ax.plot(group["study_day"], group[value], marker="o", label=condition.replace("_", " "))
        ax.set_xlabel("Study day")
        ax.set_ylabel(ylabel)
        ax.set_title(f"[{data_label}] {title}" if data_label else title)
        ax.legend(title="Profile condition")
        ax.grid(True, alpha=0.25)
        fig.tight_layout()
        fig.savefig(out / filename, dpi=180)
        plt.close(fig)
    grouped.to_csv(out / "condition_daily_summary.csv", index=False)


def run_analysis(conn: sqlite3.Connection, out_dir: str | Path, planned_days: int = 10, data_label: str | None = None) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    frame = load_records(conn)
    metrics = calculate_session_metrics(frame)
    if (metrics["n_recommendations"] != 12).any():
        raise ValueError("At least one session does not contain exactly 12 analyzed recommendations.")
    changes = calculate_profile_changes(metrics, planned_days=planned_days)
    agreement = agreement_summary(frame)

    metrics.to_csv(out / "session_metrics.csv", index=False)
    changes.to_csv(out / "profile_changes.csv", index=False)
    (out / "interrater_agreement.json").write_text(json.dumps(agreement, indent=2), encoding="utf-8")
    _save_plots(metrics, out, data_label)

    inference = {}
    for metric in ["delta_entropy", "delta_ucc", "entropy_percent_change"]:
        try:
            inference[metric] = bootstrap_permutation_difference(changes, metric)
        except InsufficientProfilesError as exc:
            inference[metric] = {"not_run": str(exc)}
    try:
        inference["political_mean_entropy_percent_change"] = bootstrap_group_mean_ci(changes, "entropy_percent_change")
    except InsufficientProfilesError as exc:
        inference["political_mean_entropy_percent_change"] = {"not_run": str(exc)}
    if data_label:
        inference["_data_label"] = data_label
        (out / "DATA_LABEL.txt").write_text(data_label + "\n", encoding="utf-8")
    (out / "inference.json").write_text(json.dumps(inference, indent=2), encoding="utf-8")
    return {"sessions": int(len(metrics)), "recommendations": int(len(frame)), "profiles": int(changes["profile_id"].nunique()), "out_dir": str(out)}
