"""evals —— 旁路层: 自检(check) 与对抗语料评估。

旁路层的含义: 它**可以** import 生产层, 但生产层**不得** import 它。
这条规则由 tools/check_layers.py 强制。
"""

from .checks import run_all_checks, run_doctor  # noqa: F401

__all__ = ["run_all_checks", "run_doctor"]
