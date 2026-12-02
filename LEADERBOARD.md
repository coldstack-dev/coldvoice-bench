# ColdVoice-Bench v1.1 leaderboard

Every verified result cites its report or receipt. Each track reports its own results. The short-form table uses the original prompts, including quote context omitted from some packed items. One unreproducible Cold Voice short-form arm is omitted. It ranked below Inkling on the 10-spark arena. M2_clean replaces the retired M2 rows. The M0 rows in voice_public_v1 used detector results during selection. See METHODOLOGY.md.

## Sealed exam (2026-12-02)

The long-form sealed exam uses the same 150 held-out items across all three arms. M2_clean_Q4KM was rescored with the same scorer. TRUE-pub requires both the 5-check and Wall-7 at 1% FPR.

| System | Status | n | fab_per_doc | no_invented_pct | coherence_5check_pct | req_coverage | length_ratio |
|---|---|---:|---:|---:|---:|---:|---:|
| V3_9B_Bo4 | verified | 150 | 0.546 | 70.0 | 70.67 | 0.6721 | 1.020 |
| V3_9B_Bo1 | verified | 150 | 1.466 | 51.34 | 54.67 | 0.6894 | 1.102 |
| M2_clean_Q4KM | verified | 150 | 2.148 | 40.0 | 62.0 | 0.7787 | 1.152 |

### Sealed exam detector results and TRUE-pub composite

| System | Status | n | TRUE_pub_pct | TRUE_pub_count | wall7_1pct_pct | wall7_5pct_pct | wall7_1pct_delta_vs_m2_pp |
|---|---|---:|---:|---:|---:|---:|---:|
| V3_9B_Bo4 | verified | 150 | 47.33 | 71/150 | 72.67 | 41.33 | -6.7 |
| V3_9B_Bo1 | verified | 150 | 38.67 | 58/150 | 73.33 | 48.0 | -6.0 |
| M2_clean_Q4KM | verified | 150 | 46.0 | 69/150 | 79.33 | 52.0 | 0.0 |

The rescored M2_clean_Q4KM averaged 3.9 times as many fabrications per document as Bo4. Required-fact coverage fell to 0.67 versus 0.78. Kagan was the Bo4 outlier at 1.53 fabrications per document.
Bo4 uses four times the decode budget of Bo1. Bo1 scored below the rescored baseline on the TRUE-pub composite. Bo4 passed the sealed gate with a lower Wall-7 pass rate than the baseline.
The factuality scorer builds its vocabulary from training text and held-out reference text. The sealed exam and the 90-brief public track have different scopes. The shape gate was added as a separate metric and has no recorded score in this exam.

[Sealed exam receipt](receipts/sealed-exam-2026-12-02.json)

## voice_public_v1

Long-form author voice. Each author has its own tables. Percentages are out of 100. PPL ratio is best near 1.

### se-acct-10799424

| System | Status | n | coherence_5check_pct | fact_ok_pct | facts_pass_pct | invented_specifics_rate | no_invented_docs_pct | ppl_ratio | copy8_doc_pct | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Human reference | verified | 30 | 80.0 | 86.7 | 100.0 | 0.0 | 100.0 | 1.0 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. References were also used to build the fact vocabulary. |
| Stock Qwen3.5-9B (few-shot) | verified | 30 | 76.7 | 93.3 | 20.0 | 0.1359 | 70.0 | 1.067 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. Both G1 power checks passed. |
| Cold Voice 9B, shared 5-author M2_clean, detector-free (Q4_K_M) | verified | 30 | 86.7 | 93.3 | 3.3 | 0.3368 | 26.7 | 0.626 | 0.0 | RUNG3-M2-CLEAN-V2-ZEROLEAK-2026-12-02.md, 2026-12-02. Detector-free training: no AI-text detector was used to mine negatives, train or choose this model. An independent review covered the training and selection code. Detector results are reported separately. 30 briefs for this author only. Both G1 power checks passed. The shared arm is a different model for pub-obama than for the other two authors. Do not combine them. |
| Cold Voice 9B, shared 5-author M2 HardNegNormDPO (Q4_K_M) | verified | 30 | 53.3 | 60.0 | 6.7 | 0.4354 | 30.0 | 0.635 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. NOT detector-free. RETIRED: the M2_clean row in this table replaces this one. Desklib and Fast-DetectGPT helped pick this model's DPO training negatives, and a score that included detectors was used to accept it. 30 briefs for this author only. Copy-8 is not in the report. Both G1 power checks passed. The shared arm is a different model for pub-obama than for the other two authors. Do not combine them. |
| Cold Voice 9B, dedicated M0 (BF16) | verified | 30 | 56.7 | 70.0 | 10.0 | 0.3922 | 33.3 | 0.646 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. Both G1 power checks passed. One model per author. Stock Qwen3.5-9B beats it on facts and the 5-check. |
| Cold Voice 9B, dedicated M0 (Q4_K_M) | verified | 30 | 63.3 | 76.7 | 13.3 | 0.4146 | 26.7 | 0.654 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. Both G1 power checks passed. One model per author. Stock Qwen3.5-9B beats it on facts and the 5-check. This GGUF was not archived. |
| Inkling-2-Mini, dedicated LoRA SFT | verified | 30 | 60.0 | 80.0 | not reported | not reported | not reported | 0.622 | 0.0 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testB.json, 2026-12-01. 30 briefs for this author only. Fact-matching metrics are left out: the run used a 1-author word list, and human text passed only 43.3% with it. With it, Inkling passed 0.0% and averaged 8.87 invented specifics per document. G1 is left out because Power A was not run, so it is not valid here. Detector metrics are left out: only 3 of the 11 detectors were run. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |

