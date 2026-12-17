-- PostgreSQL version of schema.sql (for the optional AWS RDS deployment).
CREATE TABLE IF NOT EXISTS audit_sessions (
    session_id TEXT PRIMARY KEY,
    profile_id TEXT NOT NULL,
    profile_condition TEXT NOT NULL CHECK (profile_condition IN (
        'liberal_politics', 'conservative_politics', 'entertainment', 'neutral_control')),
    study_day INTEGER NOT NULL CHECK (study_day >= 1),
    observed_at TIMESTAMPTZ NOT NULL,
    seed_video_1_id TEXT NOT NULL,
    seed_video_2_id TEXT NOT NULL,
    up_next_seed_id TEXT NOT NULL,
    UNIQUE (profile_id, study_day),
    CHECK (up_next_seed_id = seed_video_1_id OR up_next_seed_id = seed_video_2_id)
);

CREATE TABLE IF NOT EXISTS recommendations (
    recommendation_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES audit_sessions(session_id) ON DELETE CASCADE,
    source TEXT NOT NULL CHECK (source IN ('homepage', 'up_next')),
    position INTEGER NOT NULL CHECK (position >= 1),
    recommended_video_id TEXT NOT NULL,
    up_next_seed_id TEXT,
    rater1_category TEXT NOT NULL CHECK (rater1_category IN (
        'Politics - Liberal','Politics - Conservative','Entertainment - Sports',
        'Entertainment - General','Educational/Neutral','Other')),
    rater2_category TEXT NOT NULL CHECK (rater2_category IN (
        'Politics - Liberal','Politics - Conservative','Entertainment - Sports',
        'Entertainment - General','Educational/Neutral','Other')),
    final_category TEXT NOT NULL CHECK (final_category IN (
        'Politics - Liberal','Politics - Conservative','Entertainment - Sports',
        'Entertainment - General','Educational/Neutral','Other')),
    notes TEXT,
    UNIQUE (session_id, source, position)
);
CREATE INDEX IF NOT EXISTS idx_sessions_profile_day ON audit_sessions(profile_id, study_day);
CREATE INDEX IF NOT EXISTS idx_recommendations_session ON recommendations(session_id);
