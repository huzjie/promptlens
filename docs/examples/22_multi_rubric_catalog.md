# 22_multi_rubric_catalog

22: 遍历 24 份预设评分表，统计维度/权重分布。

## 运行

```bash
python examples/22_multi_rubric_catalog.py
```

## 源码

```python
"""22: 遍历 24 份预设评分表，统计维度/权重分布。"""
import os
import _bootstrap  # noqa: F401
from promptlens.rubric.loader import RubricCatalog

CONFIGS = os.path.join(_bootstrap.ROOT, "configs")


def main() -> None:
    cat = RubricCatalog(CONFIGS)
    names = cat.names()
    _bootstrap.check(len(names) >= 20, "至少 20 份预设 (%d)" % len(names))
    kinds = {}
    crit_total = 0
    for name in names:
        r = cat.get(name)
        for d in r.dimensions:
            kinds[d.kind] = kinds.get(d.kind, 0) + 1
            crit_total += 1 if d.critical else 0
    _bootstrap.check(kinds.get("boolean", 0) > 0, "有 boolean 维度")
    _bootstrap.check(crit_total > 10, "critical 维度数 %d" % crit_total)
    print("  维度类型分布:", kinds)
    print("done")


if __name__ == "__main__":
    main()
```
