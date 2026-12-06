import hashlib
import sys
import types
from pathlib import Path

from .common import DATA, BenchError, external_scores, load_jsonl, output_texts, pct

TRACK = DATA / "shortform_slop_v1"
FIELDS = {"p_human": float, "makes_sense": bool, "faithful": bool}
GATE_FILES = {
    "voice_gate_v3": "b157a756e6342593330d4285b81426261e9de4962d653553bb4acdabf04c78b8",
    "voice_gate_v4": "81ba03c008366ddb1e34ad20b12e19a2f3e15e3c0cee669540900e8458afbd42",
    "voice_gate_v5": "2774c2acb07650bc3219afca8c4d0ddae97faad486cc78b7836b98017a0c6a40",
}


def load_gate(posel_dir):
    code = {name: (Path(posel_dir) / f"{name}.py").read_bytes() for name in GATE_FILES}
    for name, digest in GATE_FILES.items():
        if hashlib.sha256(code[name]).hexdigest() != digest:
            raise BenchError(f"{name}.py does not match the pinned SHA-256")
    for name, source in code.items():
        module = sys.modules[name] = types.ModuleType(name)
        exec(compile(source, f"{name}.py", "exec"), module.__dict__)
    return module.voice_gate_v5


def score(outputs, scores=None, posel_dir=None):
    voice_gate = load_gate(posel_dir) if posel_dir is not None else None
    inputs = {r["id"]: r for r in load_jsonl(TRACK / "inputs.jsonl")}
    texts = output_texts(outputs, inputs)
    answered = [i for i in inputs if texts[i].strip()]
    ext = external_scores(scores, answered, inputs, FIELDS)
    for row in (ext or {}).values():
        if not 0 <= row["p_human"] <= 1:
            raise BenchError(f"scores: {row['id']}: p_human must be between 0 and 1")
    report = {"track": "shortform_slop_v1", "n": len(inputs), "missing": len(inputs) - len(answered), "by_set": {}}
    for name in ("eval71", "arena10"):
        ids = [i for i, r in inputs.items() if r["set"] == name]
        done = {i for i in ids if texts[i].strip()}
        gate = {i: voice_gate(texts[i], "Spark: " + inputs[i]["spark"]) for i in done} if voice_gate else None

        def free_of(prefix, *, gate=gate, ids=ids):
            return None if gate is None else pct([i in gate and not any(v.startswith(prefix) for v in gate[i][1]) for i in ids])

        entry = {
            "n": len(ids),
            "missing": len(ids) - len(done),
            "gate_clean_pct": None if gate is None else pct([i in gate and gate[i][0] == 1.0 for i in ids]),
            "antithesis_free_pct": free_of("antithesis:"),
            "crutch_free_pct": free_of(("copywriter:", "ai_crutch:")),
            "fact_grounded_pct": free_of("invented_"),
            "mean_p_human": None, "p_human_pass_pct": None, "logic_ok_pct": None, "human_and_logic_ok_pct": None,
        }
        if ext is not None:
            human = {i: ext[i]["p_human"] if i in done else 0.0 for i in ids}
            logic = {i: i in done and ext[i]["makes_sense"] and ext[i]["faithful"] for i in ids}
            entry["mean_p_human"] = round(100 * sum(human.values()) / len(ids), 1)
            entry["p_human_pass_pct"] = pct([human[i] >= 0.5 for i in ids])
            entry["logic_ok_pct"] = pct(list(logic.values()))
            entry["human_and_logic_ok_pct"] = pct([human[i] >= 0.5 and logic[i] for i in ids])
        report["by_set"][name] = entry
    report["not_supplied"] = [name for name, value in (("scores", ext), ("posel_dir", posel_dir)) if value is None]
    return report