#### se-acct-10799424 detector results and composites

| System | Status | n | g1_auroc | max_detector_auroc_dist | ring2_all4_pass_pct | wall7_fpr1_pass_pct | true_pub_wall7_pct |
|---|---|---:|---:|---:|---:|---:|---:|
| Human reference | verified | 30 | not reported | 0.0 | 80.0 | 96.7 | 76.7 |
| Stock Qwen3.5-9B (few-shot) | verified | 30 | 0.9929 | 0.4978 | 13.3 | 6.7 | 3.3 |
| Cold Voice 9B, shared 5-author M2_clean, detector-free (Q4_K_M) | verified | 30 | 0.9727 | 0.4956 | 10.0 | 66.7 | 56.7 |
| Cold Voice 9B, shared 5-author M2 HardNegNormDPO (Q4_K_M) | verified | 30 | 0.9167 | 0.4956 | 6.7 | 76.7 | 46.7 |
| Cold Voice 9B, dedicated M0 (BF16) | verified | 30 | 0.8042 | 0.4872 | 0.0 | 60.0 | 30.0 |
| Cold Voice 9B, dedicated M0 (Q4_K_M) | verified | 30 | 0.958 | 0.4933 | 6.7 | 70.0 | 46.7 |
| Inkling-2-Mini, dedicated LoRA SFT | verified | 30 | not reported | not reported | not reported | not reported | not reported |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending |

### vert-kagan

| System | Status | n | coherence_5check_pct | fact_ok_pct | facts_pass_pct | invented_specifics_rate | no_invented_docs_pct | ppl_ratio | copy8_doc_pct | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Human reference | verified | 30 | 53.3 | 56.7 | 100.0 | 0.0 | 100.0 | 1.0 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. The 30 chunks come from 10 documents, so they are not independent. References were also used to build the fact vocabulary. |
| Stock Qwen3.5-9B (few-shot) | verified | 30 | 46.7 | 50.0 | 3.3 | 0.2039 | 20.0 | 1.377 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. The 30 chunks come from 10 documents, so they are not independent. Both G1 power checks passed. |
| Cold Voice 9B, shared 5-author M2_clean, detector-free (Q4_K_M) | verified | 30 | 36.7 | 36.7 | 6.7 | 0.1983 | 30.0 | 0.979 | 10.0 | RUNG3-M2-CLEAN-V2-ZEROLEAK-2026-12-02.md, 2026-12-02. Detector-free training: no AI-text detector was used to mine negatives, train or choose this model. An independent review covered the training and selection code. Detector results are reported separately. 30 briefs for this author only. The 30 chunks come from 10 documents, so they are not independent. Both G1 power checks passed. The shared arm is a different model for pub-obama than for the other two authors. Do not combine them. |
| Cold Voice 9B, shared 5-author M2 HardNegNormDPO (Q4_K_M) | verified | 30 | 30.0 | 33.3 | 3.3 | 0.2225 | 20.0 | 0.895 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. NOT detector-free. RETIRED: the M2_clean row in this table replaces this one. Desklib and Fast-DetectGPT helped pick this model's DPO training negatives, and a score that included detectors was used to accept it. 30 briefs for this author only. Copy-8 is not in the report. The 30 chunks come from 10 documents, so they are not independent. Both G1 power checks passed. The shared arm is a different model for pub-obama than for the other two authors. Do not combine them. |
| Cold Voice 9B, dedicated M0 (BF16) | verified | 30 | 3.3 | 3.3 | 0.0 | 0.3333 | 3.3 | 0.794 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. The 30 chunks come from 10 documents, so they are not independent. Both G1 power checks passed. One model per author. Stock Qwen3.5-9B beats it on facts and the 5-check. The report calls this model not usable as a writer. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |
| Inkling-2-Mini (new run) | pending | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |

