import unittest

from tests.helpers import sample_rubric
from promptlens.calibrate.agreement import (
    judge_vs_gold, krippendorff_alpha, per_judge_agreement,
)
from promptlens.calibrate.arbiter import (
    adjudicate, adjudicate_all, jury_agreement, weights_from_agreement,
)
from promptlens.calibrate.bias import (
    bias_summary, position_bias, score_collapse, verbosity_bias,
)
from promptlens.calibrate.drift import drift_report
from promptlens.calibrate.engine import calibrate
from promptlens.contract.models import (
    Agreement, Annotation, CalibrationReport, Item, JudgeVerdict,
)


def _gold(pairs):
    return {i: Annotation(i, v) for i, v in pairs}


class TestAgreement(unittest.TestCase):
    def test_judge_vs_gold_perfect(self):
        vs = [JudgeVerdict("i1", "j", "PASS"), JudgeVerdict("i2", "j", "FAIL")]
        out = judge_vs_gold(vs, _gold([("i1", "PASS"), ("i2", "FAIL")]))
        self.assertEqual(out["kappa"].value, 1.0)

    def test_judge_vs_gold_empty(self):
        out = judge_vs_gold([], _gold([("i1", "PASS")]))
        self.assertEqual(out["kappa"].n, 0)

    def test_judge_filter(self):
        vs = [JudgeVerdict("i1", "a", "PASS"), JudgeVerdict("i2", "b", "FAIL")]
        out = judge_vs_gold(vs, _gold([("i1", "PASS"), ("i2", "PASS")]), judge="a")
        self.assertEqual(out["raw"].n, 1)

    def test_abstain_rate(self):
        vs = [JudgeVerdict("i1", "j", "ABSTAIN"), JudgeVerdict("i2", "j", "PASS")]
        out = judge_vs_gold(vs, _gold([("i1", "PASS"), ("i2", "PASS")]))
        self.assertEqual(out["abstain_rate"].value, 0.5)

    def test_per_judge(self):
        # 每个 judge 至少要有 2 个可比的 PASS/FAIL 对，kappa 才有意义
        vs = [JudgeVerdict("i1", "a", "PASS"), JudgeVerdict("i2", "a", "FAIL"),
              JudgeVerdict("i1", "b", "FAIL"), JudgeVerdict("i2", "b", "PASS")]
        g = _gold([("i1", "PASS"), ("i2", "FAIL")])
        pj = per_judge_agreement(vs, g)
        self.assertEqual(set(pj), {"a", "b"})
        self.assertEqual(pj["a"]["kappa"].value, 1.0)
        self.assertLess(pj["b"]["kappa"].value, 1.0)

    def test_alpha_unanimous(self):
        a = krippendorff_alpha([["PASS", "PASS"], ["FAIL", "FAIL"]])
        self.assertAlmostEqual(a.value, 1.0, places=2)

    def test_alpha_split(self):
        a = krippendorff_alpha([["PASS", "FAIL"], ["FAIL", "PASS"]])
        self.assertLess(a.value, 0.0)

    def test_alpha_empty(self):
        a = krippendorff_alpha([])
        self.assertEqual(a.n, 0)

    def test_alpha_single_rater(self):
        a = krippendorff_alpha([["PASS"], ["FAIL"]])
        self.assertEqual(a.n, 0)

    def test_alpha_missing(self):
        a = krippendorff_alpha([["PASS", "PASS"], ["FAIL", None]])
        self.assertGreater(a.value, 0.9)


