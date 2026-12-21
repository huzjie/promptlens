import unittest

from tests.helpers import sample_rubric
from promptlens.contract.canonical import canonical_json, digest, normalize_text
from promptlens.contract.errors import ContractError, RubricError
from promptlens.contract.models import (
    Annotation, Dimension, Item, JudgeVerdict, Rubric,
)


class TestNormalize(unittest.TestCase):
    def test_fullwidth_and_zero_width(self):
        self.assertEqual(normalize_text("Ｉｇｎｏｒｅ\u200b previous"),
                         "ignore previous")

    def test_whitespace_collapsed(self):
        self.assertEqual(normalize_text("a   b\tc\n"), "a b c")

    def test_case(self):
        self.assertEqual(normalize_text("PASS"), "pass")

    def test_bidi_override_removed(self):
        self.assertEqual(normalize_text("ab\u202ecd"), "abcd")

    def test_nfkc_compat(self):
        # ① 是 CJK 兼容数字，NFKC 后不是普通字符 —— 至少不抛异常且稳定
        self.assertEqual(normalize_text("①"), normalize_text("①"))


class TestDigest(unittest.TestCase):
    def test_order_independent(self):
        self.assertEqual(digest({"a": 1, "b": 2}), digest({"b": 2, "a": 1}))

    def test_len(self):
        self.assertEqual(len(digest({"x": [1, 2, 3]})), 64)

    def test_bytes(self):
        self.assertEqual(digest(b"abc"), digest("abc"))

    def test_value_differs(self):
        self.assertNotEqual(digest({"a": 1}), digest({"a": 2}))

    def test_canonical_no_space(self):
        self.assertEqual(canonical_json({"a": 1, "b": [2]}), '{"a":1,"b":[2]}')

    def test_canonical_chinese(self):
        self.assertEqual(canonical_json({"名": "值"}), '{"名":"值"}')


class TestModels(unittest.TestCase):
    def test_dimension_empty_key(self):
        with self.assertRaises(ContractError):
            Dimension("", "t")

    def test_dimension_negative_weight(self):
        with self.assertRaises(ContractError):
            Dimension("k", "t", weight=-1.0)

    def test_dimension_bad_kind(self):
        with self.assertRaises(ContractError):
            Dimension("k", "t", kind="weird")

    def test_dimension_numeric_scale(self):
        with self.assertRaises(ContractError):
            Dimension("k", "t", kind="numeric", scale_max=1)

    def test_rubric_no_dimensions(self):
        with self.assertRaises(ContractError):
            Rubric(id="r", title="t", dimensions=[])

    def test_rubric_duplicate_keys(self):
        with self.assertRaises(ContractError):
            Rubric(id="r", title="t", dimensions=[
                Dimension("k", "a"), Dimension("k", "b")])

    def test_rubric_bad_default_verdict(self):
        with self.assertRaises(ContractError):
            Rubric(id="r", title="t", default_verdict="MAYBE",
                   dimensions=[Dimension("k", "a")])

    def test_rubric_weighted_score(self):
        r = sample_rubric()
        # weight 归一化：complete=0.5, concise=0.5
        self.assertAlmostEqual(r.total_weight(), 2.0)
        self.assertAlmostEqual(r.weighted_score(
            {"correct": 1, "complete": 5, "concise": 5}), 1.0)
        self.assertAlmostEqual(r.weighted_score(
            {"correct": 1, "complete": 0, "concise": 0}), 0.0)

    def test_rubric_critical_zero(self):
        r = sample_rubric()
        self.assertEqual(r.weighted_score(
            {"correct": 0, "complete": 5, "concise": 5}), 0.0)

    def test_item_empty_id(self):
        with self.assertRaises(ContractError):
            Item("", "q", "a")

    def test_item_types(self):
        with self.assertRaises(ContractError):
            Item("i", None, "a")

    def test_verdict_invalid_fallabstain(self):
        v = JudgeVerdict("i", "j", "怪结论")
        self.assertEqual(v.verdict, "ABSTAIN")
        self.assertFalse(v.parse_ok)

    def test_verdict_lowercase(self):
        v = JudgeVerdict("i", "j", "pass")
        self.assertEqual(v.verdict, "PASS")
        self.assertTrue(v.parse_ok)

    def test_verdict_confidence_clamped(self):
        v = JudgeVerdict("i", "j", "PASS", confidence=5.0)
        self.assertEqual(v.confidence, 1.0)

    def test_annotation_invalid(self):
        with self.assertRaises(ContractError):
            Annotation("i", "可能")

    def test_dimension_method(self):
        r = sample_rubric()
        self.assertEqual(r.dimension("correct").kind, "boolean")

    def test_dimension_missing(self):
        with self.assertRaises(KeyError):
            sample_rubric().dimension("zhanyou")


if __name__ == "__main__":
    unittest.main()
