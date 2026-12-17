import sqlite3
from pathlib import Path
import subprocess, sys
from ytaudit.cloud.loader import parse_csv_bytes, load_batch


def test_loader_validates_and_loads_into_sql(tmp_path):
    script = Path(__file__).resolve().parents[1] / "scripts" / "generate_test_data.py"
    subprocess.run([sys.executable, str(script), "--out", str(tmp_path)], check=True, capture_output=True)
    sessions = parse_csv_bytes((tmp_path / "GENERATED_TEST_pilot_sessions.csv").read_bytes())
    recs = parse_csv_bytes((tmp_path / "GENERATED_TEST_pilot_recommendations.csv").read_bytes())
    conn = sqlite3.connect(":memory:")
    conn.executescript((Path(__file__).resolve().parents[1] / "sql" / "schema.sql").read_text())
    out = load_batch(conn, sessions, recs, placeholder="?")
    assert out == {"status": "loaded", "sessions": 40, "recommendations": 480}
    assert conn.execute("select count(*) from recommendations").fetchone()[0] == 480
    # idempotent re-upload
    load_batch(conn, sessions, recs, placeholder="?")
    assert conn.execute("select count(*) from recommendations").fetchone()[0] == 480


def test_loader_rejects_invalid_batch():
    import pandas as pd
    conn = sqlite3.connect(":memory:")
    out = load_batch(conn, pd.DataFrame(), pd.DataFrame(), placeholder="?")
    assert out["status"] == "rejected"