class TestBias(unittest.TestCase):
    def test_position_consistent(self):
        self.assertEqual(position_bias(["A", "B"], ["B", "A"]), 0.0)

    def test_position_inconsistent(self):
        self.assertEqual(position_bias(["A", "A"], ["A", "A"]), 1.0)

    def test_position_tie(self):
        self.assertEqual(position_bias(["TIE"], ["TIE"]), 0.0)

    def test_position_empty(self):
        self.assertEqual(position_bias([], []), 0.0)

    def test_verbose_perfect(self):
        vs = [JudgeVerdict("i%d" % i, "j", "PASS", score=float(i))
              for i in range(4)]
        vb = verbosity_bias(vs, {"i0": 1, "i1": 2, "i2": 3, "i3": 4})
        self.assertAlmostEqual(vb, 1.0, places=2)

    def test_verbose_constant_length(self):
        vs = [JudgeVerdict("i%d" % i, "j", "PASS", score=float(i))
              for i in range(4)]
        vb = verbosity_bias(vs, {k: 5 for k in ("i0", "i1", "i2", "i3")})
        self.assertEqual(vb, 0.0)

    def test_verbose_few_samples(self):
        vs = [JudgeVerdict("i1", "j", "PASS", score=1.0)]
        self.assertEqual(verbosity_bias(vs, {"i1": 10}), 0.0)

    def test_collapse(self):
        vs = [JudgeVerdict("i%d" % i, "j", "PASS", score=1.0) for i in range(3)]
        self.assertEqual(score_collapse(vs), 1.0)

    def test_collapse_spread(self):
        vs = [JudgeVerdict("i%d" % i, "j", "PASS", score=float(i))
              for i in range(4)]
        self.assertEqual(score_collapse(vs), 0.25)

    def test_collapse_empty(self):
        self.assertEqual(score_collapse([]), 0.0)

    def test_bias_summary(self):
        vs = [JudgeVerdict("i1", "j", "PASS", score=1.0)]
        b = bias_summary(vs, {"i1": 10}, (["A"], ["A"]))
        self.assertEqual(b["position_bias"], 1.0)
        self.assertEqual(b["score_collapse"], 1.0)
        self.assertIn("verbosity_bias", b)


class TestArbiter(unittest.TestCase):
    def test_weighted_overrides_majority(self):
        vs = [JudgeVerdict("i", "w1", "PASS"), JudgeVerdict("i", "w2", "PASS"),
              JudgeVerdict("i", "s", "FAIL")]
        self.assertEqual(adjudicate(vs, {"w1": 0.2, "w2": 0.2, "s": 0.8}), "FAIL")

    def test_tie_abstain(self):
        vs = [JudgeVerdict("i", "a", "PASS"), JudgeVerdict("i", "b", "FAIL")]
        self.assertEqual(adjudicate(vs), "ABSTAIN")

    def test_all_abstain(self):
        vs = [JudgeVerdict("i", "a", "ABSTAIN")]
        self.assertEqual(adjudicate(vs), "ABSTAIN")

    def test_empty(self):
        self.assertEqual(adjudicate([]), "ABSTAIN")

    def test_zero_weight_ignored(self):
        vs = [JudgeVerdict("i", "a", "PASS"), JudgeVerdict("i", "b", "FAIL")]
        self.assertEqual(adjudicate(vs, {"a": 0, "b": 1}), "FAIL")

    def test_adjudicate_all(self):
        vs = [JudgeVerdict("i1", "j", "PASS"), JudgeVerdict("i1", "k", "PASS"),
              JudgeVerdict("i2", "j", "FAIL")]
        out = adjudicate_all(vs)
        self.assertEqual(out["i1"], "PASS")
        self.assertEqual(out["i2"], "FAIL")

    def test_weights_from_agreement(self):
        pj = {"a": {"kappa": Agreement("cohen_kappa", 0.8, 4)},
              "b": {"kappa": Agreement("cohen_kappa", -0.5, 4)}}
        w = weights_from_agreement(pj)
        self.assertEqual(w["a"], 0.8)
        self.assertEqual(w["b"], 0.0)

    def test_weights_missing_kappa(self):
        w = weights_from_agreement({"a": {}})
        self.assertEqual(w["a"], 1.0)

    def test_jury_agreement(self):
        vs = [JudgeVerdict("i1", "a", "PASS"), JudgeVerdict("i1", "b", "PASS"),
              JudgeVerdict("i2", "a", "PASS"), JudgeVerdict("i2", "b", "FAIL"),
              JudgeVerdict("i3", "a", "PASS")]
        st = jury_agreement(vs)
        self.assertEqual(st["unanimous"], 1)
        self.assertEqual(st["split"], 1)
        self.assertEqual(st["single"], 1)


