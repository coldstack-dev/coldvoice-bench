"""Open-weights local sliding-window AI-detector evaluation panel (optional `[detectors]` extra).

Uses strictly public HuggingFace open detectors with explicit head semantics (2-logit softmax vs
1-logit sigmoid, explicit human vs AI polarity) — NEVER used as training rewards (evaluation ONLY!).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from .fact_lock import aggregate_window_votes, sliding_windows


@dataclass(frozen=True)
class DetectorSpec:
    id: str
    repo: str
    head: str          # "softmax_2" or "sigmoid_1"
    human_index: int   # for softmax_2: class index representing HUMAN; ignored for sigmoid_1
    sigmoid_is_ai: bool  # for sigmoid_1: True if sigmoid(logit) == P(AI), False if P(Human)
    max_len: int = 512
    license: str = "Apache-2.0"


# Standard AutoModelForSequenceClassification 2-class / 1-logit open detectors with explicit polarity!
OPEN_DETECTOR_SPECS: list[DetectorSpec] = [
    DetectorSpec(
        id="modernbert_raid_8k",
        repo="andreas122001/modernbert-ai-detection",
        head="softmax_2",
        human_index=0,
        sigmoid_is_ai=False,
        max_len=1024,
        license="Apache-2.0",
    ),
    DetectorSpec(
        id="roberta_openai_det",
        repo="openai-community/roberta-large-openai-detector",
        head="softmax_2",
        human_index=1,
        sigmoid_is_ai=False,
        max_len=512,
        license="MIT",
    ),
]


def logits_to_p_human(logits_row: list[float], spec: DetectorSpec) -> float:
    """Convert raw classifier logits to calibrated P(Human) respecting explicit head type & polarity."""
    if spec.head == "sigmoid_1":
        if len(logits_row) != 1:
            raise ValueError(f"{spec.id}: expected 1 logit for sigmoid_1, got {len(logits_row)}")
        z = max(-40.0, min(40.0, float(logits_row[0])))
        p = 1.0 / (1.0 + math.exp(-z))
        return round(1.0 - p if spec.sigmoid_is_ai else p, 4)
    if spec.head == "softmax_2":
        if len(logits_row) < 2:
            raise ValueError(f"{spec.id}: expected >=2 logits for softmax_2, got {len(logits_row)}")
        m = max(logits_row)
        exps = [math.exp(float(x) - m) for x in logits_row]
        probs = [e / sum(exps) for e in exps]
        return round(probs[spec.human_index], 4)
    raise ValueError(f"Unknown head type: {spec.head}")


def score_texts_with_open_panel(
    texts: list[str],
    *,
    specs: list[DetectorSpec] | None = None,
    windowed: bool = True,
    device: str = "auto",
) -> list[dict[str, Any]]:
    """Score texts across open HuggingFace detectors with optional 150w sliding-window `WIN_PASS`."""
    try:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
    except ImportError as exc:
        raise RuntimeError(
            "Open detector dependencies missing. Install with: pip install 'coldvoice-bench[detectors]'"
        ) from exc

    active_specs = specs or OPEN_DETECTOR_SPECS
    dev = "cuda" if (device == "auto" and torch.cuda.is_available()) else ("cpu" if device == "auto" else device)
    per_doc_scores: list[dict[str, float]] = [{} for _ in texts]
    per_doc_windows: list[list[dict[str, float]]] = [
        [{} for _ in sliding_windows(t)] if windowed else [] for t in texts
    ]

    def _score_batch(items: list[str], *, tok: Any, mdl: Any, spec: DetectorSpec) -> list[float]:
        out_p: list[float] = []
        with torch.no_grad():
            for st in range(0, len(items), 16):
                batch = tok(
                    items[st : st + 16],
                    return_tensors="pt",
                    truncation=True,
                    padding=True,
                    max_length=spec.max_len,
                ).to(dev)
                logits = mdl(**batch).logits.float().cpu().tolist()
                out_p.extend(logits_to_p_human(row, spec) for row in logits)
        return out_p

    for spec in active_specs:
        tok = AutoTokenizer.from_pretrained(spec.repo)
        mdl = AutoModelForSequenceClassification.from_pretrained(spec.repo).to(dev).eval()

        for i, p in enumerate(_score_batch(texts, tok=tok, mdl=mdl, spec=spec)):
            per_doc_scores[i][spec.id] = p

        if windowed:
            flat_w: list[str] = []
            owners: list[tuple[int, int]] = []
            for di, t in enumerate(texts):
                for wi, wtxt in enumerate(sliding_windows(t)):
                    flat_w.append(wtxt)
                    owners.append((di, wi))
            if flat_w:
                for (di, wi), p in zip(owners, _score_batch(flat_w, tok=tok, mdl=mdl, spec=spec), strict=True):
                    per_doc_windows[di][wi][spec.id] = p

        del mdl
        if dev == "cuda":
            torch.cuda.empty_cache()

    results = []
    for i in range(len(texts)):
        entry: dict[str, Any] = {"scores": per_doc_scores[i]}
        if windowed:
            entry["windowed"] = aggregate_window_votes(per_doc_windows[i])
        results.append(entry)
    return results
