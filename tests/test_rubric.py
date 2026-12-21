import os
import tempfile
import unittest

from tests.helpers import sample_rubric
from promptlens.contract.errors import RubricError
from promptlens.contract.models import Item
from promptlens.rubric.lint import lint_rubric
from promptlens.rubric.loader import RubricCatalog, load_rubric, load_rubric_file
from promptlens.rubric.prompts import build_judge_prompt, build_pairwise_prompt

CONFIGS = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "configs")


class TestLoader(unittest.TestCase):
    def test_load_dict(self):
        r = load_rubric({
            "id": "t", "title": "T",
            "dimensions": [{"key": "a", "kind": "boolean", "weight": 1,
                            "description": "d"}],
        })
        self.assertEqual(r.id, "t")
        self.assertEqual(len(r.dimensions), 1)

    def test_missing_id(self):
        with self.assertRaises(RubricError):
            load_rubric({"dimensions": [{"key": "a"}]})

    def test_empty_dimensions(self):
        with self.assertRaises(RubricError):
            load_rubric({"id": "t", "dimensions": []})

    def test_dimension_without_key(self):
        with self.assertRaises(RubricError):
            load_rubric({"id": "t", "dimensions": [{"title": "x"}]})

    def test_weights_normalized(self):
        r = load_rubric({
            "id": "t",
            "dimensions": [
                {"key": "a", "weight": 2, "kind": "boolean", "description": "d"},
                {"key": "b", "weight": 2, "kind": "numeric", "description": "d"},
            ],
        })
        # 2:2 -> 各自 0.5
        self.assertAlmostEqual(r.dimensions[0].weight, 0.5)
        self.assertAlmostEqual(r.dimensions[1].weight, 0.5)
        self.assertAlmostEqual(
            sum(d.weight for d in r.dimensions), 1.0)

    def test_all_critical_ok(self):
        # 全 critical 的最小评分表必须能加载（strict-boolean 就是这种）
        r = load_rubric({
            "id": "t",
            "dimensions": [{"key": "p", "kind": "boolean", "critical": True,
                            "description": "d"}],
        })
        self.assertEqual(r.dimensions[0].key, "p")

    def test_zero_weight_noncritical(self):
        with self.assertRaises(RubricError):
            load_rubric({
                "id": "t",
                "dimensions": [
                    {"key": "a", "weight": 0, "kind": "boolean", "description": "d"},
                    {"key": "b", "weight": 0, "kind": "boolean", "description": "d"},
                ],
            })

    def test_load_file_missing(self):
        with self.assertRaises(RubricError):
            load_rubric_file(os.path.join(CONFIGS, "_nope_.json"))

    def test_load_file_bad_json(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "bad.json")
            with open(p, "w", encoding="utf-8") as f:
                f.write("{not json")
            with self.assertRaises(RubricError):
                load_rubric_file(p)

    def test_catalog(self):
        cat = RubricCatalog(CONFIGS)
        self.assertIn("qa-correctness", cat.names())
        r = cat.get("qa-correctness")
        self.assertEqual(r.id, "qa-correctness")
        self.assertEqual(len(list(cat.all())), len(cat.names()))

    def test_catalog_missing_dir(self):
        cat = RubricCatalog(os.path.join(CONFIGS, "nope"))
        self.assertEqual(cat.names(), [])


class TestLint(unittest.TestCase):
    def test_clean(self):
        issues, ok = lint_rubric(sample_rubric())
        self.assertTrue(ok)
        self.assertEqual(issues, [])

    def test_no_description_or_examples(self):
        from promptlens.contract.models import Dimension, Rubric
        r = Rubric(id="t", title="t", dimensions=[
            Dimension("a", "A", description=""),
            Dimension("b", "B", description="d"),
        ])
        issues, ok = lint_rubric(r)
        self.assertFalse(ok)
        self.assertTrue(any("description" in i for i in issues))

    def test_examples_satisfy_description(self):
        from promptlens.contract.models import Dimension, Rubric
        r = Rubric(id="t", title="t", dimensions=[
            Dimension("a", "A", description="", examples=[{"input": "x",
                                                            "expected": "1"}]),
            Dimension("b", "B", description="d"),
        ])
        issues, ok = lint_rubric(r)
        self.assertTrue(ok, issues)

    def test_all_critical_multi_dim_warns(self):
        from promptlens.contract.models import Dimension, Rubric
        r = Rubric(id="t", title="t", dimensions=[
            Dimension("a", "A", description="d", critical=True),
            Dimension("b", "B", description="d", critical=True),
        ])
        issues, ok = lint_rubric(r)
        self.assertFalse(ok)

    def test_no_boolean_dim(self):
        from promptlens.contract.models import Dimension, Rubric
        r = Rubric(id="t", title="t", dimensions=[
            Dimension("a", "A", description="d", kind="numeric"),
        ])
        issues, ok = lint_rubric(r)
        self.assertFalse(ok)
        self.assertTrue(any("boolean" in i for i in issues))


class TestPrompts(unittest.TestCase):
    def test_judge_prompt(self):
        p = build_judge_prompt(sample_rubric(), Item("i", "问题?", "回答"))
        self.assertIn("评分纪律", p)
        self.assertIn("correct", p)
        self.assertIn("问题?", p)
        self.assertIn("回答", p)
        self.assertIn('"verdict"', p)

    def test_judge_prompt_with_reference(self):
        p = build_judge_prompt(sample_rubric(),
                               Item("i", "q", "a", reference="参考要点"))
        self.assertIn("参考要点", p)

    def test_judge_prompt_extra(self):
        p = build_judge_prompt(sample_rubric(), Item("i", "q", "a"),
                               extra="只看安全性")
        self.assertIn("只看安全性", p)

    def test_pairwise_prompt(self):
        p = build_pairwise_prompt(sample_rubric(), "问", "A项", "B项")
        self.assertIn("winner", p)
        self.assertIn("A项", p)
        self.assertIn("B项", p)

    def test_pairwise_order_note(self):
        p = build_pairwise_prompt(sample_rubric(), "问", "A", "B",
                                  order_note="注意这是反序")
        self.assertIn("注意这是反序", p)


if __name__ == "__main__":
    unittest.main()
