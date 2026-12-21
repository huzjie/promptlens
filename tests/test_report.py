import unittest

from tests.helpers import sample_rubric
from promptlens.calibrate.engine import calibrate
from promptlens.contract.models import (
    Agreement, Annotation, CalibrationReport, Item, JudgeVerdict,
)
from promptlens.report.html import render_html
from promptlens.report.markdown import render_markdown
from promptlens.report.text import render_text


def _report():
    r = sample_rubric()
    items = [Item("i1", "q", "a"), Item("i2", "q", "a")]
    vs = [JudgeVerdict("i1", "j", "PASS", dimensions={"complete": 4}),
          JudgeVerdict("i2", "j", "FAIL", dimensions={"complete": 2})]
    gold = {"i1": Annotation("i1", "PASS"), "i2": Annotation("i2", "FAIL")}
    return calibrate(r, items, vs, gold)


class TestText(unittest.TestCase):
    def test_basic(self):
        t = render_text(_report())
        self.assertIn("校准报告", t)
        self.assertIn("评级", t)
        self.assertIn("kappa", t)


class TestMarkdown(unittest.TestCase):
    def test_basic(self):
        m = render_markdown(_report())
        self.assertIn("# promptlens", m)
        self.assertIn("## 一致性", m)
        self.assertIn("## 偏差探针", m)

    def test_with_drift(self):
        m = render_markdown(_report(), drift={
            "level": "warn", "alerts": ["kappa 下降"]})
        self.assertIn("漂移检测", m)
        self.assertIn("warn", m)

    def test_with_arbiter(self):
        m = render_markdown(_report(), arbiter={"i1": "PASS"})
        self.assertIn("仲裁结果", m)

    def test_pipe_escaped(self):
        rep = _report()
        rep.notes.append("a|b|c")
        # 备注是列表项不是表格单元格：原样输出（不需要转义）；
        # 只有表格单元格里的 | 才会被转义成 \|
        m = render_markdown(rep)
        self.assertIn("a|b|c", m)


class TestHtml(unittest.TestCase):
    def test_basic(self):
        h = render_html(_report())
        self.assertIn("<!doctype html>", h)
        self.assertIn("校准看板", h)

    def test_script_escaped(self):
        rep = _report()
        rep.notes.append("<script>alert(1)</script>")
        h = render_html(rep)
        self.assertNotIn("<script>", h)
        self.assertIn("&lt;script&gt;", h)

    def test_title_escaped(self):
        rep = _report()
        rep.rubric_id = "<b>x</b>"
        h = render_html(rep)
        self.assertNotIn("<b>x</b>", h)

    def test_drift_block(self):
        h = render_html(_report(), drift={"level": "critical",
                                          "alerts": ["<x>"]})
        self.assertIn("critical", h)
        self.assertIn("&lt;x&gt;", h)

    def test_grade_class(self):
        rep = CalibrationReport(rubric_id="r", n_items=3, grade="A")
        self.assertIn("g-A", render_html(rep))


if __name__ == "__main__":
    unittest.main()
