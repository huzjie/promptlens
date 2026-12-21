# 30_full_demo_pipeline

30: 全流程 —— 评分表 → 解析 → 校准 → 仲裁 → 漂移 → 报告。

## 运行

```bash
python examples/30_full_demo_pipeline.py
```

## 源码

```python
"""30: 全流程 —— 评分表 → 解析 → 校准 → 仲裁 → 漂移 → 报告。"""
import _bootstrap  # noqa: F401
from promptlens.annotate.parser import parse_judge_json
from promptlens.calibrate.arbiter import adjudicate_all
from promptlens.calibrate.drift import drift_report
from promptlens.calibrate.engine import calibrate
from promptlens.contract.models import Item, JudgeVerdict
from promptlens.examples_data import demo_report
from promptlens.report.markdown import render_markdown


def main() -> None:
    rubric, items, verdicts, gold = demo_report()
    rep = calibrate(rubric, items, verdicts, gold)
    _bootstrap.check(rep.n_items == 8, "8 条样本")

    # 模拟一条模型原始输出 → 解析 → 变成 JudgeVerdict
    raw = '```json\n{"verdict":"PASS","scores":{"correct":1},"confidence":0.9}\n```'
    parsed = parse_judge_json(raw)
    v = JudgeVerdict("i1", "judge_a", parsed["verdict"],
                     confidence=parsed["confidence"])
    _bootstrap.check(v.parse_ok and v.verdict == "PASS", "解析链路打通")

    arb = adjudicate_all(verdicts)
    _bootstrap.check(len(arb) == 8, "仲裁了 8 条")

    d = drift_report(rep, rep)
    _bootstrap.check(d["level"] == "ok", "自己比自己无漂移")

    md = render_markdown(rep)
    _bootstrap.check(md.startswith("# promptlens"), "Markdown 报告可渲染")
    print("done")


if __name__ == "__main__":
    main()
```
