# 配方 4：三种报告怎么选

| 场景 | 用哪个 |
|---|---|
| 终端里看一眼 | `render_text` |
| 贴进 PR / issue | `render_markdown` |
| 给团队看 / 存档 | `render_html` |

```python
from promptlens.report.html import render_html
html = render_html(report, per_judge=..., drift=...)
```

HTML 看板里的所有内容（含裁判 rationale、notes）都经过 `html.escape` ——
模型输出不可信，不转义就是 XSS。
