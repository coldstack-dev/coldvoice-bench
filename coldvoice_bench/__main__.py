import argparse
import json
import sys
from pathlib import Path

from . import fact_lock, leaderboard, pack, shape_gate
from .common import BenchError, load_jsonl


def run_score(a):
    if a.track == "voice_public_v1":
        from . import voice
        return voice.score(a.outputs, a.scores, a.human_scores, a.g1)
    if a.track == "shortform_slop_v1":
        from . import shortform
        return shortform.score(a.outputs, a.scores, a.posel_dir)
    if a.track == "expert_e1_v1":
        from . import expert
        return expert.score(a.outputs)
    from . import airgap
    return airgap.score(a.strace, a.bench)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m coldvoice_bench")
    cmds = ap.add_subparsers(dest="command", required=True)
    tracks = cmds.add_parser("score", help="score one track").add_subparsers(dest="track", required=True)
    voice = tracks.add_parser("voice_public_v1")
    short = tracks.add_parser("shortform_slop_v1")
    expert = tracks.add_parser("expert_e1_v1")
    for p in (voice, short, expert):
        p.add_argument("--outputs", required=True)
    for p in (voice, short):
        p.add_argument("--scores")
    short.add_argument("--posel-dir", help="folder holding voice_gate_v3.py, v4 and v5; their code is run")
    voice.add_argument("--human-scores")
    voice.add_argument("--g1")
    air = tracks.add_parser("airgap_g10_v1")
    air.add_argument("--strace", required=True, nargs="+")
    air.add_argument("--bench", required=True)
    board = cmds.add_parser("leaderboard", help="print the verified leaderboard")
    board.add_argument("--format", choices=("md", "json"), default="md")
    verify = cmds.add_parser("verify-pack", help="check hashes, counts and leaks")
    verify.add_argument("--denylist", help="private file outside the pack, one term per line")
    fit = cmds.add_parser("fit-shape", help="fit per-author shape profiles from training JSONL")
    fit.add_argument("--train", type=Path, required=True)
    fit.add_argument("--forbid-ids", type=Path, required=True)
    fit.add_argument("--out", type=Path, required=True)
    shape = cmds.add_parser("score-shape", help="check drafts against one author and format")
    shape.add_argument("--profiles", type=Path, required=True)
    shape.add_argument("--author", required=True)
    shape.add_argument("--format", required=True)
    shape.add_argument("--outputs", type=Path, required=True)
    fa = cmds.add_parser("fact-audit", help="run signed Fact Lock, Identity-Copy & 8-gram Anti-Copy audit on one JSONL")
    fa.add_argument("--outputs", type=Path, required=True)
    fa.add_argument("--arm", default=None)
    fa.add_argument("--train-corpus", type=Path, default=None)
    fa.add_argument("--out", type=Path, default=None)
    ca = cmds.add_parser("compare-arms", help="compare multiple arms/humanizers in one Markdown scoreboard")
    ca.add_argument("files", nargs="+", type=Path)
    ca.add_argument("--train-corpus", type=Path, default=None)
    ca.add_argument("--out", type=Path, default=None)
    a = ap.parse_args(argv)
    try:
        if a.command == "score":
            result = run_score(a)
            print(json.dumps(result, indent=2, sort_keys=True))
            return 1 if result.get("passed") is False else 0
        if a.command == "leaderboard":
            data = leaderboard.load()
            print(leaderboard.markdown(data) if a.format == "md" else json.dumps(data, indent=2))
            return 0
        if a.command == "fit-shape":
            forbidden = {line.strip() for line in a.forbid_ids.read_text(encoding="utf-8").splitlines()}
            profiles = shape_gate.fit_profiles(load_jsonl(a.train), forbidden)
            a.out.write_text(json.dumps(profiles, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            return 0
        if a.command == "score-shape":
            profiles = json.loads(a.profiles.read_text(encoding="utf-8"))
            stats = shape_gate.format_profile(profiles, a.author, a.format)
            results = [{"id": row["id"], **shape_gate.score_candidate(row.get("text"), stats)}
                       for row in load_jsonl(a.outputs)]
            for result in results:
                print(json.dumps(result, sort_keys=True))
            return 0
        if a.command in ("fact-audit", "compare-arms"):
            ngrams = None
            if a.train_corpus is not None:
                if not a.train_corpus.exists():
                    raise BenchError(f"--train-corpus not found: {a.train_corpus}")
                train_texts = [r.get("text") or r.get("target") or "" for r in load_jsonl(a.train_corpus)]
                ngrams = fact_lock.build_ngram_index(train_texts, n=8)
            if a.command == "fact-audit":
                rows = load_jsonl(a.outputs)
                evaluated = [
                    {"id": r.get("id", f"doc_{i}"), **fact_lock.evaluate_pair(source_input=r["input"], output_text=r["output"], train_ngrams=ngrams)}
                    for i, r in enumerate(rows)
                ]
                summary = fact_lock.summarize_arm(a.arm or a.outputs.stem, evaluated)
                if a.out:
                    a.out.write_text(json.dumps({"summary": summary, "items": evaluated}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                print(json.dumps(summary, indent=2, sort_keys=True))
                return 0
            summaries = []
            for p in a.files:
                rows = load_jsonl(p)
                evaluated = [fact_lock.evaluate_pair(source_input=r["input"], output_text=r["output"], train_ngrams=ngrams) for r in rows]
                summaries.append(fact_lock.summarize_arm(p.stem, evaluated))
            md = fact_lock.format_comparison_markdown(summaries)
            if a.out:
                a.out.write_text(md + "\n", encoding="utf-8")
            print(md)
            return 0
        terms = Path(a.denylist).read_text(encoding="utf-8").splitlines() if a.denylist else ()
        errors = pack.verify(terms)
    except (BenchError, OSError, UnicodeError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print("\n".join(errors) if errors else f"OK: {len(pack.pack_files())} files verified")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
