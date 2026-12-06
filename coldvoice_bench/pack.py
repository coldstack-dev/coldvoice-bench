import hashlib
import json
import re

from .common import DATA, ROOT, load_jsonl

SUMS = "SHA256SUMS"
IGNORED_DIRS = {"__pycache__", ".git", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".venv"}
LEAKS = {
    "private writer id": r"\bblo[g]-[a-z0-9]",
    "internal path": r"/(?:hom[e]/[a-z]|mn[t]/[a-z]|sr[v]/[a-z]|vaul[t]/[a-z]|tm[p]/claude)",
    "internal hostname": r"(?<![\w-])[a-z]{2,10}-0\d(?![\w-])",
    "private corpus": r"(?i)private[-_ ]corpora",
    "private network address": r"\b(?:100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b",
    "credential": r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|hf_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16})|-----BEGIN [A-Z ]*PRIVATE KEY",
    "third-party tweet field": r'"(?:target_tweet|quoted_text)"\s*:',
}
COUNTS = {"se-acct-10799424": 30, "pub-obama": 30, "vert-kagan": 30,
          "eval71": 71, "arena10": 10, "fda_capa": 69, "va_appeal": 103}


def pack_files(root=ROOT):
    return sorted(p for p in root.rglob("*") if (p.is_file() or p.is_symlink())
                  and not IGNORED_DIRS & set(p.relative_to(root).parts))


def leak_errors(root=ROOT, denylist=()):
    patterns = {name: re.compile(rx) for name, rx in LEAKS.items()}
    terms = [t.casefold() for t in denylist if t.strip()]
    errors = []
    for path in pack_files(root):
        rel = path.relative_to(root)
        text = f"{rel}\n" + path.read_text(encoding="utf-8")
        errors += [f"{rel}: {name}" for name, rx in patterns.items() if rx.search(text)]
        low = text.casefold()
        errors += [f"{rel}: denylist term #{n}" for n, t in enumerate(terms, 1) if t in low]
    return errors


def hash_errors(root=ROOT):
    sums = root / SUMS
    if not sums.is_file():
        return [f"{SUMS} is missing"]
    listed = {}
    for line in sums.read_text(encoding="utf-8").splitlines():
        digest, _, name = line.partition("  ")
        listed[name] = digest
    actual = {str(p.relative_to(root)): p for p in pack_files(root) if p != sums}
    errors = [f"{n}: listed but missing" for n in sorted(set(listed) - set(actual))]
    errors += [f"{n}: not listed" for n in sorted(set(actual) - set(listed))]
    for name in sorted(set(listed) & set(actual)):
        if actual[name].is_symlink():
            errors.append(f"{name}: symlinks are not allowed")
        elif hashlib.sha256(actual[name].read_bytes()).hexdigest() != listed[name]:
            errors.append(f"{name}: hash mismatch")
    return errors


def count_errors():
    voice = load_jsonl(DATA / "voice_public_v1" / "inputs.jsonl")
    refs = load_jsonl(DATA / "voice_public_v1" / "references.jsonl")
    short = load_jsonl(DATA / "shortform_slop_v1" / "inputs.jsonl")
    gold = load_jsonl(DATA / "expert_e1_v1" / "sealed_holdout.jsonl")
    got = {}
    for key in [r["author"] for r in voice] + [r["set"] for r in short] + [r["track"] for r in gold]:
        got[key] = got.get(key, 0) + 1
    errors = [] if got == COUNTS else [f"counts: expected {COUNTS}, got {got}"]
    if {r["id"] for r in voice} != {r["id"] for r in refs}:
        errors.append("voice inputs and references have different ids")
    if any("text" in r for r in voice):
        errors.append("voice inputs contain reference text")
    for r in refs:
        if r["text"] is not None and hashlib.sha256(r["text"].encode()).hexdigest() != r["sha256"]:
            errors.append(f"{r['id']}: reference hash mismatch")
        if not r.get("license") or not r.get("source"):
            errors.append(f"{r['id']}: licence or source missing")
    return errors


def verify(denylist=()):
    json.loads((ROOT / "leaderboard.json").read_text(encoding="utf-8"))
    return hash_errors() + count_errors() + leak_errors(denylist=denylist)
