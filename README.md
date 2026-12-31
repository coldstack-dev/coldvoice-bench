> **Archived:** ColdVoice and public Cold benchmarks now live at **[coldstack-dev/coldstack](https://github.com/coldstack-dev/coldstack)** and **[coldbench.dev](https://coldbench.dev)**.

---

# ColdVoice-Bench v1.2

A benchmark for local writing models (MIT). It reports each of its four tracks separately, plus `v1.2` multi-arm comparison (`compare-arms`) with signed Fact Lock, Identity-Copy Jaccard guard, 8-gram Anti-Copy, and sliding-window `WIN_PASS`.

> **Companion Compiler:** Want to compile your own private `129–177 MB` local voice LoRA and verify offline Ed25519 receipts? See **[`ColdStack-dev/coldvoice-compile`](https://github.com/ColdStack-dev/coldvoice-compile)** (`Apache-2.0`).
>
> **The Slop Index Receipts v3 (2026-12-08):** All `1,680` raw unmodified outputs (`v3`, `v2`, and stock `Qwen3.5-9B`), verbatim `harness/score.py` receipts, and a 1-command fresh-clone reproduction script reproducing [`Coldstack/coldvoice-rewrite-v3-9b`](https://huggingface.co/Coldstack/coldvoice-rewrite-v3-9b) at **`10.5` Overall (#1 of 90)**, **`3.0` Essays (#1)**, **`13.8` Email (#1)**, **`11.7` Social (#1)**, **`13.4` Slack (#2)**, and **`18.2` AI Tells (#1)** on the 60% mechanical layer (unaffiliated with Slashy): **[`slop-index-v3-2026-12-08/`](slop-index-v3-2026-12-08/)**.
>
> **The Slop Index Receipts v2 (2026-12-08):** Historical `v2` 3-arm pack reproducing [`Coldstack/coldvoice-rewrite-v2-9b`](https://huggingface.co/Coldstack/coldvoice-rewrite-v2-9b) at **`8.5` Essays (#1 of 90)** and **`12.2` Anti-Templating (#1 of 90)** on the 60% mechanical layer: **[`slop-index-2026-12-08/`](slop-index-2026-12-08/)**.

| Track | Items | What it checks |
|---|---:|---|
| `voice_public_v1` | 90 briefs, 3 authors | Invented facts, copied text, coherence, author voice and AI detection |
| `shortform_slop_v1` | 71 + 10 sparks | Short-post style, a 3-model detector exam, logic and faithfulness |
| `expert_e1_v1` | 172 cases: 69 FDA, 103 veterans' appeals | Outcome, citations, escalation flags and made-up citations |
| `airgap_g10_v1` | Your own runs | No external network calls, plus load time, memory and speed |

## Run it

You need Python 3.10 or newer. Scoring uses only the standard library. Run these from this folder:

```sh
python3 -m coldvoice_bench verify-pack
python3 -m coldvoice_bench leaderboard
python3 -m coldvoice_bench score voice_public_v1 --outputs out.jsonl --scores scores.jsonl --human-scores human.jsonl --g1 g1.json
python3 -m coldvoice_bench score shortform_slop_v1 --outputs out.jsonl --scores scores.jsonl
python3 -m coldvoice_bench score expert_e1_v1 --outputs answers.jsonl
python3 -m coldvoice_bench score airgap_g10_v1 --strace trace.txt --bench bench.json
python3 -m coldvoice_bench compare-arms --arm baseline=baseline.jsonl --arm candidate=candidate.jsonl
```

`--scores`, `--human-scores`, `--g1` and `--posel-dir` are optional. Any metric that needs a missing file is `null`, and the report lists that file under `not_supplied`. `SCHEMA.md` describes every file.

Exit codes: 0 means OK, 1 means a pack or airgap check failed, and 2 means the input is invalid.

## Sealed writing exam, December 2–3, 2026

On 150 unseen briefs from five public-domain or Creative Commons authors, the 9B DPO JOINT model selected one of 16 drafts per brief (Bo16). The scorer counted **0.040 fabrications per document**, compared with **2.148** for the M2_clean baseline, about a **53-fold reduction**. In a separate blind reading of ten items from the exam, the project owner chose the human draft **9/10** times and the baseline once. [Blind results and retractions](MISSES_AND_RETRACTIONS.md)

| Sealed measure (150 documents per arm) | 9B DPO JOINT Bo16 | M2_clean baseline | Human reference |
|---|---:|---:|---:|
| Grounding, fabrications per document | 0.040 | 2.148 | 0.000 |
| Documents with zero scored inventions | 97.3% | 40.0% | 100.0% |
| Voice realism proxy, Wall-7 pass at 1% | 84.0% | 79.3% | 94.7% |
| Automated five-check pass | 90.0% | 62.0% | 72.7% |

The grounding scorer uses a vocabulary that includes the held-out reference. A zero means the scorer found no unsupported specifics. Wall-7 requires agreement from seven independent exam detectors at their 1% false-positive operating points. The model scored **10.7 percentage points below the observed human ceiling** on this measure. No AI text classifiers were used in training, mining or candidate selection (`ai_text_classifiers_used: []`).

The five-check rubric applies fixed thresholds even to human prose. For example, a reference can use a fact outside the brief's checklist or express the point in words the adherence check misses. The human references triggered 28 fact-grounding failures and 11 adherence failures, with overlap possible. The blended `TRUE-pub` score counts documents passing both the checklist and Wall-7. DPO passed both on 116/150 (77.3%), humans on 103/150 (68.7%). That difference measures the rubric. We retract the claim that it demonstrates better-than-human writing.

**Posel eval71** uses a separate set of 71 short posts. The mean detector score is on a 0–100 scale. A pass requires a score of at least 50.

| Posel eval71 | Mean score | Pass rate |
|---|---:|---:|
| 9B DPO JOINT Bo16 | 53.8 | 63.4% |
| M2 JOINT Bo8 | 57.1 | 64.8% |
| Posel dataset human posts | 59.5 | 64.8% |

All 50 entries in the frozen source manifest matched before release. The two exam summary tables and the Posel table are byte-identical to their frozen originals. The public arm record retains the two frozen arm hashes and removes machine paths. From the repository root, run `sha256sum --strict --check SHA256SUMS` to verify the public files. The nested manifest also identifies withheld inputs and draft files by hash. [Frozen receipts and aggregate tables](receipts/2026-12-02-joint/)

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

## Part of ColdStack

`coldvoice-bench` is the open evaluation harness for the ColdStack ecosystem:

| Repository | What it provides | Release |
|---|---|---|
| [**`ColdStack-dev/coldvoice-compile`**](https://github.com/ColdStack-dev/coldvoice-compile) | Apache-2.0 `~80 ms` zero-GPU `style-card` extractor + private `129 MB` local voice LoRA compiler + offline fail-closed Ed25519 receipt verifier. | [v0.2.2](https://github.com/ColdStack-dev/coldvoice-compile/releases/tag/v0.2.2) |
| [**`ColdStack-dev/coldstack`**](https://github.com/ColdStack-dev/coldstack) | **ColdMemory** (zero-dep `196`-token local MCP memory, `<25 MB` live `watch --install-service`, Karpathy `llm-wiki` stale detection) + `.cold` cartridge loader & zero-GB Hugging Face GGUF scanner (`cold-cartridge scan --hf`). | [v0.4.3](https://github.com/ColdStack-dev/coldstack/releases/tag/v0.4.3) |
| [**`ColdStack-dev/cold-cartridges`**](https://github.com/ColdStack-dev/cold-cartridges) | Apache-2.0 signed `.cold` bundles & direct `.adapter.gguf` drop-ins (`diff-patch-v1`, `code-reviewer-v1`, `resume-builder-v4`, `ui-editorial-v1`) with Ed25519 eval receipts. | [v1.2.0](https://github.com/ColdStack-dev/cold-cartridges/releases/tag/v1.2.0) |
| [**`ColdStack-dev/cold-tools`**](https://github.com/ColdStack-dev/cold-tools) | 8 standalone local CLI safety and ops tools for coding agents (`guard`, `cleaner`, `fix`, `verify`, `rewind`, `release`, `box`, `locker`, `6,150` tests). | [coldstack.dev/tools](https://coldstack.dev/tools) |