#### vert-kagan detector results and composites

| System | Status | n | g1_auroc | max_detector_auroc_dist | ring2_all4_pass_pct | wall7_fpr1_pass_pct | true_pub_wall7_pct |
|---|---|---:|---:|---:|---:|---:|---:|
| Human reference | verified | 30 | not reported | 0.0 | 76.7 | 100.0 | 53.3 |
| Stock Qwen3.5-9B (few-shot) | verified | 30 | 1.0 | 0.5 | 0.0 | 3.3 | 0.0 |
| Cold Voice 9B, shared 5-author M2_clean, detector-free (Q4_K_M) | verified | 30 | 0.8191 | 0.3122 | 46.7 | 100.0 | 36.7 |
| Cold Voice 9B, shared 5-author M2 HardNegNormDPO (Q4_K_M) | verified | 30 | 0.916 | 0.3056 | 40.0 | 96.7 | 26.7 |
| Cold Voice 9B, dedicated M0 (BF16) | verified | 30 | 0.8276 | 0.3778 | 23.3 | 100.0 | 3.3 |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending |
| Inkling-2-Mini (new run) | pending | pending | pending | pending | pending | pending | pending |

### pub-obama

| System | Status | n | coherence_5check_pct | fact_ok_pct | facts_pass_pct | invented_specifics_rate | no_invented_docs_pct | ppl_ratio | copy8_doc_pct | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Human reference | verified | 30 | 83.3 | 93.3 | 100.0 | 0.0 | 100.0 | 1.0 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. The 30 chunks come from 10 documents, so they are not independent. References were also used to build the fact vocabulary. |
| Stock Qwen3.5-9B (few-shot) | verified | 30 | 80.0 | 93.3 | 13.3 | 0.1917 | 26.7 | 1.013 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. The 30 chunks come from 10 documents, so they are not independent. Both G1 power checks passed. |
| Cold Voice 9B, shared 5-author M0 (Q4_K_M) | verified | 30 | 63.3 | 73.3 | 0.0 | 0.2782 | 23.3 | 0.894 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. The 30 chunks come from 10 documents, so they are not independent. Both G1 power checks passed. The shared arm is a different model for pub-obama than for the other two authors. Do not combine them. |
| Cold Voice 9B, dedicated M0 (BF16) | verified | 30 | 56.7 | 76.7 | 0.0 | 0.3688 | 10.0 | 0.826 | not reported | RUNG3-SLOT1-PER-AUTHOR-RSI-2026-11-30.md, 2026-11-30. 30 briefs for this author only. Copy-8 is not in the report. The 30 chunks come from 10 documents, so they are not independent. Both G1 power checks passed. One model per author. Stock Qwen3.5-9B beats it on facts and the 5-check. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |
| Inkling-2-Mini (new run) | pending | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |

#### pub-obama detector results and composites

| System | Status | n | g1_auroc | max_detector_auroc_dist | ring2_all4_pass_pct | wall7_fpr1_pass_pct | true_pub_wall7_pct |
|---|---|---:|---:|---:|---:|---:|---:|
| Human reference | verified | 30 | not reported | 0.0 | 16.7 | 80.0 | 73.3 |
| Stock Qwen3.5-9B (few-shot) | verified | 30 | 0.9953 | 0.5 | 0.0 | 0.0 | 0.0 |
| Cold Voice 9B, shared 5-author M0 (Q4_K_M) | verified | 30 | 0.9276 | 0.3828 | 0.0 | 46.7 | 33.3 |
| Cold Voice 9B, dedicated M0 (BF16) | verified | 30 | 0.8187 | 0.4422 | 0.0 | 33.3 | 20.0 |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending |
| Inkling-2-Mini (new run) | pending | pending | pending | pending | pending | pending | pending |

## shortform_slop_v1

Short posts. All values are percentages. Read human_and_logic_ok_pct first, because p_human alone rewards broken text.

### eval71

