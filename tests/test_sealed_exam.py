import json
import unittest

from coldvoice_bench import leaderboard
from coldvoice_bench.common import ROOT


class SealedExam(unittest.TestCase):
    def test_verified_rows_and_source_receipt(self):
        exam = leaderboard.load()["sealed_exam"]
        receipt = json.loads((ROOT / exam["receipt"]).read_text(encoding="utf-8"))
        rows = {row["system"]: row for row in exam["rows"]}
        self.assertEqual(receipt["date"], exam["date"])
        self.assertEqual(set(rows), set(receipt["arms"]))
        self.assertEqual(len(rows), 3)
        self.assertEqual(receipt["source_manifest"]["entries_verified"], 45)
        self.assertEqual(receipt["source_artifacts"]["V3_SUMMARY.json"],
                         "2a4ff7f0a52dd51da6c7f9e286028624931997b9db352a093357678fd9868221")
        self.assertEqual(receipt["frozen_selection"]["ai_text_classifiers_used"], [])
        self.assertEqual(receipt["frozen_selection"]["candidates_per_brief"], {"V3_9B_Bo4": 4, "V3_9B_Bo1": 1})
        self.assertEqual(receipt["bo4_kagan_fab_per_doc"], 1.53)
        expected = (("V3_9B_Bo4", "71/150", 47.33, 0.546),
                    ("V3_9B_Bo1", "58/150", 38.67, 1.466),
                    ("M2_clean_Q4KM", "69/150", 46.0, 2.148))
        for arm, count, pct, fab in expected:
            row = rows[arm]
            self.assertEqual((row["status"], row["n"]), ("verified", 150))
            self.assertEqual((row["metrics"]["TRUE_pub_count"], row["metrics"]["TRUE_pub_pct"],
                              row["metrics"]["fab_per_doc"]), (count, pct, fab))
        self.assertEqual(rows["V3_9B_Bo4"]["metrics"]["wall7_1pct_delta_vs_m2_pp"], -6.7)

    def test_detector_results_stay_in_labeled_tables(self):
        sections = leaderboard.markdown(leaderboard.load()).split("### Sealed exam detector results and TRUE-pub composite")
        self.assertEqual(len(sections), 2)
        before, after = sections
        self.assertIn("| V3_9B_Bo4 | verified | 150 | 0.546 | 70.0 | 70.67 | 0.6721 | 1.020 |", before)
        self.assertNotIn("47.33", before)
        self.assertIn("| V3_9B_Bo4 | verified | 150 | 47.33 | 71/150 | 72.67 | 41.33 | -6.7 |", after)
        self.assertIn("#### eval71 detector results and composites", after)
        for value in ("47.33", "38.67", "72.67", "-6.7"):
            self.assertTrue(all(line.startswith("|") for line in after.splitlines() if value in line))
