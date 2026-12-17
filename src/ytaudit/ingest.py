from __future__ import annotations
import sqlite3
from pathlib import Path
import pandas as pd
from .validation import validate_frames, SESSION_COLUMNS, REC_COLUMNS


def _leading_comment_lines(path: str | Path) -> int:
    """Count leading '#' banner lines (used to label generated test files)."""
    n = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#"):
                n += 1
            else:
                break
    return n


def read_csvs(sessions_path: str | Path, recommendations_path: str | Path):
    sessions = pd.read_csv(sessions_path, dtype=str, keep_default_na=False, skiprows=_leading_comment_lines(sessions_path))
    recs = pd.read_csv(recommendations_path, dtype=str, keep_default_na=False, skiprows=_leading_comment_lines(recommendations_path))
    return sessions, recs


def import_csvs(conn: sqlite3.Connection, sessions_path: str | Path, recommendations_path: str | Path) -> int:
    sessions, recs = read_csvs(sessions_path, recommendations_path)
    errors = validate_frames(sessions, recs)
    if errors:
        raise ValueError("Data validation failed:\n- " + "\n- ".join(errors))
    with conn:
        conn.executemany(
            """INSERT INTO audit_sessions
            (session_id, profile_id, profile_condition, study_day, observed_at,
             seed_video_1_id, seed_video_2_id, up_next_seed_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            [tuple(str(row[c]) for c in SESSION_COLUMNS) for _, row in sessions.iterrows()]
        )
        conn.executemany(
            """INSERT INTO recommendations
            (recommendation_id, session_id, source, position, recommended_video_id,
             up_next_seed_id, rater1_category, rater2_category, final_category, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [tuple((None if c in {"up_next_seed_id", "notes"} and str(row[c]).strip() == "" else str(row[c])) for c in REC_COLUMNS) for _, row in recs.iterrows()]
        )
    return len(recs)