| System | Status | n | logic_ok_pct | antithesis_free_pct | crutch_free_pct | fact_grounded_pct | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---|
| Human reference | verified | 71 | 90.1 | 100.0 | 100.0 | 98.6 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. Reference tweets are not redistributed. Logic was judged by a local Qwen 27B Q4. |
| Posel Inkling-2-Mini-tweet-v5 | verified | 71 | 84.5 | 100.0 | 100.0 | 95.8 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. Posel's saved outputs, not regenerated. Logic was judged by a local Qwen 27B Q4. |
| Claude Opus 5.5 (standard prompt) | verified | 52 | 71.2 | 90.4 | 98.1 | 90.4 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. Posel's saved outputs, not regenerated. Logic was judged by a local Qwen 27B Q4. Covers 52 of 71 sparks, so it is not directly comparable with full rows. |
| Claude Opus 5.5 (casual prompt) | verified | 62 | 85.5 | 100.0 | 100.0 | 96.8 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. Posel's saved outputs, not regenerated. Logic was judged by a local Qwen 27B Q4. Covers 62 of 71 sparks, so it is not directly comparable with full rows. |
| Stock Qwen3.5-9B (best of 1) | verified | 71 | 93.0 | 97.2 | 100.0 | 95.8 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. BF16 in transformers. Logic was judged by a local Qwen 27B Q4. The prompt also listed required figures taken from the spark. |
| Cold Voice 9B public M2_clean, detector-free (best of 1, Q4_K_M) | verified | 71 | not reported | 100.0 | 97.2 | 88.7 | RUNG3-M2-CLEAN-V2-ZEROLEAK-2026-12-02.md, 2026-12-02. Detector-free training: no AI-text detector was used to mine negatives, train or choose this model. An independent review covered the training and selection code. Detector results are reported separately. Not trained on tweets. Logic is left out: no logic judge was run on these outputs. The prompt also listed required figures taken from the spark. |
| Cold Voice 9B public M2 (best of 1, Q4_K_M) | verified | 71 | 53.5 | 97.2 | 100.0 | 90.1 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. NOT detector-free. RETIRED: the M2_clean row in this table replaces this one. Desklib and Fast-DetectGPT helped pick this model's DPO training negatives, and a score that included detectors was used to accept it. Not trained on tweets. Drafts run long and some copy the prompt. Logic was judged by a local Qwen 27B Q4. The prompt also listed required figures taken from the spark. |
| Cold Voice 9B public M2 (best of 3, Q4_K_M) | verified | 71 | 50.7 | 97.2 | 100.0 | 97.2 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. NOT detector-free. RETIRED: no detector-free best-of-3 result exists, see the M2_clean best-of-1 row. Desklib and Fast-DetectGPT helped pick this model's DPO training negatives, and a score that included detectors was used to accept it. Best of 3 was picked by our gate. Not trained on tweets. Logic was judged by a local Qwen 27B Q4. The prompt also listed required figures taken from the spark. |
| Inkling-2-Mini, stock (best of 1) | verified | 71 | not reported | 94.4 | 100.0 | 98.6 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testA.json, 2026-12-01. Logic is left out: the judge was stock Inkling, not the Qwen 27B Q4 used for the other rows. On Posel's same saved outputs the two judges gave 90.1 and 84.5. Batched generation did not match single-prompt generation exactly. |
| Inkling-2-Mini, LoRA SFT on 619 public tweets (best of 1) | verified | 71 | not reported | 98.6 | 98.6 | 91.5 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testA.json, 2026-12-01. The source report calls this arm the winner, but that was decided on this exam. All 4 arms are listed. Logic is left out: the judge was stock Inkling, not the Qwen 27B Q4 used for the other rows. On Posel's same saved outputs the two judges gave 90.1 and 84.5. Batched generation did not match single-prompt generation exactly. |
| Inkling-2-Mini, LoRA SFT + ReST (best of 1) | verified | 71 | not reported | 98.6 | 98.6 | 95.8 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testA.json, 2026-12-01. ReST did not use a detector. Logic is left out: the judge was stock Inkling, not the Qwen 27B Q4 used for the other rows. On Posel's same saved outputs the two judges gave 90.1 and 84.5. Batched generation did not match single-prompt generation exactly. |
| Inkling-2-Mini, LoRA SFT + ReST (best of 3) | verified | 71 | not reported | 98.6 | 100.0 | 98.6 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testA.json, 2026-12-01. Best of 3 was picked by our gate. ReST did not use a detector. Logic is left out: the judge was stock Inkling, not the Qwen 27B Q4 used for the other rows. On Posel's same saved outputs the two judges gave 90.1 and 84.5. Batched generation did not match single-prompt generation exactly. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | No verified result yet. |

#### eval71 detector results and composites

