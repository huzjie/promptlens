"""report —— 第 4 层: 报告渲染（文本 / Markdown / JSON / HTML 看板）。"""

from .text import render_text  # noqa: F401
from .markdown import render_markdown  # noqa: F401
from .html import render_html  # noqa: F401

__all__ = ["render_text", "render_markdown", "render_html"]
