"""Regression suite (decision D54). No AI model, no API, no network, no credits; runs in seconds.

    python -m unittest discover -s tests -v

1. Every sample passes the validator with 0 errors, each against the rules it was written for (P9):
   samples/ (the 3 Dec submission) with --rules submission, post-submission/samples/ with the full rules (coverage, order, length, citations, fact-check
   coverage). A line edited after its fact-check, or a missing list item, fails here.
2. The planted-error fixtures (tests/planted_error) are still flagged: both invented claims are UNSUPPORTED,
   with wrong citations, and they are the only flags.
3. The JSON schemas are valid, and every sample file validates against its schema.
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = sorted(p for p in (ROOT / "samples").iterdir() if (p / "article.json").exists())
POST = sorted(p for p in (ROOT / "post-submission" / "samples").iterdir() if (p / "article.json").exists())
sys.path.insert(0, str(ROOT / "scripts" / "stage1"))
from render import flags  # noqa: E402  (the same rule factcheck.md uses for "flags for human review")


class SamplesPassValidator(unittest.TestCase):
    def test_every_sample_passes(self):
        self.assertGreaterEqual(len(SAMPLES), 5, "expected the 5 samples")
        self.assertGreaterEqual(len(POST), 5, "expected the 5 post-submission samples")
        for d, rules in [(x, "submission") for x in SAMPLES] + [(x, "post-submission") for x in POST]:
            with self.subTest(sample=f"{d.parent.parent.name}/{d.name}", rules=rules):
                r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/stage1/validate.py"), "all", str(d),
                                    "--rules", rules],
                                   capture_output=True, text=True, encoding="utf-8", errors="replace")
                errors = [l.strip() for l in r.stdout.splitlines() if "ERROR" in l]
                self.assertEqual(r.returncode, 0, f"{d.name} fails the validator:\n  " + "\n  ".join(errors))


class PlantedErrorsStillFlagged(unittest.TestCase):
    PLANTED = {"s3.vo1": "guaranteed a contract", "s10.vo3": "seven days"}

    def setUp(self):
        fx = ROOT / "tests" / "planted_error"
        self.fc = json.loads((fx / "factcheck.json").read_text(encoding="utf-8-sig"))
        self.sp = json.loads((fx / "screenplay.json").read_text(encoding="utf-8-sig"))

    def test_planted_claims_are_in_the_script(self):
        lines = {f"s{sc['scene']}.vo{i}": v["line"] for sc in self.sp["scenes"] for i, v in enumerate(sc["vo"], 1)}
        for ref, phrase in self.PLANTED.items():
            self.assertIn(phrase, lines[ref], f"fixture changed: {ref} no longer contains the planted claim")

    def test_planted_claims_are_flagged(self):
        items = {it["ref"]: it for it in self.fc["items"]}
        for ref in self.PLANTED:
            self.assertEqual(items[ref]["verdict"], "UNSUPPORTED", f"{ref} is no longer UNSUPPORTED")
            self.assertFalse(items[ref]["cited_ids_ok"], f"{ref}: wrong citations no longer caught")

    def test_only_the_planted_claims_are_flagged(self):
        self.assertEqual({it["ref"] for it in flags(self.fc)}, set(self.PLANTED), "false alarms, or a missed plant")


class SchemasStillValidate(unittest.TestCase):
    FILES = {"extraction.json": "extraction", "screenplay.json": "screenplay", "factcheck.json": "factcheck",
             "factcheck_storyboard.json": "factcheck", "storyboard.json": "storyboard"}

    def test_schemas_are_valid(self):
        for p in sorted((ROOT / "schemas").glob("*.schema.json")):
            with self.subTest(schema=p.name):
                jsonschema.Draft202012Validator.check_schema(json.loads(p.read_text(encoding="utf-8-sig")))

    def test_sample_files_match_their_schemas(self):
        for d in SAMPLES + POST + [ROOT / "tests" / "planted_error"]:
            for name, schema in self.FILES.items():
                f = d / name
                if not f.exists():
                    continue
                with self.subTest(file=f"{d.name}/{name}"):
                    s = json.loads((ROOT / "schemas" / f"{schema}.schema.json").read_text(encoding="utf-8-sig"))
                    errs = [e.message for e in jsonschema.Draft202012Validator(s).iter_errors(
                        json.loads(f.read_text(encoding="utf-8-sig")))]
                    self.assertEqual(errs, [], f"{d.name}/{name}: {errs[:3]}")


if __name__ == "__main__":
    unittest.main()
