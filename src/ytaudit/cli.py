from __future__ import annotations
import argparse
from pathlib import Path
import sys
from .db import connect, init_db
from .ingest import import_csvs, read_csvs
from .validation import validate_frames
from .analysis import run_analysis

DEFAULT_DB = "database/audit.sqlite"


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ytaudit", description="Analyze manually recorded YouTube recommendation observations.")
    parser.add_argument("--db", default=DEFAULT_DB, help=f"SQLite database path (default: {DEFAULT_DB})")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init-db", help="Create the local SQLite database")
    imp = sub.add_parser("import-csv", help="Validate and import session/recommendation CSVs")
    imp.add_argument("--sessions", required=True)
    imp.add_argument("--recommendations", required=True)
    val = sub.add_parser("validate", help="Check the database's session and recommendation counts")
    ana = sub.add_parser("analyze", help="Calculate metrics, summaries, and plots")
    ana.add_argument("--out", default="results")
    ana.add_argument("--data-label", default=None, help="Stamp outputs (plot titles, inference.json, DATA_LABEL.txt) with this label, e.g. GENERATED TEST DATA")
    ana.add_argument("--planned-days", type=int, default=10, help="Expected complete study days per profile (10 for pilot; 56 for expanded design)")
    args = parser.parse_args(argv)

    try:
        if args.command == "init-db":
            init_db(args.db)
            print(f"Initialized database: {args.db}")
        elif args.command == "import-csv":
            init_db(args.db)
            with connect(args.db) as conn:
                count = import_csvs(conn, args.sessions, args.recommendations)
            print(f"Imported {count} recommendation observations.")
        elif args.command == "validate":
            with connect(args.db) as conn:
                sessions = __import__("pandas").read_sql_query("SELECT * FROM audit_sessions", conn, dtype={"study_day": str})
                recs = __import__("pandas").read_sql_query("SELECT * FROM recommendations", conn, dtype={"position": str})
            errors = validate_frames(sessions, recs)
            if errors:
                print("Validation failed:\n- " + "\n- ".join(errors))
                raise SystemExit(1)
            print(f"Validated {len(sessions)} sessions and {len(recs)} recommendations.")
        elif args.command == "analyze":
            with connect(args.db) as conn:
                result = run_analysis(conn, args.out, planned_days=args.planned_days, data_label=args.data_label)
            print("Analysis complete:")
            for key, value in result.items():
                print(f"  {key}: {value}")
    except (ValueError, FileNotFoundError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
