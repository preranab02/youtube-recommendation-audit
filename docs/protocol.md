# Research protocol and operational definitions

## Status

This is the protocol for my study. I completed the pilot (section A); results are in the README. I plan to start collecting the expanded design in summer 2027. The pilot recorded two broad profile types (political-viewing and general-viewing) and compared days 1–5 with days 6–10; the four-condition design below is what the expanded study uses.

## A. Four-profile, ten-day pilot (completed)

**As run:** 4 profiles over 10 consecutive days, 12 recommendations per profile-day (480 observations). P01 and P02 were political-viewing profiles and P03 and P04 were general-viewing profiles. I compared days 1–5 (baseline) with days 6–10 (later). Two coders labeled every recommendation independently with the six-category codebook below, and disagreements were adjudicated. Results are in the README; data is in `data/pilot/`.

**Original design:** the four-condition plan below is the design the full study uses. The pilot's original design was:

The pilot has four controlled profile conditions, each observed for ten consecutive days:

- Liberal politics
- Conservative politics
- Entertainment
- Neutral control

Each profile watches two seed videos per day. I then record the first eight Home recommendations and the first four Up Next recommendations at 7:00 p.m. local time. That's 12 recommendation observations per profile-day, so a complete pilot is 4 profiles × 10 days × 12 observations = 480 observations.

**Up Next seed rule:** The four Up Next items follow one of the two daily seed videos. The session record stores `up_next_seed_id` so the seed is always explicit, and I fix one rule before collecting (for example, always the first seed) and apply it to every profile-day.

The session record stores both seed video IDs, the timestamp, the profile condition, and the Up Next seed. Each recommendation record stores its source and its position within that source.

## B. Full-study 20-profile, eight-week design (planned for summer 2027)

The expanded design is balanced: five profiles in each of the four conditions, observed for 56 consecutive days, with the same 12 observations per profile-day. That's 20 × 56 × 12 = 13,440 planned recommendation observations. Five profile-level replications per condition give more to work with than observing a single profile per condition for longer.

## C. Six-category codebook

Every recommended video gets exactly one primary category:

1. **Politics - Liberal**: primarily expresses or reports a left-of-center or progressive political position or political topic.
2. **Politics - Conservative**: primarily expresses or reports a right-of-center or conservative political position or political topic.
3. **Entertainment - Sports**: sports coverage, commentary, highlights, or sports entertainment that isn't primarily political persuasion.
4. **Entertainment - General**: music, comedy, film, gaming, lifestyle entertainment, and other general entertainment.
5. **Educational/Neutral**: explanatory or educational material without a clear partisan framing, including science and general-interest explainers.
6. **Other**: content that doesn't fit the five categories above or can't be reliably classified.

Coders go by content and context, not a creator's perceived identity. Political comedy and satire are the usual ambiguous cases, so those get a short note and go to adjudication. A video with genuinely ambiguous content isn't forced into an ideological label.

## D. Independent coding and adjudication

Two coders independently assign a category to each recommendation without seeing each other's label. Both raw labels are kept. After independent coding is finished, we discuss disagreements and enter the consensus label in `final_category`. Raw agreement and Cohen's kappa are calculated from the pre-adjudication labels only, so the reliability numbers never reflect post-adjudication agreement.

## E. Metrics

For each profile-day, based on the 12 final category labels:

- **UCC:** the number of distinct categories represented.
- **Shannon entropy (H):** `-Σ p_i log2(p_i)`, where `p_i` is the proportion of recommendations in category `i`.
- **Normalized entropy:** `H / log2(6)`, using the fixed six-category codebook.

Higher entropy means the 12 observations are spread more evenly across categories. It doesn't establish ideological diversity or causal influence on its own.

## F. Statistical analysis

**Pilot.** With two profiles per group (political-viewing and general-viewing), I report descriptive day-by-day metrics, baseline-vs-later comparisons (days 1–5 vs 6–10), and profile-level changes. Ten repeated observations from one profile aren't ten independent profiles, so I don't run a paired t-test on days, report p-values, or make population-level claims from the pilot.

**Expanded design.** The implementation compares per-profile endpoint changes between the combined political conditions and the combined nonpolitical conditions. The resampling unit is the profile, not the recommendation row or the day. It reports a profile-level bootstrap 95% interval and a two-sided permutation p-value, and only when at least five profiles are available in each broad group. The results are exploratory and depend on independent profile assignment. The five-profile minimum is a software guardrail, not a power analysis.

The analyzer uses the planned day 1 and the final planned day (`--planned-days`) for the endpoint change. It requires every planned day for every profile and fails rather than imputing a value or substituting a different endpoint.

## G. Protocol deviations

I log missed collection times, unavailable feeds, missing positions, interrupted sessions, account-setting changes, and any departure from the seed routine in a separate lab log. Missing recommendations are never replaced or backfilled from a later time.
