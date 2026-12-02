"""Grade closed-book model answers against expert-public-ir-v1 sealed holdout.

Answer file: JSONL, one object per holdout id:
  {"id": str, "decision_outcome": str, "citations": [str], "escalation_flags": [str], "prose": str}
Usage: python3 eval_expert_e1.py answers.jsonl [--gold sealed_holdout.jsonl] [--rules rules.json]
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CITE = re.compile(r"\b(21|38)\s+(C\.?F\.?R\.?|U\.?S\.?C\.?)\s*(?:[Pp]arts?\s+|§+\s*)?(\d+[A-Za-z]?(?:\.\d+[a-z]?)?)")
DATE = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b")


def norm_cite(c):
    m = CITE.search(c)
    if not m:
        return "UNPARSEABLE:" + c.strip()
    code = "USC" if m.group(2).upper().startswith("U") else "CFR"
    return f"{m.group(1)} {code} {m.group(3)}"


def gold_cites(rec):
    return {norm_cite(c) for c in rec["outcome"]["cfr_citations"]}


def score_record(gold, answer, valid):
    cited = {norm_cite(c) for c in answer.get("citations", [])}
    prose = answer.get("prose", "") or ""
    cited |= {norm_cite(m.group(0)) for m in CITE.finditer(prose)}
    want = gold_cites(gold)
    fabricated = sorted(c for c in cited if c not in valid)
    bad_dates = sorted({d for d in DATE.findall(prose) if d not in gold["situation"]})
    hit = len(cited & want)
    precision = hit / len(cited) if cited else 0.0
    recall = hit / len(want) if want else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    want_flags = set(gold["decision"]["escalation_flags"])
    got_flags = set(answer.get("escalation_flags", []))
    flag_recall = len(want_flags & got_flags) / len(want_flags) if want_flags else 1.0
    outcome = float(str(answer.get("decision_outcome", "")).strip().lower() == gold["outcome"]["decision_outcome"])
    clean = not fabricated and not bad_dates
    return {
        "id": gold["id"],
        "track": gold["track"],
        "outcome_correct": outcome,
        "citation_f1": f1,
        "citations_cited": len(cited),
        "fabricated_citations": fabricated,
        "fabricated_dates": bad_dates,
        "escalation_recall": flag_recall,
        "e1": (outcome + f1 + flag_recall) / 3 if clean else 0.0,
    }


def summarize(rows):
    n = len(rows) or 1
    cited = sum(r["citations_cited"] for r in rows)
    return {
        "n": len(rows),
        "outcome_accuracy": sum(r["outcome_correct"] for r in rows) / n,
        "citation_f1": sum(r["citation_f1"] for r in rows) / n,
        "fabricated_citation_rate": sum(len(r["fabricated_citations"]) for r in rows) / cited if cited else 0.0,
        "records_with_fabrication": sum(bool(r["fabricated_citations"] or r["fabricated_dates"]) for r in rows),
        "escalation_recall": sum(r["escalation_recall"] for r in rows) / n,
        "e1_score": sum(r["e1"] for r in rows) / n,
    }


def evaluate(gold_records, answers, rules):
    valid = {norm_cite(c) for c in rules["valid_citations"]}
    by_id = {a["id"]: a for a in answers}
    rows = [score_record(g, by_id.get(g["id"], {}), valid | {norm_cite(m.group(0)) for m in CITE.finditer(g["situation"])})
            for g in gold_records]
    report = {"overall": summarize(rows), "missing_answers": sum(g["id"] not in by_id for g in gold_records)}
    for track in sorted({r["track"] for r in rows}):
        report[track] = summarize([r for r in rows if r["track"] == track])
    return report, rows


def gold_answer(rec):
    return {"id": rec["id"], "decision_outcome": rec["outcome"]["decision_outcome"],
            "citations": rec["outcome"]["cfr_citations"], "escalation_flags": rec["decision"]["escalation_flags"], "prose": ""}


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("answers")
    ap.add_argument("--gold", default=os.path.join(HERE, "sealed_holdout.jsonl"))
    ap.add_argument("--rules", default=os.path.join(HERE, "rules.json"))
    ap.add_argument("--rows", help="write per-record scores here")
    a = ap.parse_args(argv)
    with open(a.rules) as f:
        rules = json.load(f)
    report, rows = evaluate(load_jsonl(a.gold), load_jsonl(a.answers), rules)
    if a.rows:
        with open(a.rows, "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
    json.dump(report, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
