import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from coldvoice_bench import shortform
from coldvoice_bench.common import BenchError, load_jsonl

SHORT = load_jsonl(shortform.TRACK / "inputs.jsonl")
GATE_METRICS = ("gate_clean_pct", "antithesis_free_pct", "crutch_free_pct", "fact_grounded_pct")
FAKE = {
    "voice_gate_v3": "def check(draft, prompt):\n    return ['invented_number'] if '987654' in draft and '987654' not in prompt else []\n",
    "voice_gate_v4": "from voice_gate_v3 import check\n",
    "voice_gate_v5": "from voice_gate_v4 import check\n\ndef voice_gate_v5(draft, prompt):\n"
                     "    assert prompt.startswith('Spark: ')\n    found = check(draft, prompt)\n"
                     "    return (0.0 if found else 1.0), found\n",
}


class PoselGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        for name, source in FAKE.items():
            (self.tmp / f"{name}.py").write_text(source, encoding="utf-8")
        self.out = self.tmp / "o.jsonl"
        self.out.write_text("".join(json.dumps({"id": r["id"], "text": "we hit 987654 users" if n % 2 else "we hit a record"}) + "\n"
                                    for n, r in enumerate(SHORT)), encoding="utf-8")
        modules = mock.patch.dict(sys.modules)
        modules.start()
        self.addCleanup(modules.stop)

    def pin_fakes(self):
        pins = {name: hashlib.sha256(source.encode()).hexdigest() for name, source in FAKE.items()}
        return mock.patch.object(shortform, "GATE_FILES", pins)

    def test_supplied_gate_is_loaded_and_used(self):
        with self.pin_fakes():
            report = shortform.score(self.out, posel_dir=self.tmp)
        arena = report["by_set"]["arena10"]
        self.assertEqual((arena["gate_clean_pct"], arena["fact_grounded_pct"]), (50.0, 50.0))
        self.assertEqual((arena["antithesis_free_pct"], arena["crutch_free_pct"]), (100.0, 100.0))
        self.assertEqual(report["not_supplied"], ["scores"])

    def test_without_a_gate_its_metrics_are_null_and_scores_still_count(self):
        scores = self.tmp / "s.jsonl"
        scores.write_text("".join(json.dumps({"id": r["id"], "p_human": 0.5, "makes_sense": True, "faithful": True}) + "\n"
                                  for r in SHORT), encoding="utf-8")
        report = shortform.score(self.out, scores)
        self.assertEqual(report["not_supplied"], ["posel_dir"])
        for entry in report["by_set"].values():
            self.assertEqual((entry["missing"], entry["human_and_logic_ok_pct"]), (0, 100.0))
            for metric in GATE_METRICS:
                self.assertIsNone(entry[metric], metric)

    def test_files_that_do_not_match_the_pins_never_run(self):
        (self.tmp / "voice_gate_v3.py").write_text("raise RuntimeError('ran')\n", encoding="utf-8")
        with self.pin_fakes(), self.assertRaisesRegex(BenchError, "voice_gate_v3.py"):
            shortform.load_gate(self.tmp)

    def test_a_missing_file_is_an_error(self):
        (self.tmp / "voice_gate_v5.py").unlink()
        with self.assertRaises(FileNotFoundError):
            shortform.score(self.out, posel_dir=self.tmp)


if __name__ == "__main__":
    unittest.main()
