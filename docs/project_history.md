# Project history

This independent research project began in 2024 as a written research concept, developed with advising from a UC Berkeley data science professor, and I turned it into a full software implementation: a validated data pipeline, diversity metrics, statistical inference, and cloud ingestion.

**Where it stands**

- I completed a 10-day, 4-profile pilot (480 double-coded recommendations; data in `data/pilot/`, results in `results_pilot/`). Political-viewing profiles' mean entropy fell about 20% from days 1–5 to days 6–10; Cohen's kappa was 0.73. It is descriptive only.
- The pipeline (validation, SQL storage, entropy/UCC metrics, Cohen's kappa inter-rater agreement, profile-level bootstrap/permutation inference with pseudoreplication guardrails) is implemented and covered by 12 pytest tests.
- I deployed the S3 → Lambda → PostgreSQL ingestion pipeline on AWS and tested it end to end with the simulated 13,440-observation dataset in `data/generated_test/`.
- I plan to start collecting the 20-profile, 56-day study in summer 2027, after checking the protocol against the current YouTube Terms of Service (see `platform_and_ethics.md`).
