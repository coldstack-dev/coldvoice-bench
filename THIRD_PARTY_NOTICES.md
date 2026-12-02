# Third-party notices

## Posel tweet v5

- The optional Track 2 gate, `voice_gate_v{3,4,5}.py`, is **not included**. You can download it from the model repository [poseljacob/Inkling-2-Mini-tweet-v5](https://huggingface.co/poseljacob/Inkling-2-Mini-tweet-v5), revision `78606e00a439956d47d68b356dc48cc2f5f215b0`.
- The 81 sparks in `data/shortform_slop_v1/inputs.jsonl` come from the dataset repository [poseljacob/tweet-human-vs-ai-v5](https://huggingface.co/datasets/poseljacob/tweet-human-vs-ai-v5), revision `e31c49de50777fc188d217996922206bbc128463`. Each row names its source file and row. The ids are ours, and 3 arena rows leave out quoted text.
- The logic-check prompt in `METHODOLOGY.md` comes from the same model repository.

Both repositories list their licence as MIT in their Hugging Face metadata. We found no LICENSE file in either one. Check the licence yourself before you download or use the gate.

The Track 2 detector exam uses `human_detector_v5` from the same model repository. Credit for the detector, the sparks, the gate and the saved outputs we scored goes to Jacob Posel (`poseljacob`). His saved outputs and reference tweets are not included.

## Models used but not included

No detector or model weights are included. We checked these licences on the Hugging Face model pages on 2026-12-01. Check them again before you download anything.

| Model | Used for | Licence listed |
|---|---|---|
| `Qwen/Qwen3.5-9B` | Evaluated; base of the Cold Voice rows | Apache-2.0 |
| `thinkingmachines/Inkling-2-Mini` | Evaluated | Apache-2.0 |
| `poseljacob/Inkling-2-Mini-tweet-v5` and `human_detector_v5` | Evaluated; Track 2 detector exam | MIT |
| Claude Opus 5.5 | Evaluated, using Posel's saved outputs | Commercial API, no weights |
| `desklib/ai-text-detector-v1.01` | Track 1 ring-2 | MIT |
| `EleutherAI/gpt-neo-2.7B` (Fast-DetectGPT) | Track 1 ring-2 | MIT |
| `tiiuae/falcon-7b` and `falcon-7b-instruct` (Binoculars) | Track 1 ring-2 | Apache-2.0 |
| `TrustSafeAI/RADAR-Vicuna-7B` | Track 1 ring-2 | **Non-commercial only.** The model card says the licence is inherited from Vicuna-7B-v1.1. The page metadata lists no licence. |
| `rasbt/ai-text-detector-modernbert` | Track 1 Wall v2 | Apache-2.0 |
| `GeorgeDrayson/modernbert-ai-detection-raid-mage` | Track 1 Wall v2 | Apache-2.0 |
| `AICodexLab/answerdotai-ModernBERT-base-ai-detector` | Track 1 Wall v2 | Apache-2.0 |
| `wasitaigeneratedcom/tropa-mini-ai-text-detector` | Track 1 Wall v2 | Apache-2.0, with a NOTICE file |
| `fakespot-ai/roberta-base-ai-text-detection-v1` | Track 1 Wall v2 | Apache-2.0 |
| `MayZhou/e5-small-lora-ai-generated-detector` | Track 1 Wall v2 | MIT |
| `EleutherAI/gpt-neo-125m` | Track 1 Wall v2 | MIT |
| `intfloat/e5-large-v2` | G1 | MIT |

A leaderboard row is a test result. It is not a recommendation or a licence to use the model.
