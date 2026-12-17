from pathlib import Path
import sqlite3


def connect(db_path: str | Path = "database/audit.sqlite") -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str | Path = "database/audit.sqlite") -> None:
    schema_path = Path(__file__).resolve().parents[2] / "sql" / "schema.sql"
    if not schema_path.exists():
        # Installed package fallback: locate schema at repository root.
        schema_path = Path.cwd() / "sql" / "schema.sql"
    if not schema_path.exists():
        raise FileNotFoundError("Could not locate sql/schema.sql. Run this command from the repository root.")
    with connect(db_path) as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))
