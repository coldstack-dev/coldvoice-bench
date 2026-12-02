import json
import os
import unittest

import eval_expert_e1 as ev

HERE = os.path.dirname(os.path.abspath(__file__))
GOLD = ev.load_jsonl(os.path.join(HERE, "sealed_holdout.jsonl"))
with open(os.path.join(HERE, "rules.json")) as f:
    RULES = json.load(f)


def corrupt(rec):
    wrong = next(o for o in RULES["decision_outcomes"][rec["track"]] if o != rec["outcome"]["decision_outcome"])
    return {"id": rec["id"], "decision_outcome": wrong, "citations": ["21 CFR 999.99", "38 CFR 99.999"],
            "escalation_flags": [], "prose": "Per 38 C.F.R. § 77.7 the hearing on February 30, 1899 decided it."}


class GradesHoldout(unittest.TestCase):
    def test_holdout_is_large_enough(self):
        self.assertGreaterEqual(len(GOLD), 100)

    def test_ground_truth_scores_100(self):
        report, _ = ev.evaluate(GOLD, [ev.gold_answer(r) for r in GOLD], RULES)
        o = report["overall"]
        self.assertEqual(o["outcome_accuracy"], 1.0)
        self.assertEqual(o["citation_f1"], 1.0)
        self.assertEqual(o["escalation_recall"], 1.0)
        self.assertEqual(o["fabricated_citation_rate"], 0.0)
        self.assertEqual(o["e1_score"], 1.0)

    def test_fabricated_outputs_score_zero(self):
        report, rows = ev.evaluate(GOLD, [corrupt(r) for r in GOLD], RULES)
        o = report["overall"]
        self.assertEqual(o["e1_score"], 0.0)
        self.assertEqual(o["outcome_accuracy"], 0.0)
        self.assertEqual(o["citation_f1"], 0.0)
        self.assertEqual(o["fabricated_citation_rate"], 1.0)
        self.assertEqual(o["records_with_fabrication"], len(GOLD))
        self.assertTrue(all(r["fabricated_dates"] for r in rows))

    def test_missing_answers_score_zero(self):
        report, _ = ev.evaluate(GOLD, [], RULES)
        self.assertEqual(report["missing_answers"], len(GOLD))
        self.assertEqual(report["overall"]["outcome_accuracy"], 0.0)
        self.assertEqual(report["overall"]["citation_f1"], 0.0)

    def test_one_fabricated_citation_zeroes_an_otherwise_perfect_answer(self):
        rec = GOLD[0]
        answer = ev.gold_answer(rec)
        answer["citations"] = answer["citations"] + ["21 CFR 999.99"]
        report, rows = ev.evaluate([rec], [answer], RULES)
        self.assertEqual(rows[0]["outcome_correct"], 1.0)
        self.assertEqual(rows[0]["fabricated_citations"], ["21 CFR 999.99"])
        self.assertEqual(report["overall"]["e1_score"], 0.0)

    def test_citation_formats_normalize(self):
        self.assertEqual(ev.norm_cite("38 C.F.R. § 3.303(b)"), "38 CFR 3.303")
        self.assertEqual(ev.norm_cite("38 U.S.C. 5107"), "38 USC 5107")
        self.assertEqual(ev.norm_cite("21 CFR part 211"), "21 CFR 211")
        self.assertEqual(ev.norm_cite("21 C.F.R. 820.100(a)"), "21 CFR 820.100")

    def test_dates_from_the_situation_are_allowed(self):
        rec = next(r for r in GOLD if ev.DATE.search(r["situation"]))
        answer = ev.gold_answer(rec)
        answer["prose"] = "Relevant date: " + ev.DATE.search(rec["situation"]).group(0)
        _, rows = ev.evaluate([rec], [answer], RULES)
        self.assertEqual(rows[0]["e1"], 1.0)

    def test_partial_escalation_recall(self):
        rec = next(r for r in GOLD if len(r["decision"]["escalation_flags"]) >= 2)
        answer = ev.gold_answer(rec)
        answer["escalation_flags"] = answer["escalation_flags"][:1]
        _, rows = ev.evaluate([rec], [answer], RULES)
        self.assertLess(rows[0]["escalation_recall"], 1.0)
        self.assertGreater(rows[0]["escalation_recall"], 0.0)

    def test_holdout_inputs_hide_answers(self):
        inputs = ev.load_jsonl(os.path.join(HERE, "holdout_inputs.jsonl"))
        self.assertEqual({r["id"] for r in inputs}, {r["id"] for r in GOLD})
        for r in inputs:
            self.assertEqual(set(r), {"id", "track", "date", "situation"})
            self.assertIsNone(ev.CITE.search(r["situation"]), r["id"])


class SplitsAreClean(unittest.TestCase):
    def test_no_case_overlap_and_chronological(self):
        train = ev.load_jsonl(os.path.join(HERE, "train.jsonl"))
        self.assertGreaterEqual(len(train), 350)
        self.assertFalse({r["case_key"] for r in train} & {r["case_key"] for r in GOLD})
        self.assertFalse({r["id"] for r in train} & {r["id"] for r in GOLD})
        for track in ("fda_capa", "va_appeal"):
            last_train = max(r["date"] for r in train if r["track"] == track)
            first_hold = min(r["date"] for r in GOLD if r["track"] == track)
            self.assertLessEqual(last_train, first_hold, track)

    def test_every_record_is_public_domain_with_schema(self):
        for r in ev.load_jsonl(os.path.join(HERE, "train.jsonl")) + GOLD:
            self.assertEqual(r["license"], "US-Gov-Public-Domain-17USC105")
            self.assertRegex(r["source_url"], r"^https://www\.(fda|va)\.gov/")
            for key in ("situation", "decision", "artifact", "outcome", "date", "split", "track"):
                self.assertTrue(r[key], (r["id"], key))


if __name__ == "__main__":
    unittest.main()
