import contextlib
import hashlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from coldvoice_bench import (
    airgap,
    expert,
    facts,
    g1,
    leaderboard,
    pack,
    shortform,
    voice,
)
from coldvoice_bench.__main__ import main
from coldvoice_bench.common import DATA, BenchError, load_jsonl

VOICE = load_jsonl(DATA / "voice_public_v1" / "inputs.jsonl")
REFS = load_jsonl(DATA / "voice_public_v1" / "references.jsonl")
SHORT = load_jsonl(DATA / "shortform_slop_v1" / "inputs.jsonl")
GOLD = load_jsonl(DATA / "expert_e1_v1" / "sealed_holdout.jsonl")
LOCAL = '9 connect(3, {sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("127.0.0.1")}, 16) = 0'


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def write(self, name, rows):
        path = self.tmp / name
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        return path

    def text(self, name, content):
        path = self.tmp / name
        path.write_text(content, encoding="utf-8")
        return path


class Voice(Case):
    def rows(self, ai=False):
        dets = {}
        for name, spec in voice.detector_spec().items():
            low_is_ai = spec["ai_if"] == "<="
            dets[name] = spec["threshold"] + (1 if ai != low_is_ai else -1)
        return [{"id": r["id"], "coherence_5check": True, "fact_ok": True, "ppl": 10.0, "detectors": dets} for r in VOICE]

    def outputs(self):
        return self.write("o.jsonl", [{"id": r["id"], "text": "this is plain text"} for r in VOICE])

    def test_references_pass_facts(self):
        briefs = {r["id"]: r for r in VOICE}
        shipped = [r for r in REFS if r["text"] is not None]
        self.assertEqual(len(shipped), 85)
        for r in shipped:
            b = briefs[r["id"]]
            self.assertTrue(facts.specifics_score(r["text"], b["brief"], b["required"])["facts_pass"], r["id"])

    def test_invented_and_missing_facts_fail(self):
        self.assertEqual(facts.specifics_score("it cost 98765", "it cost money", [])["invented"], ["98765"])
        self.assertFalse(facts.specifics_score("it cost money", "it cost 42", ["42"])["facts_pass"])

    def test_copy8_matches_hash_and_ignores_case(self):
        text = "one two three four five six seven eight"
        with mock.patch.object(facts, "train_grams", return_value=frozenset(facts.gram_hashes(text))):
            self.assertTrue(facts.copies_training_text("x " + text.upper(), "a"))
            self.assertFalse(facts.copies_training_text("one two three four five six seven nine", "a"))

    def test_full_score_is_deterministic(self):
        out, scores = self.outputs(), self.write("s.jsonl", self.rows())
        g = {a: {"auroc": 0.7, "power_a": 0.95, "power_b": 0.5, "n_per_side": 30} for a in {r["author"] for r in VOICE}}
        g["pub-obama"]["power_b"] = 0.7
        gp = self.text("g.json", json.dumps(g))
        first = voice.score(out, scores, scores, gp)
        self.assertEqual(json.dumps(first), json.dumps(voice.score(out, scores, scores, gp)))
        kagan = first["by_author"]["vert-kagan"]
        for field in ("ring2_all4_pass_pct", "wall7_fpr1_pass_pct", "true_pub_wall7_pct"):
            self.assertEqual(kagan[field], 100.0)
        self.assertEqual((kagan["ppl_ratio"], kagan["max_detector_auroc_dist"]), (1.0, 0.0))
        self.assertTrue(kagan["g1"]["valid"])
        self.assertFalse(first["by_author"]["pub-obama"]["g1"]["valid"])
        self.assertEqual(first["not_supplied"], [])

    def test_flagged_detectors_fail_both_groups(self):
        report = voice.score(self.outputs(), self.write("s.jsonl", self.rows(ai=True)))
        for entry in report["by_author"].values():
            self.assertEqual((entry["ring2_all4_pass_pct"], entry["wall7_fpr1_pass_pct"], entry["true_pub_wall7_pct"]), (0.0, 0.0, 0.0))

    def test_true_pub_needs_the_five_checks(self):
        rows = [{**r, "coherence_5check": False} for r in self.rows()]
        entry = voice.score(self.outputs(), self.write("s.jsonl", rows))["by_author"]["pub-obama"]
        self.assertEqual((entry["wall7_fpr1_pass_pct"], entry["true_pub_wall7_pct"]), (100.0, 0.0))

    def test_missing_scores_stay_null_and_missing_outputs_fail(self):
        report = voice.score(self.write("o.jsonl", []))
        self.assertEqual((report["missing"], report["not_supplied"]), (90, ["scores", "human_scores", "g1"]))
        for entry in report["by_author"].values():
            self.assertEqual((entry["facts_pass_pct"], entry["no_invented_docs_pct"]), (0.0, 0.0))
            self.assertIsNone(entry["wall7_fpr1_pass_pct"])

    def test_bad_inputs_are_rejected(self):
        row = {"id": VOICE[0]["id"], "text": "x"}
        for name, rows in (("duplicate", [row, row]), ("unknown", [{"id": "nope", "text": "x"}]), ("type", [{**row, "text": 3}])):
            with self.subTest(name), self.assertRaises(BenchError):
                voice.score(self.write("bad.jsonl", rows))
        with self.assertRaises(BenchError):
            voice.score(self.outputs(), self.write("s.jsonl", self.rows()[1:]))
        short = self.rows()
        short[0] = {**short[0], "detectors": {"desklib": 0.1}}
        with self.assertRaises(BenchError):
            voice.score(self.outputs(), self.write("s.jsonl", short))
        with self.assertRaises(BenchError):
            voice.score(self.outputs(), self.write("s.jsonl", [{**r, "ppl": float("nan")} for r in self.rows()]))


