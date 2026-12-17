"""Validate a batch of session/recommendation CSVs and load it into a SQL database.

Used by the AWS Lambda handler (Postgres, paramstyle '%s') and unit-tested against
SQLite (paramstyle '?'). Reuses the same validator as the local CLI.
"""
from __future__ import annotations
import io
import pandas as pd
from ..validation import validate_frames, SESSION_COLUMNS, REC_COLUMNS


def parse_csv_bytes(data: bytes) -> pd.DataFrame:
    text = data.decode("utf-8")
    lines = text.splitlines(keepends=True)
    skip = 0
    for line in lines:
        if line.startswith("#"):
            skip += 1
        else:
            break
    return pd.read_csv(io.StringIO("".join(lines[skip:])), dtype=str, keep_default_na=False)


def load_batch(conn, sessions: pd.DataFrame, recs: pd.DataFrame, placeholder: str = "%s") -> dict:
    errors = validate_frames(sessions, recs)
    if errors:
        return {"status": "rejected", "errors": errors}
    ph = ", ".join([placeholder] * len(SESSION_COLUMNS))
    rph = ", ".join([placeholder] * len(REC_COLUMNS))
    s_rows = [tuple(str(r[c]) for c in SESSION_COLUMNS) for _, r in sessions.iterrows()]
    r_rows = [tuple(None if c in {"up_next_seed_id", "notes"} and str(r[c]).strip() == "" else str(r[c])
                    for c in REC_COLUMNS) for _, r in recs.iterrows()]
    cur = conn.cursor()
    cur.executemany(f"INSERT INTO audit_sessions ({', '.join(SESSION_COLUMNS)}) VALUES ({ph}) ON CONFLICT DO NOTHING", s_rows)
    cur.executemany(f"INSERT INTO recommendations ({', '.join(REC_COLUMNS)}) VALUES ({rph}) ON CONFLICT DO NOTHING", r_rows)
    conn.commit()
    return {"status": "loaded", "sessions": len(s_rows), "recommendations": len(r_rows)}