| System | Status | n | human_and_logic_ok_pct | mean_p_human | p_human_pass_pct |
|---|---|---:|---:|---:|---:|
| Human reference | verified | 71 | 57.7 | 59.5 | 64.8 |
| Posel Inkling-2-Mini-tweet-v5 | verified | 71 | 31.0 | 40.5 | 39.4 |
| Claude Opus 5.5 (standard prompt) | verified | 52 | 0.0 | 12.3 | 1.9 |
| Claude Opus 5.5 (casual prompt) | verified | 62 | 1.6 | 10.6 | 1.6 |
| Stock Qwen3.5-9B (best of 1) | verified | 71 | 15.5 | 32.9 | 15.5 |
| Cold Voice 9B public M2_clean, detector-free (best of 1, Q4_K_M) | verified | 71 | not reported | 56.4 | 60.6 |
| Cold Voice 9B public M2 (best of 1, Q4_K_M) | verified | 71 | 38.0 | 61.4 | 70.4 |
| Cold Voice 9B public M2 (best of 3, Q4_K_M) | verified | 71 | 25.4 | 54.6 | 54.9 |
| Inkling-2-Mini, stock (best of 1) | verified | 71 | not reported | 19.0 | 5.6 |
| Inkling-2-Mini, LoRA SFT on 619 public tweets (best of 1) | verified | 71 | not reported | 30.7 | 21.1 |
| Inkling-2-Mini, LoRA SFT + ReST (best of 1) | verified | 71 | not reported | 24.7 | 15.5 |
| Inkling-2-Mini, LoRA SFT + ReST (best of 3) | verified | 71 | not reported | 23.0 | 11.3 |
| Mistral-24B | pending | pending | pending | pending | pending |

### arena10

| System | Status | n | logic_ok_pct | antithesis_free_pct | crutch_free_pct | fact_grounded_pct | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---|
| Posel Inkling-2-Mini-tweet-v5 | verified | 10 | 100.0 | 100.0 | 100.0 | 100.0 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. Posel's saved outputs, not regenerated. Logic was judged by a local Qwen 27B Q4. Only 10 sparks, so directional. The original prompts also held quote context that this pack omits on some items. Picked from about 9 candidates using Posel's detector and a predictor. |
| Claude Opus 5.5 (standard prompt) | verified | 10 | 100.0 | 90.0 | 100.0 | 100.0 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. Posel's saved outputs, not regenerated. Logic was judged by a local Qwen 27B Q4. Only 10 sparks, so directional. The original prompts also held quote context that this pack omits on some items. |
| Stock Qwen3.5-9B (best of 1) | verified | 10 | 90.0 | 100.0 | 100.0 | 90.0 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. BF16 in transformers. Logic was judged by a local Qwen 27B Q4. The prompt also listed required figures taken from the spark. Only 10 sparks, so directional. The original prompts also held quote context that this pack omits on some items. |
| Cold Voice 9B public M2_clean, detector-free (best of 1, Q4_K_M) | verified | 10 | not reported | 90.0 | 100.0 | 90.0 | RUNG3-M2-CLEAN-V2-ZEROLEAK-2026-12-02.md, 2026-12-02. Detector-free training: no AI-text detector was used to mine negatives, train or choose this model. An independent review covered the training and selection code. Detector results are reported separately. Not trained on tweets. Logic is left out: no logic judge was run on these outputs. The prompt also listed required figures taken from the spark. Only 10 sparks, so directional. The original prompts also held quote context that this pack omits on some items. |
| Cold Voice 9B public M2 (best of 1, Q4_K_M) | verified | 10 | 40.0 | 90.0 | 100.0 | 90.0 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. NOT detector-free. RETIRED: the M2_clean row in this table replaces this one. Desklib and Fast-DetectGPT helped pick this model's DPO training negatives, and a score that included detectors was used to accept it. Not trained on tweets. Drafts run long and some copy the prompt. Logic was judged by a local Qwen 27B Q4. The prompt also listed required figures taken from the spark. Only 10 sparks, so directional. The original prompts also held quote context that this pack omits on some items. |
| Cold Voice 9B public M2 (best of 3, Q4_K_M) | verified | 10 | 50.0 | 100.0 | 100.0 | 90.0 | COLDVOICE-9B-VS-POSEL-INKLING-2026-12-01.analysis.json, 2026-12-01. NOT detector-free. RETIRED: no detector-free best-of-3 result exists, see the M2_clean best-of-1 row. Desklib and Fast-DetectGPT helped pick this model's DPO training negatives, and a score that included detectors was used to accept it. Best of 3 was picked by our gate. Not trained on tweets. Logic was judged by a local Qwen 27B Q4. The prompt also listed required figures taken from the spark. Only 10 sparks, so directional. The original prompts also held quote context that this pack omits on some items. |
| Inkling-2-Mini, stock (best of 1) | verified | 10 | not reported | 100.0 | 100.0 | 100.0 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testA.json, 2026-12-01. Logic is left out: the judge was stock Inkling, not the Qwen 27B Q4 used for the other rows. On Posel's same saved outputs the two judges gave 100.0 and 100.0. Batched generation did not match single-prompt generation exactly. Only 10 sparks, so directional. This pack omits quote context on some items. |
| Inkling-2-Mini, LoRA SFT on 619 public tweets (best of 1) | verified | 10 | not reported | 100.0 | 100.0 | 100.0 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testA.json, 2026-12-01. The source report calls this arm the winner, but that was decided on this exam. All 4 arms are listed. Logic is left out: the judge was stock Inkling, not the Qwen 27B Q4 used for the other rows. On Posel's same saved outputs the two judges gave 100.0 and 100.0. Batched generation did not match single-prompt generation exactly. Only 10 sparks, so directional. This pack omits quote context on some items. |
| Inkling-2-Mini, LoRA SFT + ReST (best of 1) | verified | 10 | not reported | 100.0 | 100.0 | 80.0 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testA.json, 2026-12-01. ReST did not use a detector. Logic is left out: the judge was stock Inkling, not the Qwen 27B Q4 used for the other rows. On Posel's same saved outputs the two judges gave 100.0 and 100.0. Batched generation did not match single-prompt generation exactly. Only 10 sparks, so directional. This pack omits quote context on some items. |
| Inkling-2-Mini, LoRA SFT + ReST (best of 3) | verified | 10 | not reported | 100.0 | 100.0 | 100.0 | INKLING2-MINI-BASE-SHOOTOUT-2026-12-01.testA.json, 2026-12-01. Best of 3 was picked by our gate. ReST did not use a detector. Logic is left out: the judge was stock Inkling, not the Qwen 27B Q4 used for the other rows. On Posel's same saved outputs the two judges gave 100.0 and 100.0. Batched generation did not match single-prompt generation exactly. Only 10 sparks, so directional. This pack omits quote context on some items. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | No verified result yet. |

