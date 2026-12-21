# 02_rubric_load_lint

02: 加载评分表 + lint。

## 运行

```bash
python examples/02_rubric_load_lint.py
```

## 源码

```python
"""02: 加载评分表 + lint。"""
import os
import _bootstrap  # noqa: F401
from promptlens.rubric.loader import RubricCatalog, load_rubric_file
from promptlens.rubric.lint import lint_rubric

CONFIGS = os.path.join(_bootstrap.ROOT, "configs")


def main() -> None:
    cat = RubricCatalog(CONFIGS)
    _bootstrap.check(len(cat.names()) >= 10, "configs 下至少 10 份预设")
    bad = 0
    for name in cat.names():
        r = cat.get(name)
        issues, ok = lint_rubric(r)
        if not ok:
            bad += 1
            print("  ", name, issues)
    _bootstrap.check(bad == 0, "全部预设 lint 通过")
    r = load_rubric_file(os.path.join(CONFIGS, "qa-correctness.json"))
    _bootstrap.check(abs(sum(d.weight for d in r.dimensions if not d.critical) - 1.0) < 1e-6,
                     "非关键维度权重归一化到 1")
    print("done")


if __name__ == "__main__":
    main()
```
