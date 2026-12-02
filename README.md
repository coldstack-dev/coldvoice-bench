# ColdVoice-Bench v1.1

A benchmark for local writing models. It reports each of its four tracks separately.

| Track | Items | What it checks |
|---|---:|---|
| `voice_public_v1` | 90 briefs, 3 authors | Invented facts, copied text, coherence, author voice and AI detection |
| `shortform_slop_v1` | 71 + 10 sparks | Short-post style, a 3-model detector exam, logic and faithfulness |
| `expert_e1_v1` | 172 cases: 69 FDA, 103 veterans' appeals | Outcome, citations, escalation flags and made-up citations |
| `airgap_g10_v1` | Your own runs | No external network calls, plus load time, memory and speed |

## Run it

You need Python 3.12 or newer. Scoring uses only the standard library. Run these from this folder:

```sh
python3 -m coldvoice_bench verify-pack
python3 -m coldvoice_bench leaderboard
python3 -m coldvoice_bench score voice_public_v1 --outputs out.jsonl --scores scores.jsonl --human-scores human.jsonl --g1 g1.json
python3 -m coldvoice_bench score shortform_slop_v1 --outputs out.jsonl --scores scores.jsonl
python3 -m coldvoice_bench score expert_e1_v1 --outputs answers.jsonl
python3 -m coldvoice_bench score airgap_g10_v1 --strace trace.txt --bench bench.json
```

`--scores`, `--human-scores`, `--g1` and `--posel-dir` are optional. Any metric that needs a missing file is `null`, and the report lists that file under `not_supplied`. `SCHEMA.md` describes every file.

Exit codes: 0 means OK, 1 means a pack or airgap check failed, and 2 means the input is invalid.

### Optional Track 2 gate

The gate metrics need Jacob Posel's gate code, which is not included. It comes from [poseljacob/Inkling-2-Mini-tweet-v5](https://huggingface.co/poseljacob/Inkling-2-Mini-tweet-v5), where the licence is listed as MIT. Read `THIRD_PARTY_NOTICES.md` first. Then download the three files and pass their folder:

```sh
for v in 3 4 5; do
  curl -fL --create-dirs -o "../posel/voice_gate_v$v.py" "https://huggingface.co/poseljacob/Inkling-2-Mini-tweet-v5/resolve/78606e00a439956d47d68b356dc48cc2f5f215b0/voice_gate_v$v.py"
done
python3 -m coldvoice_bench score shortform_slop_v1 --outputs out.jsonl --posel-dir ../posel
```

Keep the files outside this folder, or `verify-pack` will fail. The scorer runs this code only if all three files match the pinned SHA-256 values. It never downloads them.

### Per-author shape check

Fit a profile from at least five non-empty training documents per author and format. Keep your input and output files outside the pack. Supply the held-out and evaluation IDs in a UTF-8 text file, one ID per line. Use an empty file for datasets with no held-out or evaluation IDs.

```sh
python3 -m coldvoice_bench fit-shape --train train.jsonl --forbid-ids heldout.ids --out profiles.json
python3 -m coldvoice_bench score-shape --profiles profiles.json --author demo --format essay --outputs drafts.jsonl
```

The check measures paragraph cadence and length against the selected author's training profile. It uses only the Python standard library and returns `ai_text_classifiers_used: []`. Authorship, factual accuracy and writing quality require separate evidence. See [input and output fields](SCHEMA.md#per-author-shape-check) and [how the check works](METHODOLOGY.md#per-author-shape-check).

## Run the tests

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t . -v
cd data/expert_e1_v1 && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_eval_expert_e1
```

The G1 test also needs numpy, scipy and scikit-learn. It is skipped without them. Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1` before you run it, or it may use most of the machine's cores. With that limit it took under 3 minutes on our test server.

## Limitations

- Results are in `LEADERBOARD.md` and `leaderboard.json`. Every verified row has a source report or receipt with the date, SHA-256, sample size and caveats. The sealed exam covers 150 held-out items and has its own [receipt](receipts/sealed-exam-2026-12-02.json). Pending rows have no numbers.
- The Cold Voice rows use different models in different tracks. Do not combine them.
- The Cold Voice M2 rows are **not detector-free** and are retired. The M2_clean rows replace them: no detector was used to train or choose that model. `METHODOLOGY.md` also covers the M0 rows.
- The questions and answers become public when this pack is released. After that, a good score cannot prove that a model never saw them. Say what your model trained on.
- Read the limits in `METHODOLOGY.md`. Licences are in `DATA_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.
