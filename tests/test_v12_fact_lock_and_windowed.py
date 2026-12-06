import json
import tempfile
import unittest
from pathlib import Path

from coldvoice_bench import __main__ as cli
from coldvoice_bench import fact_lock, windowed_panel


class TestV12FactLockAndWindowed(unittest.TestCase):
    def test_sliding_windows_and_mixed_content_win_pass(self):
        text = " ".join(f"word{i}" for i in range(320))
        wins = fact_lock.sliding_windows(text, window_words=150, stride_words=75)
        self.assertGreaterEqual(len(wins), 3)

        clean = fact_lock.aggregate_window_votes([
            {"d1": 0.91, "d2": 0.95, "d3": 0.98},
            {"d1": 0.88, "d2": 0.92, "d3": 0.94},
        ])
        self.assertTrue(clean["win_pass"])
        self.assertEqual(clean["flagged_windows"], 0)

        mixed = fact_lock.aggregate_window_votes([
            {"d1": 0.92, "d2": 0.95, "d3": 0.97},
            {"d1": 0.12, "d2": 0.19, "d3": 0.04},
        ])
        self.assertFalse(mixed["win_pass"])
        self.assertEqual(mixed["flagged_windows"], 1)

    def test_signed_fact_lock_identity_copy_and_8gram_anticopy(self):
        train_ng = fact_lock.build_ngram_index(
            ["The quick brown fox jumps over every lazy dog in town."], n=8
        )
        src = "Quarterly taxes apply if you owe $1,000 or more, with a 90% or 110% safe harbor above $150,000."

        copy_res = fact_lock.evaluate_pair(source_input=src, output_text=src, train_ngrams=train_ng)
        self.assertTrue(copy_res["identity_copy_flagged"])
        self.assertFalse(copy_res["passed"])

        good_res = fact_lock.evaluate_pair(
            source_input=src,
            output_text="If your unpaid tax bill hits $1,000, IRS safe harbor requires paying 90% of this year or 110% above $150,000 AGI.",
            train_ngrams=train_ng,
        )
        self.assertTrue(good_res["fact_lock_pass"])
        self.assertFalse(good_res["identity_copy_flagged"])
        self.assertTrue(good_res["passed"])

        signed_bad = fact_lock.evaluate_pair(
            source_input="Margin dropped -10% to -$500.",
            output_text="Margin grew 10% to $500.",
        )
        self.assertFalse(signed_bad["fact_lock_pass"])
        self.assertIn("-10%", signed_bad["missing_nums"])
        self.assertIn("-$500", signed_bad["missing_nums"])

    def test_detector_head_polarity(self):
        sig_ai = windowed_panel.DetectorSpec("d1", "repo", "sigmoid_1", 0, sigmoid_is_ai=True)
        self.assertLess(windowed_panel.logits_to_p_human([4.0], sig_ai), 0.05)
        self.assertGreater(windowed_panel.logits_to_p_human([-4.0], sig_ai), 0.95)

        sm_h1 = windowed_panel.DetectorSpec("d2", "repo", "softmax_2", human_index=1, sigmoid_is_ai=False)
        self.assertLess(windowed_panel.logits_to_p_human([5.0, 0.0], sm_h1), 0.02)
        self.assertGreater(windowed_panel.logits_to_p_human([0.0, 5.0], sm_h1), 0.98)

    def test_cli_fact_audit_compare_and_missing_corpus_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            arm_a = td / "local-voice.jsonl"
            arm_b = td / "commercial.jsonl"
            arm_a.write_text(
                json.dumps({"id": "1", "input": "Keep $1,000 and 90%.", "output": "Hold back $1,000 to hit the 90% mark."}) + "\n",
                encoding="utf-8",
            )
            arm_b.write_text(
                json.dumps({"id": "1", "input": "Keep $1,000 and 90%.", "output": "Save $500 for your 80% goal in conclusion."}) + "\n",
                encoding="utf-8",
            )
            md_out = td / "scoreboard.md"
            self.assertEqual(cli.main(["fact-audit", "--outputs", str(arm_a)]), 0)
            self.assertEqual(cli.main(["fact-audit", "--outputs", str(arm_a), "--train-corpus", str(td / "missing.jsonl")]), 2)
            self.assertEqual(cli.main(["compare-arms", str(arm_a), str(arm_b), "--out", str(md_out)]), 0)
            txt = md_out.read_text(encoding="utf-8")
            self.assertIn("local-voice", txt)
            self.assertIn("commercial", txt)
            self.assertIn("100.0%", txt)


if __name__ == "__main__":
    unittest.main()
