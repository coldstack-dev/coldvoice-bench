# Changelog

## v1.1 (2026-12-02)

- Added a standard-library per-author shape check for length and paragraph cadence, with training-only profile fitting and explicit held-out ID checks.
- Added the 150-item sealed exam table for `V3_9B_Bo4`, `V3_9B_Bo1` and rescored `M2_clean_Q4KM`, with a checksum receipt.
- Moved detector scores and composites into labeled leaderboard tables.

## 1.2.0 - 2026-12-06
- Added `coldvoice_bench.fact_lock` (`fact-audit` and `compare-arms` CLI subcommands): deterministic signed Fact Lock (`-10%`, `-$500`, `$1,000`, URL/DOI-exempt), Identity-Copy Jaccard guard (`>= 0.90`), 8-gram training memorization check, style hygiene counters, and Markdown head-to-head arm comparator.
- Added `coldvoice_bench.windowed_panel`: 150-word overlapping sliding-window `WIN_PASS` aggregator and explicit `DetectorSpec` (`softmax_2` vs `sigmoid_1`) polarity scorer for open-weights detectors.
- Added SHA-pinned GitHub Actions CI (`.github/workflows/ci.yml`, `permissions: contents: read`) running the full `unittest` suite and `verify-pack`.
