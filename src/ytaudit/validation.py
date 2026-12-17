from __future__ import annotations
from datetime import datetime
import pandas as pd
from .constants import CATEGORIES, CONDITIONS, HOME_COUNT, UP_NEXT_COUNT

SESSION_COLUMNS = [
    "session_id", "profile_id", "profile_condition", "study_day", "observed_at",
    "seed_video_1_id", "seed_video_2_id", "up_next_seed_id"
]
REC_COLUMNS = [
    "recommendation_id", "session_id", "source", "position", "recommended_video_id",
    "up_next_seed_id", "rater1_category", "rater2_category", "final_category", "notes"
]


def _nonempty(value) -> bool:
    if value is None or pd.isna(value):
        return False
    return str(value).strip() != "" and str(value).lower() not in {"nan", "none"}


def validate_frames(sessions: pd.DataFrame, recommendations: pd.DataFrame) -> list[str]:
    errors: list[str] = []
    for name, frame, required in [
        ("sessions", sessions, SESSION_COLUMNS),
        ("recommendations", recommendations, REC_COLUMNS),
    ]:
        missing = [c for c in required if c not in frame.columns]
        if missing:
            errors.append(f"{name}: missing columns: {', '.join(missing)}")
    if errors:
        return errors
    if sessions.empty:
        errors.append("sessions: no rows; fill the session template with real observations")
        return errors
    if recommendations.empty:
        errors.append("recommendations: no rows; fill the recommendation template with real observations")
        return errors

    for col in ["session_id", "profile_id", "profile_condition", "observed_at", "seed_video_1_id", "seed_video_2_id", "up_next_seed_id"]:
        if not sessions[col].map(_nonempty).all():
            errors.append(f"sessions: blank values in required field '{col}'")
    for col in ["recommendation_id", "session_id", "source", "position", "recommended_video_id", "rater1_category", "rater2_category", "final_category"]:
        if not recommendations[col].map(_nonempty).all():
            errors.append(f"recommendations: blank values in required field '{col}'")

    if sessions["session_id"].duplicated().any():
        errors.append("sessions: session_id values must be unique")
    if sessions.duplicated(["profile_id", "study_day"]).any():
        errors.append("sessions: duplicate profile_id + study_day pair")
    if recommendations["recommendation_id"].duplicated().any():
        errors.append("recommendations: recommendation_id values must be unique")
    if not set(sessions["profile_condition"]).issubset(CONDITIONS):
        errors.append(f"sessions: profile_condition must be one of {sorted(CONDITIONS)}")
    if not set(recommendations["source"]).issubset({"homepage", "up_next"}):
        errors.append("recommendations: source must be 'homepage' or 'up_next'")
    for col in ["rater1_category", "rater2_category", "final_category"]:
        bad = sorted(set(recommendations[col]) - set(CATEGORIES))
        if bad:
            errors.append(f"recommendations: invalid {col} values: {bad}")

    for idx, row in sessions.iterrows():
        try:
            datetime.fromisoformat(str(row["observed_at"]))
        except ValueError:
            errors.append(f"sessions row {idx + 2}: observed_at must be ISO-8601, preferably with a timezone offset")
        try:
            day = int(row["study_day"])
            if day < 1:
                raise ValueError
        except (TypeError, ValueError):
            errors.append(f"sessions row {idx + 2}: study_day must be a positive integer")
        if str(row["up_next_seed_id"]) not in {str(row["seed_video_1_id"]), str(row["seed_video_2_id"])}:
            errors.append(f"sessions row {idx + 2}: up_next_seed_id must match one of the two seed video IDs")

    known_sessions = set(sessions["session_id"].astype(str))
    unknown = sorted(set(recommendations["session_id"].astype(str)) - known_sessions)
    if unknown:
        errors.append(f"recommendations: rows refer to unknown session_id values: {unknown[:5]}")

    profile_condition_counts = sessions.groupby("profile_id")["profile_condition"].nunique()
    if (profile_condition_counts > 1).any():
        errors.append("sessions: each profile_id must retain the same profile_condition throughout the study")

    session_lookup = sessions.set_index("session_id").to_dict("index")
    for session_id, group in recommendations.groupby("session_id"):
        if len(group) != HOME_COUNT + UP_NEXT_COUNT:
            errors.append(f"session {session_id}: expected 12 recommendation rows (8 homepage + 4 up_next), found {len(group)}")
            continue
        source_counts = group["source"].value_counts().to_dict()
        if source_counts.get("homepage", 0) != HOME_COUNT or source_counts.get("up_next", 0) != UP_NEXT_COUNT:
            errors.append(f"session {session_id}: expected 8 homepage and 4 up_next rows; found {source_counts}")
        for source, expected in [("homepage", HOME_COUNT), ("up_next", UP_NEXT_COUNT)]:
            rows = group[group["source"] == source]
            try:
                positions = sorted(int(x) for x in rows["position"])
                if positions != list(range(1, expected + 1)):
                    errors.append(f"session {session_id}: {source} positions must be 1 through {expected}")
            except (TypeError, ValueError):
                errors.append(f"session {session_id}: {source} positions must be integers")
        if session_id in session_lookup:
            expected_seed = str(session_lookup[session_id]["up_next_seed_id"])
            up_rows = group[group["source"] == "up_next"]
            if not (up_rows["up_next_seed_id"].astype(str) == expected_seed).all():
                errors.append(f"session {session_id}: all Up Next rows must name the session's nominated up_next_seed_id")
            home_rows = group[group["source"] == "homepage"]
            if home_rows["up_next_seed_id"].map(_nonempty).any():
                errors.append(f"session {session_id}: homepage rows must leave up_next_seed_id blank")
    return errors
