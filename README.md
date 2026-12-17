# YouTube Recommendation Diversity Audit

I built this project to study a simple question: when a YouTube account watches a lot of political content, does the diversity of what it gets recommended shrink over time? It's an end-to-end workflow, from a study protocol and a six-category codebook to a validated database, diversity metrics, and a statistical analysis that only runs when the design supports it.

**Status:** The 10-day, 4-profile pilot is done (results below). The pipeline is built, tested, and deployed on AWS, and I'm planning to start the 20-profile, 8-week full study in summer 2027. Until then I test the full-study code on a simulated dataset (`data/generated_test/`, made with `scripts/generate_test_data.py`). The project began in 2024 and is ongoing; I developed the proposal and pilot design with advising from a UC Berkeley data science professor.

## Highlights

- **Research-grade Python/SQLite statistics pipeline:** Shannon entropy, Cohen's kappa, bootstrap confidence intervals, and permutation tests, with built-in guardrails against pseudoreplication (profile-level resampling, a five-profile-per-group minimum, and no imputed endpoints).
- **Strict validation and schema-level constraints:** CSVs are validated before import, and the SQL schema enforces valid categories, one session per profile-day, and unique positions.
- **Terraform-provisioned AWS pipeline (S3 → Lambda → PostgreSQL):** validates and loads double-coded CSVs for the full study; tested end to end.
- **12 pytest tests**, with the pipeline validated on a 13,440-observation simulated dataset.
- **Completed 10-day pilot:** 4 controlled profiles, 480 double-coded recommendations. Political-viewing profiles showed about a 20% drop in mean daily Shannon entropy from days 1–5 to days 6–10, while general-viewing profiles rose about 10% (descriptive, 2 profiles per group; see below).

**Tech stack:** Python, SQL, SQLite, PostgreSQL, AWS (S3, Lambda, RDS, Secrets Manager), Terraform, pytest, pandas, NumPy, Matplotlib.

## The study design

- **Full study: 4 profile conditions** (liberal politics, conservative politics, entertainment, neutral control), with 12 observations per profile-day: 8 Home recommendations and 4 Up Next.
- **Pilot (completed):** 4 profiles (2 political-viewing, 2 general-viewing) over 10 days, 12 recommendations per profile-day (480 observations). It's descriptive only: with two profiles per group, I report day-by-day metrics and profile-level changes and make no population-level claims.
- **Full study (planned for summer 2027):** 20 profiles (5 per condition) over 8 weeks / 56 days (13,440 planned observations). This is the design the inference code and AWS pipeline are built for.
- **Six-category codebook:** Politics - Liberal, Politics - Conservative, Entertainment - Sports, Entertainment - General, Educational/Neutral, Other.
- **Two independent coders** label every recommendation, then adjudicate disagreements. I calculate agreement (raw and Cohen's kappa) on the labels from before adjudication.

## What I built

- **Data layer:** a normalized SQLite schema with constraints (valid categories, one session per profile-day, unique positions) and strict CSV validation before anything is imported.
- **Metrics:** Unique Category Count, Shannon entropy, and normalized entropy for each profile-day.
- **Inference:** profile-level bootstrap confidence intervals and permutation tests. I use the profile as the resampling unit, since days from the same profile aren't independent, and inference is blocked unless there are at least five independent profiles per group.
- **Cloud ingestion:** Terraform and Lambda code for an S3 → Lambda → PostgreSQL pipeline, deployed on AWS and tested with the simulated dataset.
- **Tests:** 12 pytest tests covering validation, metrics, inference, and the Lambda loader.

## How it fits together

```
double-coded CSVs → validation → SQLite / PostgreSQL → metrics → plots + inference
                         ↑
        S3 upload → Lambda (same validation rules)
```

## Try it

Requires Python 3.10+.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest

# run the full analysis on the simulated dataset
python -m ytaudit init-db
python -m ytaudit import-csv --sessions data/generated_test/GENERATED_TEST_expanded_sessions.csv \
                             --recommendations data/generated_test/GENERATED_TEST_expanded_recommendations.csv
python -m ytaudit analyze --out results --planned-days 56
```

`analyze` writes per-day metrics, inter-rater agreement, trend plots, and `inference.json` to `results/`.

## How I record a profile-day (full-study protocol)

Each research profile gets a pseudonymous ID (`P01`, `P02`, ...). No account names, emails, or credentials go in the dataset. At 7:00 p.m. Central each day, I watch the two seed videos for that profile, then record the first eight Home recommendations and the first four Up Next recommendations. The Up Next rows note which seed produced them. Two coders then label every recommendation independently, and only after both sets of labels are saved do we discuss disagreements and record the final label. Each recommendation is one row in `recommendations.csv` and each profile-day is one row in `sessions.csv`. Screenshots stay in a private local folder and never go to GitHub.

`python scripts/create_collection_templates.py --config configs/expanded_8week.json --start-date YYYY-MM-DD` generates the blank CSVs for a study.

## Repo layout

| Folder | What's in it |
|---|---|
| `src/ytaudit/` | validation, metrics, inference, database, CLI, Lambda loader |
| `sql/` | SQLite and PostgreSQL schemas |
| `infra/terraform/` | AWS infrastructure code |
| `configs/` | pilot and expanded study designs |
| `docs/` | protocol, data dictionary, AWS pipeline, platform notes |
| `scripts/` | test-data generator, pilot analysis, CSV template builder, S3 upload, Lambda build |
| `data/pilot/`, `results_pilot/` | real pilot data and its descriptive results |
| `tests/` | pytest suite |

## Pilot results (real observations, descriptive only)

`data/pilot/` holds the 10-day pilot: 4 profiles (P01–P02 political-viewing, P03–P04 general-viewing) x 10 days x 12 recommendations = 480 double-coded observations (192 distinct video IDs). Reproduce with `python scripts/analyze_pilot.py`; outputs go to `results_pilot/`.

| Group | Mean daily entropy, days 1–5 | Days 6–10 | Change |
|---|---|---|---|
| Political-viewing (P01, P02) | 2.21 bits | 1.76 bits | -20.4% |
| General-viewing (P03, P04) | 2.01 bits | 2.22 bits | +10.4% |

Inter-rater agreement across all 480 recommendations: 77.9% raw, Cohen's kappa 0.73. Within the political group, P01 fell 21.9% and P02 fell 18.8%; in the general group, P03 rose 24.2% and P04 fell 2.5%.

With two profiles per group this is descriptive only. I don't report p-values or confidence intervals, and the pilot can't support population-level claims. It was recorded as `political_viewing` vs `general_viewing` profile types with baseline/later periods, so it uses its own CSV layout (`data/pilot/`) rather than the full-study importer, which expects the four conditions and the Home/Up Next split.

## A note on simulated results

Everything under `results_GENERATED_TEST_*` and `data/generated_test/` comes from the simulation (the pilot results above are the real ones). The generator builds in a roughly 35% entropy decline for political profiles, so those outputs test the code and are not findings about YouTube. See `data/generated_test/README.md`.

## Acknowledgments

Proposal and pilot design developed with advising from a UC Berkeley data science professor.

## A note on method

YouTube's Data API has no endpoint for personalized Home or Up Next feeds, and its policies prohibit scraping, so I record observations manually under the protocol in [`docs/protocol.md`](docs/protocol.md) and enter them into the CSV templates. See [`docs/platform_and_ethics.md`](docs/platform_and_ethics.md).