@unittest.skipUnless(all(importlib.util.find_spec(m) for m in ("numpy", "scipy", "sklearn")), "needs numpy, scipy and scikit-learn")
class G1(Case):
    def test_run_separates_stock_and_uses_shipped_references(self):
        import numpy as np

        def embed(texts):
            return np.array([[float("zebra" in t), float(len(t) % 7)] for t in texts])

        out = self.write("o.jsonl", [{"id": r["id"], "text": f"zebra quartz {n} " * 30} for n, r in enumerate(VOICE)])
        result = g1.run(out, out, embed)
        self.assertEqual({a: r["n_per_side"] for a, r in result.items()},
                         {"se-acct-10799424": 30, "pub-obama": 25, "vert-kagan": 30})
        for row in result.values():
            self.assertGreaterEqual(row["power_a"], 0.90)
            self.assertEqual(row["auroc"], row["power_a"])
        self.assertEqual(result, g1.run(out, out, embed))


class Shortform(Case):
    def test_score_and_logic_gate(self):
        out = self.write("o.jsonl", [{"id": r["id"], "text": r["spark"]} for r in SHORT])
        rows = [{"id": r["id"], "p_human": 0.5, "makes_sense": True, "faithful": n % 2 == 0} for n, r in enumerate(SHORT)]
        scores = self.write("s.jsonl", rows)
        report = shortform.score(out, scores)
        self.assertEqual(report, shortform.score(out, scores))
        arena = report["by_set"]["arena10"]
        self.assertEqual((arena["mean_p_human"], arena["p_human_pass_pct"]), (50.0, 100.0))
        self.assertEqual((arena["logic_ok_pct"], arena["human_and_logic_ok_pct"]), (50.0, 50.0))

    def test_copywriter_and_crutch_both_count(self):
        out = self.write("o.jsonl", [{"id": r["id"], "text": "x"} for r in SHORT])
        for code, free in (("copywriter:a", 0.0), ("ai_crutch:a", 0.0), ("other:a", 100.0)):
            with self.subTest(code), mock.patch.object(shortform, "load_gate", return_value=lambda *_, c=code: (0.5, [c])):
                self.assertEqual(shortform.score(out, posel_dir="x")["by_set"]["eval71"]["crutch_free_pct"], free)

    def test_missing_outputs_fail_and_bad_probability_is_rejected(self):
        report = shortform.score(self.write("o.jsonl", []), self.write("s.jsonl", []))
        self.assertEqual((report["missing"], report["by_set"]["eval71"]["mean_p_human"]), (81, 0.0))
        out = self.write("o.jsonl", [{"id": "eval71-001", "text": "hi"}])
        with self.assertRaises(BenchError):
            shortform.score(out, self.write("s.jsonl", [{"id": "eval71-001", "p_human": 42, "makes_sense": True, "faithful": True}]))

    def test_only_spark_fields_ship(self):
        for r in SHORT:
            self.assertEqual(set(r), {"id", "set", "spark", "quote_context_omitted", "source"})
        self.assertEqual(sum(r["quote_context_omitted"] for r in SHORT), 3)


