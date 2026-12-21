"""annotate —— 第 2 层: 解析裁判输出 + 人工标注 + 数据加载。"""

from .parser import parse_judge_json, parse_verdict, extract_json_block  # noqa: F401
from .datasets import load_items, load_verdicts, load_annotations  # noqa: F401
from .stats import cohen_kappa, raw_agreement, confusion_matrix  # noqa: F401

__all__ = [
    "parse_judge_json", "parse_verdict", "extract_json_block",
    "load_items", "load_verdicts", "load_annotations",
    "cohen_kappa", "raw_agreement", "confusion_matrix",
]
