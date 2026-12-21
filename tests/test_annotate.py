import json
import os
import tempfile
import unittest

from tests.helpers import sample_rubric
from promptlens.annotate.datasets import (
    load_annotations, load_items, load_verdicts,
)
from promptlens.annotate.parser import (
    extract_json_block, parse_judge_json, parse_verdict,
)
from promptlens.annotate.stats import cohen_kappa, confusion_matrix, raw_agreement
from promptlens.contract.errors import ContractError


class TestParser(unittest.TestCase):
    def test_parse_plain(self):
        r = parse_judge_json('{"verdict":"PASS","scores":{"a":1},"confidence":0.9}')
        self.assertTrue(r["parse_ok"])
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual(r["dimensions"]["a"], 1.0)

    def test_parse_fenced(self):
        r = parse_judge_json('```json\n{"verdict":"FAIL"}\n```')
        self.assertEqual(r["verdict"], "FAIL")

    def test_parse_with_prefix(self):
        r = parse_judge_json('判断如下：{"verdict":"PASS"}')
        self.assertEqual(r["verdict"], "PASS")

    def test_parse_garbage(self):
        r = parse_judge_json("not json")
        self.assertFalse(r["parse_ok"])
        self.assertEqual(r["verdict"], "ABSTAIN")

    def test_parse_empty(self):
        r = parse_judge_json("")
        self.assertFalse(r["parse_ok"])

    def test_parse_none(self):
        r = parse_judge_json(None)  # type: ignore[arg-type]
        self.assertFalse(r["parse_ok"])

    def test_parse_broken(self):
        r = parse_judge_json('{"verdict":"PASS"')
        self.assertFalse(r["parse_ok"])

    def test_parse_array(self):
        r = parse_judge_json("[1,2]")
        self.assertFalse(r["parse_ok"])

    def test_scores_non_numeric_skipped(self):
        r = parse_judge_json('{"verdict":"PASS","scores":{"a":"xx","b":"2"}}')
        self.assertNotIn("a", r["dimensions"])
        self.assertEqual(r["dimensions"]["b"], 2.0)

    def test_confidence_clamped(self):
        r = parse_judge_json('{"verdict":"PASS","confidence":9.5}')
        self.assertEqual(r["confidence"], 1.0)

    def test_rationale_saved(self):
        r = parse_judge_json('{"verdict":"PASS","rationale":"因为所以"}')
        self.assertEqual(r["rationale"], "因为所以")

    def test_nested_braces(self):
        r = parse_judge_json('{"verdict":"FAIL","rationale":"他说 {不是json}"}')
        self.assertEqual(r["verdict"], "FAIL")


class TestParseVerdict(unittest.TestCase):
    def test_aliases(self):
        self.assertEqual(parse_verdict("pass"), "PASS")
        self.assertEqual(parse_verdict("通过"), "PASS")
        self.assertEqual(parse_verdict("FAILED"), "FAIL")
        self.assertEqual(parse_verdict("未通过"), "FAIL")
        self.assertEqual(parse_verdict(None), "ABSTAIN")

    def test_period_stripped(self):
        self.assertEqual(parse_verdict("FAIL。"), "FAIL")

    def test_unknown(self):
        self.assertEqual(parse_verdict("也许"), "ABSTAIN")


class TestExtractBlock(unittest.TestCase):
    def test_no_json(self):
        self.assertIsNone(extract_json_block("hello"))

    def test_empty(self):
        self.assertIsNone(extract_json_block(""))

    def test_balanced(self):
        self.assertEqual(extract_json_block('xx{"a":1}yy'), '{"a":1}')

    def test_two_objects_returns_first(self):
        self.assertEqual(extract_json_block('{"a":1}{"b":2}'), '{"a":1}')


class TestStats(unittest.TestCase):
    def test_confusion(self):
        m = confusion_matrix(["PASS", "FAIL"], ["PASS", "PASS"], ["PASS", "FAIL"])
        self.assertEqual(m["PASS"]["PASS"], 1)
        self.assertEqual(m["FAIL"]["PASS"], 1)

    def test_raw_agreement(self):
        v, n = raw_agreement(["PASS", "FAIL"], ["PASS", "PASS"])
        self.assertEqual(v, 0.5)
        self.assertEqual(n, 2)

    def test_raw_empty(self):
        v, n = raw_agreement([], [])
        self.assertEqual((v, n), (0.0, 0))

    def test_kappa_perfect(self):
        self.assertEqual(cohen_kappa(["PASS", "FAIL"], ["PASS", "FAIL"]).value, 1.0)

    def test_kappa_degenerate(self):
        self.assertEqual(cohen_kappa(["PASS", "PASS"], ["PASS", "PASS"]).value, 0.0)

    def test_kappa_abstain_excluded(self):
        k = cohen_kappa(["PASS", "PASS", "FAIL"], ["PASS", "ABSTAIN", "FAIL"])
        self.assertEqual(k.n, 2)

    def test_kappa_inverse_negative(self):
        k = cohen_kappa(["PASS", "PASS", "FAIL", "FAIL"],
                        ["FAIL", "FAIL", "PASS", "PASS"])
        self.assertLess(k.value, 0)

    def test_kappa_empty(self):
        k = cohen_kappa([], [])
        self.assertEqual(k.n, 0)


class TestDatasets(unittest.TestCase):
    def _write(self, td, name, rows):
        p = os.path.join(td, name)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return p

    def test_load_items(self):
        with tempfile.TemporaryDirectory() as td:
            p = self._write(td, "i.jsonl",
                            [{"id": "i1", "prompt": "q", "response": "a"}])
            items = load_items(p)
            self.assertEqual(items[0].id, "i1")

    def test_load_items_blank_and_comment(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "i.jsonl")
            with open(p, "w", encoding="utf-8") as f:
                f.write("\n# comment\n")
                f.write(json.dumps({"id": "i1", "prompt": "q",
                                    "response": "a"}) + "\n")
            self.assertEqual(len(load_items(p)), 1)

    def test_load_items_missing_file(self):
        with self.assertRaises(ContractError):
            load_items("no_such_file.jsonl")

    def test_load_items_bad_json(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "i.jsonl")
            with open(p, "w", encoding="utf-8") as f:
                f.write("{bad json}\n")
            with self.assertRaises(ContractError):
                load_items(p)

    def test_load_verdicts(self):
        with tempfile.TemporaryDirectory() as td:
            p = self._write(td, "v.jsonl", [
                {"item_id": "i1", "judge": "j", "verdict": "PASS",
                 "score": 1, "dimensions": {"a": 1}}])
            vs = load_verdicts(p)
            self.assertEqual(vs[0].judge, "j")
            self.assertEqual(vs[0].dimensions, {"a": 1})

    def test_load_verdicts_id_fallback(self):
        with tempfile.TemporaryDirectory() as td:
            p = self._write(td, "v.jsonl",
                            [{"id": "i1", "verdict": "PASS"}])
            self.assertEqual(load_verdicts(p)[0].item_id, "i1")

    def test_load_annotations(self):
        with tempfile.TemporaryDirectory() as td:
            p = self._write(td, "g.jsonl", [{"item_id": "i1", "verdict": "PASS"}])
            g = load_annotations(p)
            self.assertEqual(g["i1"].verdict, "PASS")


if __name__ == "__main__":
    unittest.main()
