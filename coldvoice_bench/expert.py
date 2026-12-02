import json
import sys

from .common import DATA, BenchError, index_rows, load_jsonl

TRACK = DATA / "expert_e1_v1"
sys.path.insert(0, str(TRACK))
import eval_expert_e1  # noqa: E402


def check_answer(row):
    for field in ("decision_outcome", "prose"):
        if not isinstance(row.get(field, ""), str):
            raise BenchError(f"outputs: {row['id']}: {field} must be a string")
    for field in ("citations", "escalation_flags"):
        value = row.get(field, [])
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            raise BenchError(f"outputs: {row['id']}: {field} must be a list of strings")


def score(outputs):
    gold = load_jsonl(TRACK / "sealed_holdout.jsonl")
    rules = json.loads((TRACK / "rules.json").read_text(encoding="utf-8"))
    answers = index_rows(load_jsonl(outputs), {r["id"] for r in gold}, "outputs")
    for row in answers.values():
        check_answer(row)
    report, _ = eval_expert_e1.evaluate(gold, list(answers.values()), rules)
    return {"track": "expert_e1_v1", **report}
