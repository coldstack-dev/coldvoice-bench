import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from coldvoice_bench import shape_gate
from coldvoice_bench.__main__ import main
from coldvoice_bench.common import BenchError


ESSAY = "aaaa bbbb\n\ncccc dddd"
NOTE = "note"


def training(author, fmt, texts):
    return [{"id": f"{author}-{fmt}-{i}", "author": author, "format": fmt, "text": text}
            for i, text in enumerate(texts)]


class ShapeGate(unittest.TestCase):
    def setUp(self):
        self.rows = training("a", "essay", [ESSAY] * 5) + training("b", "essay", [NOTE] * 5)
        self.rows += training("a", "note", [NOTE] * 5)
        self.profiles = shape_gate.fit_profiles(self.rows, set())
        self.essay = shape_gate.format_profile(self.profiles, "a", "essay")

    def test_profile_uses_author_and_format(self):
        note = shape_gate.format_profile(self.profiles, "a", "note")
        other = shape_gate.format_profile(self.profiles, "b", "essay")
        for stats in (note, other):
            self.assertEqual(shape_gate.score_candidate(NOTE, stats)["status"], "PASS")
            self.assertEqual(shape_gate.score_candidate(ESSAY, stats)["status"], "FAIL")
        exact = shape_gate.score_candidate(ESSAY, self.essay)
        self.assertEqual((exact["status"], exact["score"], exact["length_ratio"]), ("PASS", 1.0, 1.0))
        self.assertEqual(shape_gate.score_candidate(NOTE, self.essay)["status"], "FAIL")
        self.assertEqual(exact["ai_text_classifiers_used"], [])

    def test_overlong_draft_reports_ratio(self):
        result = shape_gate.score_candidate("abcdefghij abcde\n\nabcdefghij abcde", self.essay)
        self.assertEqual((result["status"], result["length_ratio"]), ("FAIL", 1.7))
        self.assertIn("chars_too_high", [violation["code"] for violation in result["violations"]])

    def test_cadence_fails_even_at_matching_length(self):
        result = shape_gate.score_candidate("aaaa bbbb\nxcccc dddd", self.essay)
        self.assertEqual((result["status"], result["length_ratio"]), ("FAIL", 1.0))
        violation = next(item for item in result["violations"] if item["metric"] == "gaps")
        self.assertEqual((violation["code"], violation["severity"]), ("gaps_too_low", "hard"))

    def test_extra_paragraphs_report_zero_median_ratio(self):
        stats = shape_gate.format_profile(self.profiles, "b", "essay")
        result = shape_gate.score_candidate("x\n\ny", stats)
        gap = next(item for item in result["violations"] if item["metric"] == "gaps")
        self.assertEqual((gap["code"], gap["ratio_to_median"]), ("gaps_too_high", None))

    def test_soft_checks_do_not_fail_draft(self):
        result = shape_gate.score_candidate("abcdefghi\n\n123456789", self.essay)
        self.assertTrue(result["pass"])
        self.assertEqual([item["code"] for item in result["violations"]],
                         ["words_too_low", "whitespace_ratio_too_low"])
        self.assertLess(result["score"], 1.0)

    def test_normalizes_line_endings_and_splits_whitespace_only_lines(self):
        for separator in ("\r\n\r\n", "\r\r"):
            result = shape_gate.score_candidate(f"  aaaa bbbb{separator}cccc dddd  ", self.essay)
            self.assertEqual((result["score"], result["metrics"]["paragraphs"]), (1.0, 2))
        result = shape_gate.score_candidate("aaaa bbbb\n\t\ncccc dddd", self.essay)
        self.assertEqual((result["metrics"]["paragraphs"], result["metrics"]["gaps"]), (2, 1))

    def test_quantile_interpolation_and_inclusive_edges(self):
        rows = training("a", "essay", ["x" * i for i in (16, 18, 20, 22, 24)])
        profiles = shape_gate.fit_profiles(rows, set())
        stats = shape_gate.format_profile(profiles, "a", "essay")
        self.assertEqual((stats["chars"]["p05"], stats["chars"]["p95"]), (16.4, 23.6))
        self.assertEqual(shape_gate.score_candidate("x" * 17, stats)["status"], "PASS")
        self.assertEqual(shape_gate.score_candidate("x" * 16, stats)["status"], "FAIL")
        self.assertEqual(shape_gate.score_candidate(ESSAY, self.essay)["status"], "PASS")

    def test_fractional_paragraph_means_pass_at_rounded_boundary(self):
        text = "aaaa\n\nbbbb\n\nccc"
        profiles = shape_gate.fit_profiles(training("a", "essay", [text] * 5), set())
        stats = shape_gate.format_profile(profiles, "a", "essay")
        self.assertEqual(shape_gate.score_candidate(text, stats)["status"], "PASS")

    def test_empty_draft_and_missing_profile(self):
        empty = shape_gate.score_candidate("  \n", self.essay)
        self.assertEqual((empty["status"], empty["length_ratio"]), ("FAIL", 0.0))
        self.assertEqual(empty["violations"][0]["code"], "empty")
        for author, fmt in (("unknown", "essay"), ("a", "unknown")):
            stats = shape_gate.format_profile(self.profiles, author, fmt)
            missing = shape_gate.score_candidate(ESSAY, stats)
            self.assertEqual((missing["status"], missing["pass"], missing["length_ratio"]),
                             ("INCOMPLETE", False, None))

    def test_profiles_are_deterministic_and_store_only_statistics(self):
        self.assertEqual(self.profiles, shape_gate.fit_profiles(reversed(self.rows), set()))
        serialized = json.dumps(self.profiles)
        self.assertNotIn(ESSAY, serialized)
        self.assertNotIn("a-essay-0", serialized)
        self.assertEqual(self.profiles["a"]["formats"]["essay"]["gap_count_dist"], {"1": 1.0})

    def test_rejects_holdout_and_chunks(self):
        doc_id = self.rows[0]["id"]
        with self.assertRaisesRegex(BenchError, "holdout/eval doc"):
            shape_gate.fit_profiles(self.rows, {doc_id})
        chunked = [{**self.rows[0], "id": doc_id + "#part"}, *self.rows[1:]]
        with self.assertRaisesRegex(BenchError, "holdout/eval doc"):
            shape_gate.fit_profiles(chunked, {doc_id})

    def test_training_validation(self):
        for rows, message in (
            ([], "training rows are empty"),
            (training("a", "essay", ["a", "b", "c", "d", " "]), "five|5 non-empty"),
            ([*self.rows, self.rows[0]], "duplicate training id"),
            ([{"id": "one", "author": "a", "text": "hi"}], "id, author and format"),
            ([{"id": "one", "author": "a", "format": "essay", "text": None}], "text must be a string"),
        ):
            with self.subTest(message=message), self.assertRaisesRegex(BenchError, message):
                shape_gate.fit_profiles(rows, set())

    def test_invalid_profile_is_distinct_from_missing_profile(self):
        self.profiles["a"]["formats"]["essay"]["stats"]["chars"]["p50"] = 0
        with self.assertRaisesRegex(BenchError, "invalid shape profile"):
            shape_gate.format_profile(self.profiles, "a", "essay")


