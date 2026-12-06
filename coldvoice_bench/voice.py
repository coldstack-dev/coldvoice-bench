import json
import statistics
from pathlib import Path

from .common import (
    DATA,
    BenchError,
    external_scores,
    is_number,
    load_jsonl,
    output_texts,
    pct,
)
from .facts import copies_training_text, specifics_score

TRACK = DATA / "voice_public_v1"
FIELDS = {"coherence_5check": bool, "fact_ok": bool, "ppl": float}


def detector_spec():
    return json.loads((TRACK / "detectors.json").read_text(encoding="utf-8"))["detectors"]


def flagged(spec, score):
    return score <= spec["threshold"] if spec["ai_if"] == "<=" else score > spec["threshold"]


def auroc(negative, positive):
    wins = sum((p > n) + 0.5 * (p == n) for p in positive for n in negative)
    return wins / (len(positive) * len(negative))


def check_detectors(rows, spec):
    for row in (rows or {}).values():
        got = row.get("detectors")
        if not isinstance(got, dict) or set(got) != set(spec) or not all(is_number(v) for v in got.values()):
            raise BenchError(f"scores: {row['id']}: detectors must hold a finite score for exactly these: {sorted(spec)}")


def check_g1(g1, authors):
    if g1 is None:
        return
    if set(g1) != set(authors):
        raise BenchError(f"g1: expected authors {sorted(authors)}")
    for author, row in g1.items():
        for field in ("auroc", "power_a", "power_b", "n_per_side"):
            if not isinstance(row, dict) or not is_number(row.get(field)):
                raise BenchError(f"g1: {author}: {field} must be a number")


def g1_summary(row):
    a_ok, b_ok = row["power_a"] >= 0.90, row["power_b"] <= 0.60
    return {"auroc": row["auroc"], "dist": round(abs(row["auroc"] - 0.5), 4), "n_per_side": row["n_per_side"],
            "power_a_pass": a_ok, "power_b_pass": b_ok, "valid": a_ok and b_ok}


def score(outputs, scores=None, human_scores=None, g1=None):
    inputs = {r["id"]: r for r in load_jsonl(TRACK / "inputs.jsonl")}
    texts = output_texts(outputs, inputs)
    answered = [i for i in inputs if texts[i].strip()]
    ext = external_scores(scores, answered, inputs, FIELDS)
    human = external_scores(human_scores, inputs, inputs, FIELDS)
    spec = detector_spec()
    check_detectors(ext, spec)
    check_detectors(human, spec)
    g1_data = json.loads(Path(g1).read_text(encoding="utf-8")) if g1 else None
    authors = list(dict.fromkeys(r["author"] for r in inputs.values()))
    check_g1(g1_data, authors)

    report = {"track": "voice_public_v1", "n": len(inputs), "missing": len(inputs) - len(answered), "by_author": {}}
    for author in authors:
        ids = [i for i, r in inputs.items() if r["author"] == author]
        live = [i for i in ids if texts[i].strip()]
        facts = {i: specifics_score(texts[i], inputs[i]["brief"], inputs[i]["required"]) for i in live}
        total = sum(f["n_specifics"] for f in facts.values())
        entry = {
            "n": len(ids),
            "missing": len(ids) - len(live),
            "facts_pass_pct": pct([i in facts and facts[i]["facts_pass"] for i in ids]),
            "no_invented_docs_pct": pct([i in facts and not facts[i]["invented"] for i in ids]),
            "invented_specifics_rate": round(sum(len(f["invented"]) for f in facts.values()) / total, 4) if total else None,
            "copy8_doc_pct": pct([copies_training_text(texts[i], author) for i in live]) if live else None,
            "coherence_5check_pct": None, "fact_ok_pct": None, "ppl_ratio": None,
            "ring2_all4_pass_pct": None, "wall7_fpr1_pass_pct": None,
            "true_pub_wall7_pct": None, "max_detector_auroc_dist": None,
            "g1": g1_summary(g1_data[author]) if g1_data is not None else None,
        }
        if ext is not None:
            def clean(i, group, *, facts=facts):
                return i in facts and not any(
                    flagged(s, ext[i]["detectors"][d]) for d, s in spec.items() if s["group"] == group)

            entry["coherence_5check_pct"] = pct([i in facts and ext[i]["coherence_5check"] for i in ids])
            entry["fact_ok_pct"] = pct([i in facts and ext[i]["fact_ok"] for i in ids])
            entry["ring2_all4_pass_pct"] = pct([clean(i, "ring2") for i in ids])
            entry["wall7_fpr1_pass_pct"] = pct([clean(i, "wall7") for i in ids])
            entry["true_pub_wall7_pct"] = pct([clean(i, "wall7") and ext[i]["coherence_5check"] for i in ids])
        if ext is not None and human is not None and live:
            human_ppl = statistics.median(human[i]["ppl"] for i in ids)
            if human_ppl <= 0:
                raise BenchError("scores: human median ppl must be positive")
            entry["ppl_ratio"] = round(statistics.median(ext[i]["ppl"] for i in live) / human_ppl, 3)
            entry["max_detector_auroc_dist"] = round(max(
                abs(auroc([human[i]["detectors"][d] for i in ids], [ext[i]["detectors"][d] for i in live]) - 0.5)
                for d in spec), 4)
        report["by_author"][author] = entry
    report["not_supplied"] = [name for name, value in
                              (("scores", ext), ("human_scores", human), ("g1", g1_data)) if value is None]
    return report