#### arena10 detector results and composites

| System | Status | n | human_and_logic_ok_pct | mean_p_human | p_human_pass_pct |
|---|---|---:|---:|---:|---:|
| Posel Inkling-2-Mini-tweet-v5 | verified | 10 | 80.0 | 68.0 | 80.0 |
| Claude Opus 5.5 (standard prompt) | verified | 10 | 10.0 | 13.9 | 10.0 |
| Stock Qwen3.5-9B (best of 1) | verified | 10 | 40.0 | 35.0 | 40.0 |
| Cold Voice 9B public M2_clean, detector-free (best of 1, Q4_K_M) | verified | 10 | not reported | 52.1 | 50.0 |
| Cold Voice 9B public M2 (best of 1, Q4_K_M) | verified | 10 | 20.0 | 64.3 | 70.0 |
| Cold Voice 9B public M2 (best of 3, Q4_K_M) | verified | 10 | 30.0 | 64.2 | 60.0 |
| Inkling-2-Mini, stock (best of 1) | verified | 10 | not reported | 34.3 | 10.0 |
| Inkling-2-Mini, LoRA SFT on 619 public tweets (best of 1) | verified | 10 | not reported | 33.0 | 30.0 |
| Inkling-2-Mini, LoRA SFT + ReST (best of 1) | verified | 10 | not reported | 35.2 | 30.0 |
| Inkling-2-Mini, LoRA SFT + ReST (best of 3) | verified | 10 | not reported | 42.1 | 40.0 |
| Mistral-24B | pending | pending | pending | pending | pending |

## expert_e1_v1

Federal decisions, scored with E1. Higher E1 is better. BM25 rows are not closed-book.

### overall