class ShapeCli(unittest.TestCase):
    def test_utf8_fit_and_score_jsonl(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            train, forbidden, profiles, outputs = (path / name for name in ("train.jsonl", "heldout.ids",
                                                                           "profiles.json", "out.jsonl"))
            text = "caf\u00e9 au lait\n\nth\u00e9 vert"
            train.write_text("\n".join(json.dumps(row, ensure_ascii=False)
                                       for row in training("a", "essay", [text] * 5)), encoding="utf-8")
            forbidden.write_text("\u00e9val\n", encoding="utf-8")
            outputs.write_text(json.dumps({"id": "d\u00e9mo", "text": text}, ensure_ascii=False), encoding="utf-8")
            fit = ["fit-shape", "--train", str(train), "--forbid-ids", str(forbidden), "--out", str(profiles)]
            self.assertEqual(main(fit), 0)
            score = ["score-shape", "--profiles", str(profiles), "--author", "a", "--format", "essay",
                     "--outputs", str(outputs)]
            completed = subprocess.run([sys.executable, "-m", "coldvoice_bench", *score],
                                       check=True, capture_output=True, encoding="utf-8")
            row = json.loads(completed.stdout)
            self.assertEqual((row["id"], row["status"], row["length_ratio"]), ("d\u00e9mo", "PASS", 1.0))
            forbidden.write_text("a-essay-0\n", encoding="utf-8")
            before = profiles.read_bytes()
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(main(fit), 2)
            self.assertIn("holdout/eval doc", err.getvalue())
            self.assertEqual(profiles.read_bytes(), before)
