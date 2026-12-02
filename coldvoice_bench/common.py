import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class BenchError(ValueError):
    pass


def load_jsonl(path):
    rows = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").split("\n"), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            raise BenchError(f"{path}:{n}: invalid JSON: {e}") from None
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise BenchError(f"{path}:{n}: each line must be an object with a string id")
        rows.append(row)
    return rows


def index_rows(rows, valid_ids, label):
    out = {}
    for row in rows:
        if row["id"] in out:
            raise BenchError(f"{label}: duplicate id {row['id']}")
        if row["id"] not in valid_ids:
            raise BenchError(f"{label}: unknown id {row['id']}")
        out[row["id"]] = row
    return out


def output_texts(path, valid_ids):
    rows = index_rows(load_jsonl(path), valid_ids, "outputs")
    for row in rows.values():
        if not isinstance(row.get("text"), str):
            raise BenchError(f"outputs: {row['id']}: text must be a string")
    return {i: rows[i]["text"] if i in rows else "" for i in valid_ids}


def external_scores(path, required_ids, valid_ids, fields):
    if path is None:
        return None
    rows = index_rows(load_jsonl(path), valid_ids, "scores")
    missing = sorted(set(required_ids) - set(rows))
    if missing:
        raise BenchError(f"scores: {len(missing)} answered ids have no scores, first: {missing[0]}")
    for row in rows.values():
        for field, kind in fields.items():
            value = row.get(field)
            if kind is bool and not isinstance(value, bool):
                raise BenchError(f"scores: {row['id']}: {field} must be true or false")
            if kind is float and not is_number(value):
                raise BenchError(f"scores: {row['id']}: {field} must be a finite number")
    return rows


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def pct(flags):
    return round(100 * sum(flags) / len(flags), 1)
