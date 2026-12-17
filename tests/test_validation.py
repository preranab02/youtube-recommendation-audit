import pandas as pd
from ytaudit.validation import validate_frames, SESSION_COLUMNS, REC_COLUMNS


def make_frames():
    sessions = pd.DataFrame([{
        "session_id":"P01-D01", "profile_id":"P01", "profile_condition":"liberal_politics",
        "study_day":"1", "observed_at":"2026-12-15T19:00:00-06:00",
        "seed_video_1_id":"seedAAA", "seed_video_2_id":"seedBBB", "up_next_seed_id":"seedAAA"
    }], columns=SESSION_COLUMNS)
    rows = []
    for i in range(1, 9):
        rows.append({"recommendation_id":f"H{i}", "session_id":"P01-D01", "source":"homepage", "position":str(i),
                     "recommended_video_id":f"vidH{i}", "up_next_seed_id":"", "rater1_category":"Other",
                     "rater2_category":"Other", "final_category":"Other", "notes":""})
    for i in range(1, 5):
        rows.append({"recommendation_id":f"U{i}", "session_id":"P01-D01", "source":"up_next", "position":str(i),
                     "recommended_video_id":f"vidU{i}", "up_next_seed_id":"seedAAA", "rater1_category":"Other",
                     "rater2_category":"Other", "final_category":"Other", "notes":""})
    return sessions, pd.DataFrame(rows, columns=REC_COLUMNS)


def test_valid_complete_session_passes():
    sessions, recs = make_frames()
    assert validate_frames(sessions, recs) == []


def test_missing_recommendation_fails():
    sessions, recs = make_frames()
    errors = validate_frames(sessions, recs.iloc[:-1].copy())
    assert any("expected 12 recommendation rows" in e for e in errors)


def test_generated_test_generator_output_validates_and_is_labeled(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from ytaudit.ingest import read_csvs
    from ytaudit.validation import validate_frames
    script = Path(__file__).resolve().parents[1] / "scripts" / "generate_test_data.py"
    subprocess.run([sys.executable, str(script), "--out", str(tmp_path)], check=True, capture_output=True)
    sessions_path = tmp_path / "GENERATED_TEST_pilot_sessions.csv"
    recs_path = tmp_path / "GENERATED_TEST_pilot_recommendations.csv"
    assert sessions_path.read_text().startswith("# GENERATED TEST DATA")
    sessions, recs = read_csvs(sessions_path, recs_path)
    assert len(recs) == 480
    assert validate_frames(sessions, recs) == []
    assert (recs["notes"] == "GENERATED TEST DATA").all()
