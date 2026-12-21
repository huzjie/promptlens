# 05_kappa_vs_raw

05: raw 一致率会被「全判 PASS」刷高，kappa 不会。

## 运行

```bash
python examples/05_kappa_vs_raw.py
```

## 源码

```python
"""05: raw 一致率会被「全判 PASS」刷高，kappa 不会。"""
import _bootstrap  # noqa: F401
from promptlens.annotate.stats import cohen_kappa, raw_agreement


def main() -> None:
    gold = ["PASS", "PASS", "FAIL", "FAIL", "PASS", "PASS"]
    lazy_judge = ["PASS"] * 6
    ra, _ = raw_agreement(gold, lazy_judge)
    k = cohen_kappa(gold, lazy_judge)
    _bootstrap.check(ra > 0.6, "懒惰裁判的 raw 一致率 %.2f 看起来很高" % ra)
    _bootstrap.check(k.value < 0.4, "kappa 只有 %.2f，识破了懒惰裁判" % k.value)
    print("done")


if __name__ == "__main__":
    main()
```
