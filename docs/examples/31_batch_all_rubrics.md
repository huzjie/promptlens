# 31_batch_all_rubrics

31: 批量校准 —— 24 份评分表跑同一数据集，按评级排序。

## 运行

```bash
python examples/31_batch_all_rubrics.py
```

## 源码

```python
"""31: 批量校准 —— 24 份评分表跑同一数据集，按评级排序。"""
import os
import _bootstrap  # noqa: F401
from promptlens.calibrate.batch import batch_summary, worst_first
from promptlens.calibrate.engine import calibrate
from promptlens.contract.models import Annotation, Item, JudgeVerdict
from promptlens.rubric.loader import RubricCatalog

CONFIGS = os.path.join(_bootstrap.ROOT, "configs")

ITEMS = [Item("i%d" % n, "q", "a") for n in range(4)]
VERDICTS = [JudgeVerdict("i%d" % n, "j", v)
            for n, v in enumerate(["PASS", "FAIL", "PASS", "FAIL"])]
GOLD = {("i%d" % n): Annotation("i%d" % n, v)
        for n, v in enumerate(["PASS", "FAIL", "PASS", "FAIL"])}


def main() -> None:
    cat = RubricCatalog(CONFIGS)
    reports = {}
    for name in cat.names():
        reports[name] = calibrate(cat.get(name), ITEMS, VERDICTS, GOLD)
    s = batch_summary(reports)
    _bootstrap.check(s["count"] == len(cat.names()),
                     "批量跑了 %d 份评分表" % s["count"])
    ordered = worst_first(reports)
    _bootstrap.check(len(ordered) == s["count"], "worst_first 排序完整")
    print("  评级分布:", s["grades"], " 平均 kappa:", s["mean_kappa"])
    print("done")


if __name__ == "__main__":
    main()
```
