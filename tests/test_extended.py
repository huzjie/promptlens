import unittest

from tests.helpers import sample_rubric
from promptlens.annotate.calibration_curve import (
    calibration_curve, confidence_is_constant,
)
from promptlens.annotate.confusion import (
    binary_report, class_balance, confusion_matrix_dict,
)
from promptlens.calibrate.diff import diff_reports, summarize
from promptlens.calibrate.engine import calibrate
from promptlens.calibrate.ledger import Ledger
from promptlens.contract.models import (
    Agreement, Annotation, CalibrationReport, Item, JudgeVerdict,
)
from promptlens.contract.schema import validate


class TestSchema(unittest.TestCase):
    def test_valid(self):
        s = {"type": "object", "required": ["a"],
             "properties": {"a": {"type": "string"}}}
        self.assertEqual(validate({"a": "x"}, s), [])

    def test_missing_required(self):
        s = {"type": "object", "required": ["a"]}
        self.assertTrue(validate({}, s))

    def test_enum(self):
        s = {"type": "string", "enum": ["A", "B"]}
        self.assertEqual(validate("A", s), [])
        self.assertTrue(validate("C", s))

    def test_min_max(self):
        s = {"type": "number", "minimum": 0, "maximum": 1}
        self.assertEqual(validate(0.5, s), [])
        self.assertTrue(validate(2, s))
        self.assertTrue(validate(-1, s))

    def test_bool_not_number(self):
        self.assertTrue(validate(True, {"type": "number"}))

    def test_wrong_type(self):
        self.assertTrue(validate("x", {"type": "integer"}))

    def test_nested(self):
        s = {"type": "object", "properties": {
            "xs": {"type": "array", "items": {"type": "number"}}}}
        self.assertEqual(validate({"xs": [1, 2]}, s), [])
        self.assertTrue(validate({"xs": ["a"]}, s))

    def test_unknown_type(self):
        self.assertTrue(validate(1, {"type": "weird"}))


class TestConfusion(unittest.TestCase):
    def test_binary(self):
        r = binary_report(["PASS", "FAIL", "PASS"], ["PASS", "PASS", "FAIL"])
        self.assertEqual((r["tp"], r["fp"], r["fn"], r["tn"]), (1, 1, 1, 0))

    def test_abstain_excluded(self):
        r = binary_report(["PASS"], ["ABSTAIN"])
        self.assertEqual(r["tp"] + r["fp"] + r["tn"] + r["fn"], 0)

    def test_all_correct(self):
        r = binary_report(["PASS", "FAIL"], ["PASS", "FAIL"])
        self.assertEqual(r["f1"], 1.0)
        self.assertEqual(r["accuracy"], 1.0)

    def test_balance(self):
        b = class_balance(["PASS", "FAIL", "PASS", "PASS"])
        self.assertAlmostEqual(b["PASS"], 0.75)

    def test_balance_empty(self):
        self.assertEqual(class_balance([]), {})

    def test_matrix_dict(self):
        m = confusion_matrix_dict(["PASS"], ["FAIL"], ("PASS", "FAIL"))
        self.assertEqual(m["PASS"]["FAIL"], 1)


class TestCalibrationCurve(unittest.TestCase):
    def test_perfect(self):
        vs = [{"confidence": 0.9, "correct": i < 9} for i in range(10)]
        c = calibration_curve(vs)
        self.assertLess(c["ece"], 0.1)

    def test_overconfident(self):
        vs = [{"confidence": 0.95, "correct": i % 2 == 0} for i in range(10)]
        c = calibration_curve(vs)
        self.assertGreater(c["ece"], 0.3)

    def test_empty(self):
        c = calibration_curve([])
        self.assertEqual(c["n"], 0)

    def test_constant_confidence(self):
        vs = [{"confidence": 0.5, "correct": True} for _ in range(3)]
        self.assertTrue(confidence_is_constant(vs))

    def test_not_constant(self):
        vs = [{"confidence": 0.5}, {"confidence": 0.6}]
        self.assertFalse(confidence_is_constant(vs))


class TestDiff(unittest.TestCase):
    def _rep(self, k, v, sc=0.0, grade="B"):
        r = CalibrationReport(rubric_id="r", n_items=10, grade=grade)
        r.agreements["kappa"] = Agreement("cohen_kappa", k, 10)
        r.biases["position_bias"] = v
        r.biases["score_collapse"] = sc
        return r

    def test_worse(self):
        d = diff_reports(self._rep(0.8, 0.0), self._rep(0.5, 0.6))
        self.assertIn("kappa", d["worse"])
        self.assertIn("position_bias", d["worse"])

    def test_better(self):
        d = diff_reports(self._rep(0.5, 0.6), self._rep(0.8, 0.0))
        self.assertIn("kappa", d["better"])
        self.assertIn("position_bias", d["better"])

    def test_summary(self):
        d = diff_reports(self._rep(0.8, 0.0), self._rep(0.5, 0.6))
        s = summarize(d)
        self.assertIn("kappa", s)


class TestLedger(unittest.TestCase):
    def _report(self, grade):
        r = sample_rubric()
        items = [Item("i1", "q", "a")]
        vs = [JudgeVerdict("i1", "j", "PASS")]
        rep = calibrate(r, items, vs, {"i1": Annotation("i1", "PASS")})
        rep.grade = grade
        return rep

    def test_append_and_history(self):
        led = Ledger()
        led.append(self._report("A"))
        led.append(self._report("B"))
        self.assertEqual(len(led), 2)
        self.assertEqual(led.history_grade("t"), ["A", "B"])

    def test_latest(self):
        led = Ledger()
        led.append(self._report("A"))
        self.assertEqual(led.latest().report.grade, "A")

    def test_empty(self):
        led = Ledger()
        self.assertIsNone(led.latest())

    def test_to_jsonl(self):
        led = Ledger()
        led.append(self._report("A"))
        self.assertEqual(led.to_jsonl().count("\n"), 0)

    def test_stats(self):
        led = Ledger()
        led.append(self._report("A"))
        st = led.stats()
        self.assertEqual(st["total"], 1)

    def test_by_rubric(self):
        led = Ledger()
        led.append(self._report("A"))
        self.assertEqual(len(led.by_rubric("t")), 1)

    def test_digest_stable(self):
        led = Ledger()
        a = led.append(self._report("A"))
        b = led.append(self._report("A"))
        # 两次 run_id 不同 -> digest 不同
        self.assertNotEqual(a.digest, b.digest)


if __name__ == "__main__":
    unittest.main()
