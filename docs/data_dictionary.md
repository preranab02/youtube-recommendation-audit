# Data dictionary

The repository separates profile-day sessions from individual recommendation observations.

## `sessions.csv`

| Field | Meaning | Example / rule |
|---|---|---|
| `session_id` | Unique ID for a profile-day | `P01-D01` |
| `profile_id` | Pseudonymous controlled profile ID | `P01` |
| `profile_condition` | One of four protocol conditions | `liberal_politics` |
| `study_day` | Day number from 1 onward | `1`–`10` for pilot |
| `observed_at` | ISO-8601 local date-time, include offset | `2026-12-15T19:00:00-06:00` |
| `seed_video_1_id` | Video ID for first daily seed | ID only; no title required |
| `seed_video_2_id` | Video ID for second daily seed | ID only; no title required |
| `up_next_seed_id` | Which of the two seeds generated the Up Next list | Must equal seed 1 or seed 2 |

## `recommendations.csv`

| Field | Meaning | Rule |
|---|---|---|
| `recommendation_id` | Unique row ID | e.g. `P01-D01-H01` |
| `session_id` | Link to `sessions.csv` | Must exist |
| `source` | Recommendation surface | `homepage` or `up_next` |
| `position` | Position within that surface | Home 1–8; Up Next 1–4 |
| `recommended_video_id` | YouTube video ID | Video ID only; no account names or personal data |
| `up_next_seed_id` | Seed associated with the Up Next list | Blank for Home rows; equals session field for Up Next rows |
| `rater1_category` | First coder's independent label | One of six codebook labels |
| `rater2_category` | Second coder's independent label | One of six codebook labels |
| `final_category` | Adjudicated category | One of six codebook labels |
| `notes` | Short coding note | Optional; no personal information |

A complete profile-day must have exactly eight Home rows (positions 1–8) and four Up Next rows (positions 1–4). The validator enforces these counts.

## Pilot files (`data/pilot/`)

The completed pilot uses a simpler layout than the full study, because it recorded two broad profile types and a baseline/later split instead of the four conditions and the Home/Up Next split. These files are analyzed by `scripts/analyze_pilot.py`, not the database importer.

`pilot_sessions.csv`: `session_id` (e.g. `P01_D01`), `profile_id`, `profile_type` (`political_viewing` or `general_viewing`), `day` (1-10), `period` (`baseline` = days 1-5, `later` = days 6-10), `videos_reviewed` (12).

`pilot_recommendations.csv`: `video_id` (YouTube video ID), `session_id`, `profile_id`, `profile_type`, `day`, `period`, `recommendation_position` (1-12), `coder_1_label`, `coder_2_label`, `adjudicated_label` (one of the six codebook labels), `allowed_categories`.

## Data minimization

I keep the dataset to video IDs, category labels, and pseudonymous profile IDs. Screenshots, account handles, email addresses, names, login credentials, cookies, personal watch history, and other private information stay out of the repo. Raw screenshots, if I take any, stay in a private local folder and never go to GitHub or a public S3 bucket.
