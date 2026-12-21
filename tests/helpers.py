"""测试公共工具。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def sample_rubric():
    from promptlens.contract.models import Dimension, Rubric
    return Rubric(id="t", title="测试评分表", version="1.0.0",
                  dimensions=[
                      Dimension("correct", "正确", "能否正确回答问题",
                                weight=2.0, kind="boolean", critical=True),
                      Dimension("complete", "完整", "是否覆盖所有要点",
                                weight=1.0, kind="numeric", scale_max=5),
                      Dimension("concise", "简洁", "是否没有废话",
                                weight=1.0, kind="numeric", scale_max=5),
                  ])
