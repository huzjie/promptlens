# 06_krippendorff_alpha

06: 多评价者的 Krippendorff alpha（含缺失值处理）。

## 运行

```bash
python examples/06_krippendorff_alpha.py
```

## 源码

```python
"""06: 多评价者的 Krippendorff alpha（含缺失值处理）。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.agreement import krippendorff_alpha


def main() -> None:
    a = krippendorff_alpha([["PASS", "PASS", "PASS"], ["FAIL", "FAIL", "FAIL"]])
    _bootstrap.check(a.value > 0.99, "三人完全一致 alpha=%.3f" % a.value)
    b = krippendorff_alpha([["PASS", "FAIL"], ["FAIL", "PASS"]])
    _bootstrap.check(b.value < 0.1, "两人完全相反 alpha=%.3f" % b.value)
    c = krippendorff_alpha([["PASS", "PASS"], ["FAIL", None]])
    _bootstrap.check(c.value > 0.9, "缺失值不拉低一致度 alpha=%.3f" % c.value)
    print("done")


if __name__ == "__main__":
    main()
```
