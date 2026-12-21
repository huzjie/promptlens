# 19_diff_reports

19: 两份校准报告的差异（delta + 方向判断）。

## 运行

```bash
python examples/19_diff_reports.py
```

## 源码

```python
"""19: 两份校准报告的差异（delta + 方向判断）。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.diff import diff_reports, summarize
from promptlens.calibrate.engine import calibrate
from promptlens.contract.models import Annotation, Item, JudgeVerdict
from promptlens.examples_data import demo_rubric

RUBRIC = demo_rubric()
ITEMS = [Item("i%d" % n, "q", "a") for n in range(4)]
GOLD = {("i%d" % n): Annotation("i%d" % n, v)
        for n, v in enumerate(["PASS", "FAIL", "PASS", "FAIL"])}


def _run(labels):
    vs = [JudgeVerdict("i%d" % n, "j", v) for n, v in enumerate(labels)]
    return calibrate(RUBRIC, ITEMS, vs, GOLD)


def main() -> None:
    prev = _run(["PASS", "FAIL", "PASS", "FAIL"])     # 完美
    cur = _run(["PASS", "PASS", "FAIL", "FAIL"])      # 退化了
    d = diff_reports(prev, cur)
    _bootstrap.check("kappa" in d["worse"], "kappa 被标为变差")
    _bootstrap.check(d["grade"][0] == "A" and d["grade"][1] == "D", "评级 A -> D")
    print(" ", summarize(d))
    print("done")


if __name__ == "__main__":
    main()
```
