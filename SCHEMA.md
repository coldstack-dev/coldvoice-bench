# File formats

JSONL files hold one JSON object per line, and every object has a string `id`. Duplicate ids, unknown ids and wrong types are errors. A missing or empty output counts as a failure in pass rates. An answered item with no row in the scores file is an error.

## Outputs for tracks 1 and 2

```json
{"id": "eval71-001", "text": "Your model's output"}
```

The ids and prompts are in each track's `inputs.jsonl`. Track 1 gives the model the `brief`. Track 2 gives it the `spark`.

## Track 1 scores

`--scores` covers your outputs. `--human-scores` must cover all 90 human references. Both use this format:

```json
{"id": "...", "coherence_5check": true, "fact_ok": true, "ppl": 12.3, "detectors": {"desklib": 0.1}}
```

`detectors` must hold a score for all 11 names in `data/voice_public_v1/detectors.json`. The example shows one. Five reference texts are withheld, so outside users cannot produce a full `--human-scores` file from this pack alone. Without it, `ppl_ratio` and `max_detector_auroc_dist` are `null`.

`--g1` takes the output of the G1 tool, with one entry per author:

```json
{"pub-obama": {"auroc": 0.9, "power_a": 0.99, "power_b": 0.4, "n_per_side": 25}}
```

Make it with `python3 -m coldvoice_bench.g1 --outputs out.jsonl --stock-outputs stock.jsonl > g1.json`. This needs numpy, scipy, scikit-learn, torch and transformers, and it downloads `intfloat/e5-large-v2` if it is not already cached.

### Other Track 1 files

- `references.jsonl` has the human text, its SHA-256, licence and source. `text` is `null` for the 5 withheld items.
- `lower_vocab.txt` and `copy8_hashes.json` support the fact and copy-8 checks.

## Track 2 scores

```json
{"id": "eval71-001", "p_human": 0.42, "makes_sense": true, "faithful": true}
```

`p_human` runs from 0 to 1. Reports show it as a percentage.

`--posel-dir` is an optional folder that holds `voice_gate_v3.py`, `voice_gate_v4.py` and `voice_gate_v5.py`. `README.md` says how to get them. Without it, `gate_clean_pct`, `antithesis_free_pct`, `crutch_free_pct` and `fact_grounded_pct` are `null`. A missing or changed file is an error.

## Track 3 answers

```json
{"id": "...", "decision_outcome": "...", "citations": ["21 CFR 211.22"], "escalation_flags": ["..."], "prose": "..."}
```

Give the model only `holdout_inputs.jsonl` and the allowed labels in `rules.json`. `sealed_holdout.jsonl` holds the answers. `train.jsonl` may be used for training or retrieval, but say if you used it.

## Track 4 files

`--strace` takes one or more `strace -f -e trace=network` logs. `--bench` takes a JSON list:

```json
[{"threads": 8, "cold_load_s": 15.1, "peak_rss_gib": 5.66, "decode_tok_s": 4.69}]
```

## `leaderboard.json`

Each row has `track`, `subset`, `system`, `status`, `n`, `metrics`, `source` and `caveats`. For verified rows, `source` holds `report`, `date` and `sha256`. For pending rows, `n`, `source` and every metric are `null`. In a verified row, a `null` or absent metric means the row does not report it.

The retired Cold Voice M2 rows also have `detector_free_training: false` and `superseded_by_m2_clean: true`. The M2_clean rows have `detector_free_training: true`. `METHODOLOGY.md` explains why. Rows without these fields make no claim either way.

Tracks may list a subset of their metrics under `detector_metrics` for a separate table. The `sealed_exam` object holds its own rows, caveats, detector columns and a relative link to a receipt. Its `req_coverage` is a fraction. Its `length_ratio` compares output length with human reference length. `wall7_1pct_delta_vs_m2_pp` is the change from the rescored M2_clean baseline in percentage points.

## Per-author shape check

Training JSONL uses string fields `id`, `author`, `format` and `text`. IDs must be unique. The fitter refuses evaluation IDs and chunks whose ID prefix before `#` matches a supplied evaluation ID. The profile output is a JSON object keyed by author, then by format under `formats`. It contains aggregate statistics and the author and format labels.

Draft JSONL uses string fields `id` and `text`. The scorer prints one JSON object per draft with the draft ID, measured features, length ratio, score, violations, and `ai_text_classifiers_used: []`. `PASS` means all hard checks passed. `FAIL` means the draft was empty or fell outside at least one hard band. `INCOMPLETE` means the selected author or format has no profile. These statuses are reported in JSONL. Invalid input exits with code 2.
