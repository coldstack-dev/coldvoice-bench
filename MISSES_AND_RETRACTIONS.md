# Misses and retractions

## One reader chose the human draft on nine of ten briefs

The project owner read four unlabeled drafts for each of ten sealed briefs across five authors. The human reference won nine times. M2_clean won once. Neither DPO JOINT Bo16 nor the stock few-shot 9B model received a first choice.

The missed distinction was what the brief meant. A draft could reuse all the requested terms and stitch them into sentences that made no sense together. Word coverage rewarded their presence, and the fabrication check could find zero new specifics even when the draft got the relationships wrong. This was one reader's judgment on ten items.

## Plain-English posts split 4–3–3

For each of ten X-post prompts, one reader chose among three unlabeled model drafts. DPO JOINT Bo16 received four first choices, M2 JOINT Bo16 received three, and M2_clean received three. The two JOINT arms together accounted for seven picks against the baseline's three. Two of the three choices on every prompt came from JOINT arms, so 7–3 is a pooled count from a three-way ballot. The reader still found some phrasing stiff.

## Failed experiments

| Experiment | What happened |
|---|---|
| Qwen3.8-27B instruct-only | Best-of-four passed the sealed composite on 60/150 briefs (40.0%). The earlier 9B best-of-four passed on 71/150 (47.3%). The larger model missed the promotion threshold. |
| M2_ground with the V25 quote guard | The guard flagged 98.3% of human Kagan training targets and 92.9% of human Scalia targets. These are percentages flagged by any guard rule, including quotation and entity checks. A quote flag alone did not establish invention. |
| Adapter rank 64 | Raising the rank from 32 to 64 gave no gain in the best-of-eight development comparison. Coverage held at 0.807 and fabrications per document rose from 0.181 to 0.193. |

## Composite claim withdrawn

We retract the claim that DPO JOINT Bo16 beat a human writing ceiling. Its 77.3% on the blended five-check and Wall-7 rule exceeded the human references' 68.7%. Human prose can fail fixed fact and wording checks. On Wall-7 alone the model passed 84.0% against 94.7% for humans, and it received zero first choices in the four-way blind reading. We report grounding, detector results, checklist compliance and reader preferences separately. [Sealed exam and Posel results](README.md#sealed-writing-exam-december-23-2026)