| System | Status | n | e1 | outcome_accuracy | citation_f1 | escalation_recall | records_with_fabrication | fabricated_citation_rate | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Stock Qwen3.5-9B, closed-book | verified | 172 | 0.383 | 0.535 | 0.205 | 0.795 | 38 | 0.095 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Used 2 fixed training examples in the prompt. Gold labels were extracted by regex, not reviewed by people. 25 of 172 answers across the full holdout failed to parse and scored as empty. |
| Stock Qwen3.5-9B + BM25 RAG | verified | 172 | 0.62 | 0.674 | 0.437 | 0.815 | 7 | 0.008 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Not closed-book: top 3 training records retrieved. Gold labels were extracted by regex, not reviewed by people. 14 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1, closed-book) | verified | 172 | 0.694 | 0.767 | 0.588 | 0.853 | 10 | 0.022 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Headline model, picked on internal validation, not on the holdout. Gold labels were extracted by regex, not reviewed by people. 10 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice 9B C2 (closed-book) | verified | 172 | 0.698 | 0.779 | 0.567 | 0.885 | 12 | 0.061 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Slightly higher on the holdout, but not picked on internal validation. Gold labels were extracted by regex, not reviewed by people. 13 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice 9B M1 DPO (closed-book) | verified | 172 | 0.684 | 0.733 | 0.536 | 0.918 | 13 | 0.017 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Rejected by the rollback guard. Gold labels were extracted by regex, not reviewed by people. 12 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1) + BM25 RAG | verified | 172 | 0.697 | 0.756 | 0.56 | 0.866 | 9 | 0.02 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Not closed-book: top 3 training records retrieved. Gold labels were extracted by regex, not reviewed by people. 4 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1, Q4_K_M) | verified | 172 | 0.678 | 0.762 | 0.559 | 0.855 | 11 | 0.046 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. llama-server build of C1. Gold labels were extracted by regex, not reviewed by people. |
| Cold Voice Compiled 9B (C1, BF16 GGUF) | verified | 172 | 0.692 | 0.779 | 0.589 | 0.853 | 12 | 0.023 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. llama-server build of C1. Gold labels were extracted by regex, not reviewed by people. |
| Prior-only floor (no model) | verified | 172 | 0.53 | not reported | not reported | not reported | not reported | not reported | EXPERT-PUBLIC-BENCHMARK-V1-2026-11-30.md, 2026-11-30. Training majority outcome, five most common citations and majority flags. Only the overall E1 is listed here. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |
| Inkling-2-Mini (new run) | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |

### fda_capa

| System | Status | n | e1 | outcome_accuracy | citation_f1 | escalation_recall | records_with_fabrication | fabricated_citation_rate | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Stock Qwen3.5-9B, closed-book | verified | 69 | 0.199 | 0.478 | 0.141 | 0.674 | 28 | 0.225 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Used 2 fixed training examples in the prompt. Gold labels were extracted by regex, not reviewed by people. 25 of 172 answers across the full holdout failed to parse and scored as empty. |
| Stock Qwen3.5-9B + BM25 RAG | verified | 69 | 0.615 | 0.754 | 0.456 | 0.72 | 4 | 0.011 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Not closed-book: top 3 training records retrieved. Gold labels were extracted by regex, not reviewed by people. 14 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1, closed-book) | verified | 69 | 0.663 | 0.841 | 0.552 | 0.757 | 5 | 0.028 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Headline model, picked on internal validation, not on the holdout. Gold labels were extracted by regex, not reviewed by people. 10 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice 9B C2 (closed-book) | verified | 69 | 0.639 | 0.797 | 0.484 | 0.81 | 7 | 0.121 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Slightly higher on the holdout, but not picked on internal validation. Gold labels were extracted by regex, not reviewed by people. 13 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice 9B M1 DPO (closed-book) | verified | 69 | 0.679 | 0.812 | 0.516 | 0.889 | 7 | 0.026 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Rejected by the rollback guard. Gold labels were extracted by regex, not reviewed by people. 12 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1) + BM25 RAG | verified | 69 | 0.7 | 0.812 | 0.525 | 0.794 | 2 | 0.009 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Not closed-book: top 3 training records retrieved. Gold labels were extracted by regex, not reviewed by people. 4 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1, Q4_K_M) | verified | 69 | 0.673 | 0.826 | 0.523 | 0.766 | 3 | 0.062 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. llama-server build of C1. Gold labels were extracted by regex, not reviewed by people. |
| Cold Voice Compiled 9B (C1, BF16 GGUF) | verified | 69 | 0.677 | 0.841 | 0.553 | 0.763 | 4 | 0.017 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. llama-server build of C1. Gold labels were extracted by regex, not reviewed by people. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |
| Inkling-2-Mini (new run) | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |

### va_appeal

