# How scoring works

The same input files always give the same report. The scorer runs no models. You supply the detector, perplexity, coherence and judge results, and it checks their format but cannot tell whether they are true. Publish the raw files with your results.

**Detectors are for the final exam only.** Never use them to train, tune or choose outputs.

**Some Cold Voice rows broke this rule:**

- **M2:** Desklib and Fast-DetectGPT helped pick the DPO training negatives. M2 was accepted partly on J, a score made from G1 and three detectors: Desklib, RADAR and Fast-DetectGPT. All three are also in the Track 1 exam. The M2 rows have `detector_free_training: false` and `superseded_by_m2_clean: true`. They are retired and stay listed only for the record. Do not describe M2 as detector-free.
- **M2_clean:** the clean rerun that replaces M2. No AI-text detector was loaded to mine negatives, train or choose the model, and the choice was recorded before the reported detector exam. Its rows have `detector_free_training: true`.
- **M0 in Track 1:** these models did not train on detectors. But J was one of the checks used to choose them over later versions, so their selection was not detector-free.

## Track 1: `voice_public_v1`

There are 30 held-out briefs per author. No held-out document appears in that author's own training set. The Obama and Kagan sets each have 30 chunks from 10 documents, so their items are not independent.

- **Facts:** the scorer looks for numbers and names in each output. Anything missing from the brief counts as invented. To pass, an output must invent nothing and include every required item. These are text-matching rules, so they can be wrong. The word list they use includes words from the human references.
- **Copy-8:** flags an output that shares 8 words in a row with that author's training text, ignoring case. The hashes are 64-bit, so a false match is possible but very unlikely.
- **Coherence (`coherence_5check`):** you supply pass or fail for five checks together: perplexity range, following the prompt, coherence, script purity and factual grounding. The code behind the leaderboard's values is not included. Other implementations are not directly comparable.
- **`fact_ok`:** the factual-grounding check, which you also supply. It is separate from `facts_pass`.
- **G1:** a classifier tries to tell the model's text from the author's. It averages a word-and-character model with an e5-large-v2 model, using 5 grouped folds and 5 seeds. An AUROC of 0.5 is best.
  - Power A compares stock output with human text and must be at least 0.90.
  - Power B compares halves of the human text and must be at most 0.60.
  - G1 is valid only if both pass.
  - The reports used 30 texts per side. This pack has 25 for Obama, so new Obama results are not directly comparable.
- **Detectors:** there are 11 in two groups.
  - **Ring-2** has 4 detectors with fixed cutoffs. An output must pass all 4. They are not calibrated to a 1% false positive rate (FPR).
  - **Wall v2** has 7 detectors, each set to at most 1% FPR on 734 human documents. Each got 7 wrong (0.95%). That rate is per detector, so the chance that at least one of the 7 flags a human text can be higher.
  - There is no pass rate for all 11 at 1% FPR. `max_detector_auroc_dist` covers all 11 and shows how far the worst one is from 0.5.
  - `true_pub_wall7_pct` requires both the five checks and all 7 Wall detectors to pass.
  - The RADAR model in ring-2 is for non-commercial use only, according to its model card. Check every detector's licence yourself.
  - The georgedrayson detector is close to its maximum score. Treat it as diagnostic only.

## Track 2: `shortform_slop_v1`

- **Gate (optional):** the gate code is not included. If you pass `--posel-dir`, Posel's unchanged `voice_gate_v5` runs on the output and `Spark: <spark>`. The scorer runs the three files only if they match the SHA-256 values in `coldvoice_bench/shortform.py`. Those are the files behind the leaderboard's gate results. Without `--posel-dir`, the four gate metrics are `null`. A crutch is any `copywriter:` or `ai_crutch:` violation, matching Posel's own code. `gate_clean_pct` is the share of outputs with a full gate score.
- **Detector exam:** `p_human` is 0.40 ModernBERT + 0.35 DeBERTa + 0.25 RoBERTa, with a maximum length of 256 tokens. These are the three Posel v5 tweet detectors. An output passes at 0.5 or higher.
- **Logic:** both `makes_sense` and `faithful` must be true. The main metric is `human_and_logic_ok_pct`, because `p_human` alone can reward broken text.

