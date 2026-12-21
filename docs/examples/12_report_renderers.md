# 12_report_renderers

12: 三种报告渲染（文本 / Markdown / HTML）与 XSS 转义。

## 运行

```bash
python examples/12_report_renderers.py
```

## 源码

```python
"""12: 三种报告渲染（文本 / Markdown / HTML）与 XSS 转义。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.engine import calibrate
from promptlens.report.html import render_html
from promptlens.report.markdown import render_markdown
from promptlens.report.text import render_text
from promptlens.examples_data import demo_report


def main() -> None:
    rubric, items, verdicts, gold = demo_report()
    rep = calibrate(rubric, items, verdicts, gold)
    rep.notes.append("<script>alert('xss')</script>")
    t = render_text(rep)
    m = render_markdown(rep)
    h = render_html(rep)
    _bootstrap.check("校准报告" in t and "# promptlens" in m, "文本与 Markdown 可渲染")
    _bootstrap.check("<script>alert" not in h and "&lt;script&gt;" in h,
                     "HTML 看板转义了注入的脚本")
    print("done")


if __name__ == "__main__":
    main()
```
