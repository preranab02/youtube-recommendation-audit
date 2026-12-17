# Simulated test data

I generated everything in this folder with `scripts/generate_test_data.py`. It's simulated
data (separate from my real pilot in `data/pilot/`) that I use to exercise the import, validation, metrics, and inference code end to end,
and it isn't research data.

| File | Contents |
|---|---|
| `GENERATED_TEST_pilot_*.csv` | pilot-sized simulation: 4 profiles x 10 days x 12 = 480 generated test observations (not my real pilot; that is in `data/pilot/`) |
| `GENERATED_TEST_expanded_*.csv` | 20 profiles x 56 days x 12 = 13,440 generated test observations |

The simulation is parameterised so political profiles show roughly a 35% decline in
entropy and non-political profiles show almost none. That effect is built in by the
generator, so any significant result here is a property of the simulation, not evidence
about YouTube. Every file has a banner on line 1 (the importer skips `#` lines),
`TEST-` session IDs, `TEST_` video IDs, and `GENERATED TEST DATA` in the notes column.

Reproduce:

```bash
python scripts/generate_test_data.py --out data/generated_test
python -m ytaudit --db database/GENERATED_TEST_expanded.sqlite import-csv \
  --sessions data/generated_test/GENERATED_TEST_expanded_sessions.csv \
  --recommendations data/generated_test/GENERATED_TEST_expanded_recommendations.csv
python -m ytaudit --db database/GENERATED_TEST_expanded.sqlite analyze \
  --out results_GENERATED_TEST_expanded --planned-days 56 --data-label "GENERATED TEST DATA"
```

I keep the generated test databases and results separate from any real collection database.