Run the judge at temperature 0 with this system prompt:

```text
You are a strict editor checking whether a draft X post makes complete logical sense and accurately reflects the author's intended point from the input spark. Reject ANY tweet with non-sequiturs, broken cause-and-effect, contradictions, dropped key contrast (e.g. 'wonder why employees are using AI' instead of 'debating security'), or garbled phrasing. Return ONLY strict JSON: {"makes_sense": true/false, "faithful": true/false}.
```

And this user message:

```text
Input:
{spark_prompt}

Draft:
{draft}

Return JSON.
```

**Limits**

- Leaderboard logic scores come from a local Qwen 27B Q4 judge. A different judge can give different results. The new Inkling-2-Mini runs used a stock Inkling judge, so their logic metrics are `null`.
- Three arena items leave out quoted text whose source is unknown (`quote_context_omitted: true`). The leaderboard used the full prompts, so new arena results are not exactly comparable. Ten sparks can only show a direction.
- The reference tweets and saved outputs are not included.

## Per-author shape check

The fitter records median and quantile bands from training documents for each author and format. It normalizes line endings and splits paragraphs at blank lines. The hard checks use character count, number of gaps between paragraphs and mean paragraph length. They pass at or between the 5th and 95th percentiles. Word count and whitespace fraction produce soft violations. Single line breaks contribute to the character and whitespace counts.

The length ratio divides the draft's character count by the profile's median character count. The closeness score is one divided by one plus the mean absolute deviation from the five feature medians, with each deviation scaled to half its 10th-to-90th percentile span and a minimum spread. A score of 1 means all five features match their medians.

Profiles need at least five non-empty training documents. Similar formats or authors can have overlapping bands, and a small sample can give unstable bands. The result measures structural cadence only. It supplies no evidence of who wrote the draft.

## Track 3: `expert_e1_v1`

The 172 held-out cases are strictly newer than the training cases. `eval_expert_e1.py` is an unchanged copy of the grader. For each case, E1 is the average of three scores: correct outcome, citation F1 and escalation-flag recall. E1 is 0 if the answer has a made-up citation or a date in the prose that is not in the case.

**Limits**

- The correct answers were extracted with text rules, not reviewed by people.
- A real citation counts as made up if it is in neither `rules.json` nor the case.
- Some training answers include page-header text.
- Report retrieval (RAG) separately from closed-book results.

This is a benchmark, not legal, medical or regulatory advice.

## Track 4: `airgap_g10_v1`

Run the model with no outside network and trace every process. We have not tested this example:

```sh
unshare -rn sh -c 'ip link set lo up && strace -f -e trace=network -o trace.txt YOUR_COMMAND'
```

- **Network check:** it passes if no `connect`, `sendto`, `sendmsg` or `sendmmsg` call uses a non-loopback address. A `connect` call the scorer cannot read counts as external. A log with no socket, bind, listen or connect calls is rejected.
- **What it cannot show:** the scorer cannot tell whether a log is complete or came from your model. It does not check `io_uring`, or data sent on sockets that were already open. Use an isolated network as well.
- **Speed:** record cold load time, peak memory and decode speed for each thread count. Name the hardware, model file, quantisation and runtime, and say how you cleared the cache. There is no pass mark for speed.
- **Leaderboard:** decode speed comes from `llama-bench` (`tg128`), not from the server. The speed runs and the traced run were separate.

## Leaderboard

Rows were generated from the source reports. Rows from different checkpoints, sample sizes or prompts may not be comparable, so read their caveats. One Cold Voice short-form model is left out because its training data cannot be released, so others cannot reproduce it.
