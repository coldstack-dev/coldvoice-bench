# The Slop Index Reproducible Receipts: ColdVoice Rewrite v3 (9B, 2026-12-08)

Independent, check-it-yourself reproduction pack for **`Coldstack/coldvoice-rewrite-v3-9b`** (`64.5 MB` Apache-2.0 LoRA on `Qwen/Qwen3.5-9B-Q4_K_M`) alongside **`Coldstack/coldvoice-rewrite-v2-9b`** and **stock `Qwen/Qwen3.5-9B` (`Q4_K_M`, no LoRA)** on Slashy's MIT-licensed [Slop Index](https://github.com/hgaddipati1118/slop-index) harness at pinned commit `6cc469b881efe5a3ed0c4b4becc6f420dfa7b237`.

> **Scope & Independence Notice:** This receipt reproduces the **60% deterministic mechanical layer** published in upstream `harness/score.py` (conciseness, anti-templating, rhythm, and AI tells; `0` = pre-AI human baseline, lower is better). ColdStack is not affiliated with Slashy or The Slop Index, and no external leaderboard submission has been filed. All `1,680` raw unedited outputs (`560` per arm, `112` scenarios x `5` samples, zero-shot) are included verbatim in `outputs.jsonl`.

## Combined 90-Model Comparison (87 Pinned Upstream Models + 3 Local Arms)

Standard competition ranks (lower is better; ties share the lower rank) are computed across the exact 90-model pool formed by combining all 87 models in upstream `site/public/bench.json` at commit `6cc469b881efe5a3ed0c4b4becc6f420dfa7b237` with our 3 local arms.

| Model | Email | Essay | Slack | Social | **OVERALL (of 90)** |
|---|---:|---:|---:|---:|---:|
| **ColdVoice Rewrite v3 (9B, 64.5 MB LoRA)** | **13.8 (#1)** | **3.0 (#1)** | 13.4 (#2) | **11.7 (#1)** | **10.5 (#1)** |
| Prose (published #1 of 87 upstream) | 20.0 (#5) | 14.5 (#5) | 18.9 (#40) | 12.2 (#2) | 16.4 (#2) |
| Motif 3 (published #2 of 87 upstream) | 15.5 (#2) | 17.2 (#13) | 14.9 (#8) | 18.7 (#8) | 16.6 (#3) |
| Inkling 2 Mini (published #3 of 87 upstream) | 20.7 (#7) | 16.4 (#10) | **12.6 (#1)** | 17.9 (#5) | 16.9 (#4) |
| Stock Qwen3.5-9B (Q4_K_M, no LoRA) | 19.4 (#3) | 13.4 (#3) | 16.8 (#20) | 20.2 (#11) | 17.5 (#5) |
| Nemotron 3.5 Lightning (published #4 upstream) | 21.2 (#8) | 16.6 (#11) | 15.5 (#12) | 19.4 (#9) | 18.2 (#6) |
| ColdVoice Rewrite v2 (9B, 64.5 MB LoRA) | 19.9 (#4) | 8.5 (#2) | 20.3 (#49) | 24.7 (#23) | 18.3 (#7) |
| Mistral Large 4 (published #5 upstream) | 24.0 (#14) | 13.8 (#4) | 13.9 (#5) | 23.6 (#18) | 18.8 (#8) |

### Axis Breakdown (90-Model Pool)

| Model | Conciseness | Anti-Templating | Rhythm | AI Tells | Em Dashes (560 outputs) |
|---|---:|---:|---:|---:|---:|
| **ColdVoice Rewrite v3 (9B)** | 5.5 (#30) | 14.0 (#2) | 8.7 (#35) | **18.2 (#1)** | **0** |
| Stock Qwen3.5-9B (Q4_K_M) | 4.6 (#26) | 31.5 (#17) | 14.5 (#74) | 21.9 (#4) | 0 |
| ColdVoice Rewrite v2 (9B) | 23.2 (#81) | **12.2 (#1)** | 5.3 (#16) | 29.2 (#28) | 0 |

In Slashy's 500-trial random axis-weight sensitivity sweep (each axis weight sampled in `0.10-0.45`), `coldvoice-rewrite-v3-9b` is the **cleanest arm in 100% of trials**.

## Reproduce in One Command

From the repository root:

```bash
bash slop-index-v3-2026-12-08/reproduce.sh
```

Or from inside `slop-index-v3-2026-12-08/`:

```bash
bash reproduce.sh
```

The script verifies `outputs.jsonl` against `SHA256SUMS`, clones `hgaddipati1118/slop-index` at exact commit `6cc469b881efe5a3ed0c4b4becc6f420dfa7b237`, copies `outputs.jsonl`, and runs unmodified `harness/score.py`.

## Files

- `outputs.jsonl`: All `1,680` raw unedited outputs (`560` each for `coldvoice-rewrite-v3-9b`, `coldvoice-rewrite-v2-9b`, and `qwen3.5-9b-stock`).
- `official_score.txt`: Verbatim terminal output of unmodified `harness/score.py --run coldvoice-v3-3arm`.
- `reproduce.sh`: Fresh-clone reproduction script pinned to commit `6cc469b881efe5a3ed0c4b4becc6f420dfa7b237`.
- `SHA256SUMS`: SHA-256 checksums for all receipt files in this folder.

## Model & Attribution

- Adapter weights: [`Coldstack/coldvoice-rewrite-v3-9b`](https://huggingface.co/Coldstack/coldvoice-rewrite-v3-9b) (Apache-2.0, `64.5 MB` GGUF LoRA).
- Historical v2 receipt pack: [`../slop-index-2026-12-08/`](../slop-index-2026-12-08/).
- License and ColdStack attribution terms: [`../LICENSE`](../LICENSE) and [`../NOTICE`](../NOTICE).
