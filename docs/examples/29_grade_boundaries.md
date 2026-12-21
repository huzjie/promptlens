# 29_grade_boundaries

29: 评级阈值的边界。

## 运行

```bash
python examples/29_grade_boundaries.py
```

## 源码

```python
"""29: 评级阈值的边界。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.engine import calibrate
from promptlens.contract.models import Annotation, Item, JudgeVerdict, Rubric
from promptlens.rubric.loader import RubricCatalog
import os

CONFIGS = os.path.join(_bootstrap.ROOT, "configs")


def main() -> None:
    rubric = RubricCatalog(CONFIGS).get("strict-boolean")
    items = [Item("i%d" % n, "q", "a") for n in range(4)]
    gold = {("i%d" % n): Annotation("i%d" % n, v)
            for n, v in enumerate(["PASS", "FAIL", "PASS", "FAIL"])}

    perfect = [JudgeVerdict("i%d" % n, "j", v)
               for n, v in enumerate(["PASS", "FAIL", "PASS", "FAIL"])]
    _bootstrap.check(calibrate(rubric, items, perfect, gold).grade == "A",
                     "完全一致 -> A")

    # position_bias >= 0.5 直接 D，即使 kappa 是 1.0
    rep = calibrate(rubric, items, perfect, gold,
                    pairwise=[["A", "A"], ["A", "A"]])
    _bootstrap.check(rep.grade == "D", "位置偏差 >= 0.5 直接降 D")
    print("done")


if __name__ == "__main__":
    main()
```