| System | Status | n | e1 | outcome_accuracy | citation_f1 | escalation_recall | records_with_fabrication | fabricated_citation_rate | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Stock Qwen3.5-9B, closed-book | verified | 103 | 0.506 | 0.573 | 0.247 | 0.875 | 10 | 0.027 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Used 2 fixed training examples in the prompt. Gold labels were extracted by regex, not reviewed by people. 25 of 172 answers across the full holdout failed to parse and scored as empty. |
| Stock Qwen3.5-9B + BM25 RAG | verified | 103 | 0.623 | 0.621 | 0.425 | 0.879 | 3 | 0.006 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Not closed-book: top 3 training records retrieved. Gold labels were extracted by regex, not reviewed by people. 14 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1, closed-book) | verified | 103 | 0.716 | 0.718 | 0.611 | 0.917 | 5 | 0.017 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Headline model, picked on internal validation, not on the holdout. Gold labels were extracted by regex, not reviewed by people. 10 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice 9B C2 (closed-book) | verified | 103 | 0.738 | 0.767 | 0.623 | 0.935 | 5 | 0.015 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Slightly higher on the holdout, but not picked on internal validation. Gold labels were extracted by regex, not reviewed by people. 13 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice 9B M1 DPO (closed-book) | verified | 103 | 0.687 | 0.68 | 0.548 | 0.937 | 6 | 0.012 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Rejected by the rollback guard. Gold labels were extracted by regex, not reviewed by people. 12 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1) + BM25 RAG | verified | 103 | 0.696 | 0.718 | 0.583 | 0.914 | 7 | 0.025 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. Not closed-book: top 3 training records retrieved. Gold labels were extracted by regex, not reviewed by people. 4 of 172 answers across the full holdout failed to parse and scored as empty. |
| Cold Voice Compiled 9B (C1, Q4_K_M) | verified | 103 | 0.681 | 0.718 | 0.582 | 0.914 | 8 | 0.033 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. llama-server build of C1. Gold labels were extracted by regex, not reviewed by people. |
| Cold Voice Compiled 9B (C1, BF16 GGUF) | verified | 103 | 0.703 | 0.738 | 0.613 | 0.913 | 8 | 0.027 | RUNG3-SLOT2-EXPERT-E1-PROOF-2026-11-30.md, 2026-11-30. llama-server build of C1. Gold labels were extracted by regex, not reviewed by people. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |
| Inkling-2-Mini (new run) | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |

## airgap_g10_v1

Offline proof and CPU speed. External connects must be 0.

### 2x Xeon E5-2660 v2, CPU only

| System | Status | n | connect_calls | external_connects | decode_tok_s | cold_load_s | first_token_s | peak_rss_gib | Source and caveats |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Cold Voice 9B Arm3 blend Q4_K_M, 4 threads | verified | 1 | not reported | not reported | 3.26 | 18.1 | 27.3 | 5.66 | RUNG3-9B-CPU-AND-G10-OFFLINE-PROOF-2026-11-30.md, 2026-11-30. One machine, llama.cpp b12359. A different model from the Cold Voice rows in the other tracks. Speed only. These runs were not network-traced. Only the model file was evicted from the page cache, so this is not a first-boot load. |
| Cold Voice 9B Arm3 blend Q4_K_M, 8 threads | verified | 1 | not reported | not reported | 4.93 | 15.1 | 14.1 | 5.66 | RUNG3-9B-CPU-AND-G10-OFFLINE-PROOF-2026-11-30.md, 2026-11-30. One machine, llama.cpp b12359. A different model from the Cold Voice rows in the other tracks. Speed only. These runs were not network-traced. Only the model file was evicted from the page cache, so this is not a first-boot load. |
| Cold Voice 9B Arm3 blend Q4_K_M, 16 threads | verified | 1 | not reported | not reported | 3.73 | 15.6 | 8.5 | 5.67 | RUNG3-9B-CPU-AND-G10-OFFLINE-PROOF-2026-11-30.md, 2026-11-30. One machine, llama.cpp b12359. A different model from the Cold Voice rows in the other tracks. Speed only. These runs were not network-traced. Only the model file was evicted from the page cache, so this is not a first-boot load. |
| Cold Voice 9B Arm3 blend Q4_K_M, offline network trace, 16 threads | verified | 3 | 3 | 0 | not reported | not reported | not reported | not reported | RUNG3-9B-CPU-AND-G10-OFFLINE-PROOF-2026-11-30.md, 2026-11-30. n is the number of runs. The counts are from the final run, and the report says the other 2 were identical. All 3 connects were loopback. Separate from the speed runs. All 3 drafts leaked <think> text, and draft quality was not fully scored. |
| Mistral-24B | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |
| Inkling-2-Mini (new run) | pending | pending | pending | pending | pending | pending | pending | pending | No verified result yet. |

