# Contributing

1. Run the tests and `verify-pack` as described in `README.md`.
2. Do not change a dataset, threshold or grader within v1. Those changes need a new version.
3. For a new leaderboard row, include the source report, its date and SHA-256, the sample size, caveats and raw outputs. Say what the model trained on. Use `null` for anything you did not measure.
4. Only add data you have the right to redistribute, and record its licence.

`SHA256SUMS` must list every other file. Regenerate it after any change.
