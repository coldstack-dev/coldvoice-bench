import tempfile
import unittest
from pathlib import Path

from coldvoice_bench import pack

SAMPLES = {
    "internal hostname": ["srv" + "-01", "ssh box" + "-02 uptime", "http://node" + "-03:8080"],
    "internal path": ["/hom" + "e/someone/x", "/mn" + "t/share/x"],
    "private writer id": ["blo" + "g-someone", "pub:blo" + "g-12"],
    "private corpus": ["private" + "-corpora", "Private" + "_Corpora"],
    "private network address": ["100.97" + ".1.2", "192.168" + ".1.2", "172.16" + ".0.1"],
    "credential": ["hf" + "_" + "a" * 24, "ghp" + "_" + "a" * 36, "github" + "_pat_" + "a" * 30,
                   "sk" + "-" + "a" * 24, "AKI" + "A" + "B" * 16, "-----BEGIN OPENSSH " + "PRIVATE KEY-----"],
}


class PublicReleaseHygiene(unittest.TestCase):
    def test_repo_is_clean(self):
        self.assertGreater(len(pack.pack_files()), 40)
        self.assertEqual(pack.leak_errors(), [])

    def test_each_pattern_is_caught(self):
        for rule, samples in SAMPLES.items():
            for value in samples:
                with self.subTest(rule=rule, value=value), tempfile.TemporaryDirectory() as tmp:
                    (Path(tmp) / "x.json").write_text(f'{{"a": "{value}"}}', encoding="utf-8")
                    self.assertEqual(pack.leak_errors(Path(tmp)), [f"x.json: {rule}"])

    def test_file_names_are_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            name = "blo" + "g-someone.txt"
            (Path(tmp) / name).write_text("clean", encoding="utf-8")
            self.assertEqual(pack.leak_errors(Path(tmp)), [f"{name}: private writer id"])


if __name__ == "__main__":
    unittest.main()
