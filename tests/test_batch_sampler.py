import unittest

from tests.helpers import sample_rubric
from promptlens.calibrate.batch import (
    batch_summary, calibrate_batch, worst_first,
)
from promptlens.calibrate.sampler import (
    deterministic_sample, stratified_sample, train_test_split,
)
from promptlens.contract.models import Annotation, Item, JudgeVerdict


def _ds():
    items = [Item("i%d" % n, "q", "a") for n in range(4)]
    vs = [JudgeVerdict("i%d" % n, "j", v)
          for n, v in enumerate(["PASS", "FAIL", "PASS", "FAIL"])]
    gold = {("i%d" % n): Annotation("i%d" % n, v)
            for n, v in enumerate(["PASS", "FAIL", "PASS", "FAIL"])}
    return items, vs, gold


class TestBatch(unittest.TestCase):
    def test_calibrate_batch(self):
        items, vs, gold = _ds()
        out = calibrate_batch([sample_rubric()], {"d1": (items, vs, gold)})
        self.assertIn("t", out)
        self.assertIn("d1", out["t"])
        self.assertEqual(out["t"]["d1"].grade, "A")

    def test_worst_first(self):
        reports = {}
        for name, grade in (("a", "A"), ("b", "C"), ("c", "D")):
            r = out_report(grade)
            reports[name] = r
        order = [k for k, _ in worst_first(reports)]
        self.assertEqual(order[0], "c")

    def test_summary(self):
        reports = {"a": out_report("A"), "b": out_report("D")}
        s = batch_summary(reports)
        self.assertEqual(s["count"], 2)
        self.assertEqual(s["grades"]["A"], 1)


def out_report(grade):
    from promptlens.calibrate.engine import calibrate
    items, vs, gold = _ds()
    rep = calibrate(sample_rubric(), items, vs, gold)
    rep.grade = grade
    return rep


class TestSampler(unittest.TestCase):
    def _items(self, n=10):
        return [Item("i%02d" % i, "q", "a") for i in range(n)]

    def test_sample_size(self):
        items = self._items()
        self.assertEqual(len(deterministic_sample(items, 3)), 3)

    def test_deterministic(self):
        items = self._items()
        a = [i.id for i in deterministic_sample(items, 5, seed="x")]
        b = [i.id for i in deterministic_sample(items, 5, seed="x")]
        self.assertEqual(a, b)

    def test_seed_changes_order(self):
        items = self._items(20)
        a = [i.id for i in deterministic_sample(items, 5, seed="a")]
        b = [i.id for i in deterministic_sample(items, 5, seed="b")]
        self.assertNotEqual(a, b)

    def test_n_larger_than_len(self):
        items = self._items(3)
        self.assertEqual(len(deterministic_sample(items, 10)), 3)

    def test_n_zero(self):
        self.assertEqual(len(deterministic_sample(self._items(), 0)), 0)

    def test_split(self):
        items = self._items(10)
        tr, te = train_test_split(items, 0.8)
        self.assertEqual((len(tr), len(te)), (8, 2))

    def test_split_no_overlap(self):
        items = self._items(10)
        tr, te = train_test_split(items, 0.5)
        self.assertEqual(len({i.id for i in tr} | {i.id for i in te}), 10)

    def test_stratified(self):
        rows = [{"id": "a%d" % i, "g": "x"} for i in range(4)] + \
               [{"id": "b%d" % i, "g": "y"} for i in range(4)]
        picked = stratified_sample(rows, 2, "g")
        self.assertEqual(len(picked), 4)
        self.assertEqual(len([r for r in picked if r["g"] == "x"]), 2)

    def test_stratified_empty(self):
        self.assertEqual(stratified_sample([], 2, "g"), [])

    def test_dict_items(self):
        rows = [{"id": "x%d" % i} for i in range(5)]
        self.assertEqual(len(deterministic_sample(rows, 2)), 2)


if __name__ == "__main__":
    unittest.main()