class Expert(Case):
    def test_gold_scores_one_and_empty_is_all_missing(self):
        gold = [expert.eval_expert_e1.gold_answer(r) for r in GOLD]
        report = expert.score(self.write("a.jsonl", gold))
        self.assertEqual((report["overall"]["n"], report["overall"]["e1_score"]), (172, 1.0))
        empty = expert.score(self.write("a.jsonl", []))
        self.assertEqual(empty["missing_answers"], 172)
        self.assertEqual(empty["overall"]["outcome_accuracy"], 0.0)

    def test_fabricated_citation_scores_zero(self):
        answer = expert.eval_expert_e1.gold_answer(GOLD[0])
        answer["citations"] = [*answer["citations"], "21 CFR 999.99"]
        report = expert.score(self.write("a.jsonl", [answer, *map(expert.eval_expert_e1.gold_answer, GOLD[1:])]))
        self.assertAlmostEqual(report["overall"]["e1_score"], 171 / 172)
        self.assertEqual(report["overall"]["records_with_fabrication"], 1)

    def test_malformed_answers_are_rejected(self):
        for bad in ({"citations": None}, {"citations": [1]}, {"escalation_flags": "x"}, {"prose": []}, {"decision_outcome": 1}):
            with self.subTest(bad), self.assertRaises(BenchError):
                expert.score(self.write("a.jsonl", [{"id": GOLD[0]["id"], **bad}]))

    def test_train_and_holdout_ids_do_not_overlap(self):
        train = {r["id"] for r in load_jsonl(DATA / "expert_e1_v1" / "train.jsonl")}
        self.assertFalse(train & {r["id"] for r in GOLD})


class Airgap(Case):
    BENCH = [{"threads": 8, "cold_load_s": 1.0, "peak_rss_gib": 5.0, "decode_tok_s": 4.0}]

    def score(self, trace, bench=None):
        return airgap.score([self.text("t.txt", trace)], self.text("b.json", json.dumps(bench or self.BENCH)))

    def test_loopback_passes(self):
        unix = '9 connect(3, {sa_family=AF_UNIX, sun_path="/run/x"}, 110) = -1'
        v6 = '9 connect(3, {sa_family=AF_INET6, inet_pton(AF_INET6, "::1", &sin6_addr)}, 28) = 0'
        report = self.score("\n".join([LOCAL, unix, v6]))
        self.assertEqual((report["passed"], report["connect_calls"], report["external_calls"]), (True, 3, 0))

    def test_external_or_unreadable_calls_fail(self):
        external = LOCAL.replace("127.0.0.1", "192.0.2.1")
        send = '9 sendto(4, "x", 1, 0, {sa_family=AF_INET, sin_addr=inet_addr("192.0.2.1")}, 16) = 1'
        v6 = '9 connect(3, {sa_family=AF_INET6, inet_pton(AF_INET6, "2001:db8::1", &sin6_addr)}, 28) = 0'
        for line in (external, send, v6, "9 connect(3, 0x7ffd, 16 <unfinished ...>"):
            with self.subTest(line):
                report = self.score(LOCAL + "\n" + line)
                self.assertEqual((report["passed"], report["external_calls"]), (False, 1))

    def test_empty_trace_and_bad_bench_are_rejected(self):
        with self.assertRaises(BenchError):
            self.score("")
        with self.assertRaises(BenchError):
            self.score(LOCAL, [{**self.BENCH[0], "decode_tok_s": 0}])


class Pack(Case):
    def test_counts_and_references(self):
        self.assertEqual(pack.count_errors(), [])
        withheld = [r for r in REFS if r["text"] is None]
        self.assertEqual(len(withheld), 5)
        for r in withheld:
            self.assertTrue(r["author"] == "pub-obama" and r["withheld"] and r["sha256"])

    def test_stack_exchange_rows_have_attribution(self):
        rows = [r for r in REFS if r["author"].startswith("se-")]
        licences = [r["license"] for r in rows]
        self.assertEqual((licences.count("CC BY-SA 4.0"), licences.count("CC BY-SA 3.0")), (20, 10))
        for r in rows:
            self.assertTrue(r["attribution"] and r["license_url"] and r["changes"] and r["source"].startswith("https://"))

    def test_pack_has_no_leaks(self):
        self.assertEqual(pack.leak_errors(), [])

    def test_pack_ignores_dev_cache_directories(self):
        for cache_dir in (".pytest_cache", ".ruff_cache", ".mypy_cache", ".venv"):
            p = self.tmp / cache_dir / "binary.bin"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"\x96\xff\xfe\x00binary-cache")
        self.text("clean.md", "ok")
        self.assertEqual([str(p.relative_to(self.tmp)) for p in pack.pack_files(self.tmp)], ["clean.md"])
        self.assertEqual(pack.leak_errors(self.tmp), [])

    def test_planted_leaks_are_caught(self):
        planted = {"private writer id": "blo" + "g-someone", "internal path": "/hom" + "e/someone/x",
                   "internal hostname": "srv" + "-01", "private corpus": "private" + "-corpora", "private network address": "100.64" + ".1.2",
                   "credential": "hf" + "_" + "a" * 24, "third-party tweet field": '"target' + '_tweet": 1'}
        self.assertEqual(set(planted), set(pack.LEAKS))
        for name, value in planted.items():
            with self.subTest(name):
                self.text("x.md", value)
                self.assertEqual(pack.leak_errors(self.tmp), [f"x.md: {name}"])
        self.text("x.md", "Contains SecretTerm")
        self.assertEqual(pack.leak_errors(self.tmp, ["secretterm"]), ["x.md: denylist term #1"])

    def test_hash_changes_and_extra_files_are_caught(self):
        path = self.text("a.txt", "one")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        self.text("SHA256SUMS", f"{digest}  a.txt\n")
        self.assertEqual(pack.hash_errors(self.tmp), [])
        self.text("a.txt", "two")
        self.text("b.txt", "extra")
        self.assertEqual(pack.hash_errors(self.tmp), ["b.txt: not listed", "a.txt: hash mismatch"])


