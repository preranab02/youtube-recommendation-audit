"""Create blank CSV workbooks from a study config. Generates no observations."""
from __future__ import annotations
import argparse
import csv
import json
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

SESSION_FIELDS = [
    "session_id", "profile_id", "profile_condition", "study_day", "observed_at",
    "seed_video_1_id", "seed_video_2_id", "up_next_seed_id"
]
REC_FIELDS = [
    "recommendation_id", "session_id", "source", "position", "recommended_video_id",
    "up_next_seed_id", "rater1_category", "rater2_category", "final_category", "notes"
]


def main():
    parser = argparse.ArgumentParser(description="Generate blank session and recommendation CSV templates.")
    parser.add_argument("--config", required=True, help="Study config JSON")
    parser.add_argument("--start-date", required=True, help="First collection date, YYYY-MM-DD")
    parser.add_argument("--outdir", default="data", help="Output directory (default: data)")
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    start = date.fromisoformat(args.start_date)
    tz = ZoneInfo(config["timezone"])
    hour, minute = map(int, config["local_collection_time"].split(":"))
    days = int(config["days"])
    counts = config["recommendations_per_profile_day"]
    home_n = int(counts["homepage"])
    up_n = int(counts["up_next"])

    sessions = []
    recommendations = []
    for profile in config["profiles"]:
        pid = profile["profile_id"]
        condition = profile["condition"]
        for day_num in range(1, days + 1):
            session_id = f"{pid}-D{day_num:02d}"
            local_dt = datetime.combine(start + timedelta(days=day_num - 1), time(hour, minute), tzinfo=tz)
            sessions.append({
                "session_id": session_id,
                "profile_id": pid,
                "profile_condition": condition,
                "study_day": day_num,
                "observed_at": local_dt.isoformat(),
                "seed_video_1_id": "",
                "seed_video_2_id": "",
                "up_next_seed_id": "",
            })
            for pos in range(1, home_n + 1):
                recommendations.append({
                    "recommendation_id": f"{session_id}-H{pos:02d}",
                    "session_id": session_id,
                    "source": "homepage",
                    "position": pos,
                    "recommended_video_id": "",
                    "up_next_seed_id": "",
                    "rater1_category": "",
                    "rater2_category": "",
                    "final_category": "",
                    "notes": "",
                })
            for pos in range(1, up_n + 1):
                recommendations.append({
                    "recommendation_id": f"{session_id}-U{pos:02d}",
                    "session_id": session_id,
                    "source": "up_next",
                    "position": pos,
                    "recommended_video_id": "",
                    "up_next_seed_id": "",
                    "rater1_category": "",
                    "rater2_category": "",
                    "final_category": "",
                    "notes": "",
                })

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for filename, fields, rows in [
        ("sessions.csv", SESSION_FIELDS, sessions),
        ("recommendations.csv", REC_FIELDS, recommendations),
    ]:
        path = outdir / filename
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Created {path} ({len(rows)} rows; data-entry fields intentionally blank)")

    print(f"Design target: {len(sessions)} profile-day sessions; {len(recommendations)} recommendation rows.")
    print("These are blank collection templates, not study data.")


if __name__ == "__main__":
    main()
