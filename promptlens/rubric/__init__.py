"""rubric —— 第 1 层: 评分表加载、校验与提示词构建。

只依赖 contract 层。
"""

from .loader import load_rubric, load_rubric_file, RubricCatalog  # noqa: F401
from .prompts import build_judge_prompt, build_pairwise_prompt  # noqa: F401
from .lint import lint_rubric  # noqa: F401

__all__ = [
    "load_rubric", "load_rubric_file", "RubricCatalog",
    "build_judge_prompt", "build_pairwise_prompt", "lint_rubric",
]
