# 08_verbosity_collapse

08: 长度偏差 + 分数坍缩。

## 运行

```bash
python examples/08_verbosity_collapse.py
```

## 源码

```python
"""08: 长度偏差 + 分数坍缩。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.bias import score_collapse, verbosity_bias
from promptlens.contract.models import JudgeVerdict


def main() -> None:
    vs = [JudgeVerdict("i%d" % i, "j", "PASS", score=float(i + 1)) for i in range(4)]
    vb = verbosity_bias(vs, {"i0": 10, "i1": 20, "i2": 30, "i3": 40})
    _bootstrap.check(vb > 0.99, "长度每增 10 分涨 1 -> |r|=%.3f" % vb)

    flat = [JudgeVerdict("i%d" % i, "j", "PASS", score=4.0) for i in range(5)]
    sc = score_collapse(flat)
    _bootstrap.check(sc == 1.0, "全给 4.0 分 -> 分数坍缩 %.2f" % sc)
    print("done")


if __name__ == "__main__":
    main()
```