class Leaderboard(unittest.TestCase):
    def test_every_row_is_sourced_or_empty(self):
        board = leaderboard.load()
        self.assertEqual({r["track"] for r in board["rows"]}, set(board["tracks"]))
        for r in board["rows"]:
            with self.subTest(track=r["track"], subset=r["subset"], system=r["system"]):
                self.assertTrue(r["caveats"])
                self.assertLessEqual(set(r["metrics"]), set(board["tracks"][r["track"]]["metrics"]))
                if r["status"] == "pending":
                    self.assertIsNone(r["source"])
                    self.assertIsNone(r["n"])
                    self.assertTrue(all(v is None for v in r["metrics"].values()))
                else:
                    self.assertEqual(r["status"], "verified")
                    self.assertGreater(r["n"], 0)
                    self.assertRegex(r["source"]["sha256"], r"^[0-9a-f]{64}$")
                    self.assertRegex(r["source"]["date"], r"^2026-\d\d-\d\d$")
                    self.assertIn(r["source"]["date"], r["source"]["report"])

    def test_m2_rows_are_retired_and_m2_clean_is_detector_free(self):
        for r in leaderboard.load()["rows"]:
            m2, clean = r["system"].startswith("Cold Voice") and " M2" in r["system"], "M2_clean" in r["system"]
            with self.subTest(subset=r["subset"], system=r["system"]):
                self.assertEqual(r.get("detector_free_training"), clean if m2 else None)
                self.assertEqual(r.get("superseded_by_m2_clean"), (None if clean else True) if m2 else None)
                self.assertEqual(r["caveats"][0].startswith("NOT detector-free. RETIRED:"), m2 and not clean)

    def test_markdown_file_matches_json(self):
        text = (pack.ROOT / "LEADERBOARD.md").read_text(encoding="utf-8")
        self.assertEqual(text, leaderboard.markdown(leaderboard.load()) + "\n")

    def test_pending_slots(self):
        inkling_done = {"se-acct-10799424", "eval71", "arena10"}
        rows = leaderboard.load()["rows"]
        for track, subset in {(r["track"], r["subset"]) for r in rows}:
            names = {r["system"] for r in rows if (r["track"], r["subset"]) == (track, subset) and r["status"] == "pending"}
            want = {"Mistral-24B"} if subset in inkling_done else {"Mistral-24B", "Inkling-2-Mini (new run)"}
            self.assertEqual(names, want, subset)

    def test_inkling_rows_leave_incomparable_metrics_null(self):
        rows = [r for r in leaderboard.load()["rows"] if r["system"].startswith("Inkling-2-Mini") and r["status"] == "verified"]
        self.assertEqual(len(rows), 9)
        for r in rows:
            keys = (("logic_ok_pct", "human_and_logic_ok_pct") if r["track"] == "shortform_slop_v1"
                    else ("facts_pass_pct", "invented_specifics_rate", "no_invented_docs_pct", "g1_auroc",
                          "max_detector_auroc_dist", "ring2_all4_pass_pct", "wall7_fpr1_pass_pct", "true_pub_wall7_pct"))
            for k in keys:
                self.assertIsNone(r["metrics"][k], k)


class Cli(Case):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()

    def test_exit_codes(self):
        bench = self.text("b.json", json.dumps(Airgap.BENCH))
        good = self.text("good.txt", LOCAL)
        bad = self.text("bad.txt", LOCAL.replace("127.0.0.1", "192.0.2.1"))
        self.assertEqual(self.run_cli("score", "airgap_g10_v1", "--strace", good, "--bench", bench)[0], 0)
        self.assertEqual(self.run_cli("score", "airgap_g10_v1", "--strace", bad, "--bench", bench)[0], 1)
        code, _, err = self.run_cli("score", "expert_e1_v1", "--outputs", self.tmp / "missing.jsonl")
        self.assertEqual(code, 2)
        self.assertIn("error:", err)

    def test_leaderboard_formats(self):
        self.assertIn("| System |", self.run_cli("leaderboard")[1])
        self.assertIn("rows", json.loads(self.run_cli("leaderboard", "--format", "json")[1]))


if __name__ == "__main__":
    unittest.main()