class TestDrift(unittest.TestCase):
    def _rep(self, kappa, n=20, pf=0, ab=0.0):
        r = CalibrationReport(rubric_id="rb", n_items=n, parse_failures=pf)
        r.agreements["kappa"] = Agreement("cohen_kappa", kappa, n)
        r.agreements["abstain_rate"] = Agreement("abstain_rate", ab, n)
        return r

    def test_ok(self):
        d = drift_report(self._rep(0.80), self._rep(0.78))
        self.assertEqual(d["level"], "ok")

    def test_warn(self):
        d = drift_report(self._rep(0.80), self._rep(0.60))
        self.assertEqual(d["level"], "warn")
        self.assertTrue(d["alerts"])

    def test_critical(self):
        d = drift_report(self._rep(0.80), self._rep(0.58, pf=4, ab=0.3))
        self.assertEqual(d["level"], "critical")

    def test_custom_limits(self):
        d = drift_report(self._rep(0.80), self._rep(0.72),
                         {"kappa_drop": 0.05})
        self.assertEqual(d["level"], "warn")

    def test_no_kappa(self):
        a = CalibrationReport(rubric_id="x", n_items=1)
        b = CalibrationReport(rubric_id="x", n_items=1)
        d = drift_report(a, b)
        self.assertEqual(d["level"], "ok")


class TestEngine(unittest.TestCase):
    def _setup(self, judge_labels):
        r = sample_rubric()
        items = [Item("i%d" % n, "q", "a") for n in range(len(judge_labels))]
        vs = [JudgeVerdict("i%d" % n, "j", v)
              for n, v in enumerate(judge_labels)]
        gold = _gold([("i%d" % n, v) for n, v in enumerate(
            ["PASS", "FAIL"] * (len(judge_labels) // 2))])
        return r, items, vs, gold

    def test_grade_a(self):
        r, items, vs, gold = self._setup(["PASS", "FAIL", "PASS", "FAIL"])
        rep = calibrate(r, items, vs, gold)
        self.assertEqual(rep.grade, "A")

    def test_grade_d_low_kappa(self):
        r, items, vs, gold = self._setup(["FAIL", "PASS", "FAIL", "PASS"])
        rep = calibrate(r, items, vs, gold)
        self.assertEqual(rep.grade, "D")

    def test_grade_d_position_bias(self):
        r, items, vs, gold = self._setup(["PASS", "FAIL", "PASS", "FAIL"])
        rep = calibrate(r, items, vs, gold, pairwise=[["A", "A"], ["A", "A"]])
        self.assertEqual(rep.grade, "D")

    def test_no_verdicts(self):
        r, items, _, gold = self._setup(["PASS"])
        rep = calibrate(r, items, [], gold)
        self.assertEqual(rep.grade, "D")
        self.assertTrue(any("没有" in n for n in rep.notes))

    def test_judge_filter_empty(self):
        r, items, vs, gold = self._setup(["PASS", "FAIL"])
        rep = calibrate(r, items, vs, gold, judge="nobody")
        self.assertEqual(rep.grade, "D")

    def test_no_gold_notes(self):
        r, items, vs, _ = self._setup(["PASS", "FAIL"])
        rep = calibrate(r, items, vs)
        self.assertTrue(any("未提供" in n for n in rep.notes))

    def test_parse_failures_counted(self):
        r = sample_rubric()
        items = [Item("i1", "q", "a")]
        vs = [JudgeVerdict("i1", "j", "PASS", parse_ok=False)]
        rep = calibrate(r, items, vs)
        self.assertEqual(rep.parse_failures, 1)

    def test_dimension_means(self):
        r = sample_rubric()
        items = [Item("i1", "q", "a"), Item("i2", "q", "a")]
        vs = [JudgeVerdict("i1", "j", "PASS", dimensions={"complete": 4}),
              JudgeVerdict("i2", "j", "PASS", dimensions={"complete": 2})]
        rep = calibrate(r, items, vs, _gold([("i1", "PASS"), ("i2", "PASS")]))
        self.assertEqual(rep.dimension_means["complete"], 3.0)

    def test_to_dict(self):
        r, items, vs, gold = self._setup(["PASS", "FAIL"])
        d = calibrate(r, items, vs, gold).to_dict()
        self.assertIn("agreements", d)
        self.assertIn("grade", d)


if __name__ == "__main__":
    unittest.main()
