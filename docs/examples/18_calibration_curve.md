# 18_calibration_curve

18: 置信度校准曲线 + ECE。

## 运行

```bash
python examples/18_calibration_curve.py
```

## 源码

```python
"""18: 置信度校准曲线 + ECE。"""
import _bootstrap  # noqa: F401
from promptlens.annotate.calibration_curve import (
    calibration_curve, confidence_is_constant,
)


def main() -> None:
    # 完美校准：置信 0.9 的都对，置信 0.1 的都错
    perfect = [{"confidence": 0.9, "correct": True} for _ in range(9)] + \
              [{"confidence": 0.1, "correct": False} for _ in range(1)]
    c = calibration_curve(perfect)
    _bootstrap.check(c["ece"] < 0.11, "完美校准的 ECE 很小 (%.3f)" % c["ece"])

    # 过度自信：置信 0.9 但只有一半对
    over = [{"confidence": 0.9, "correct": i % 2 == 0} for i in range(10)]
    c2 = calibration_curve(over)
    # conf=0.9, acc=0.5 -> |0.5-0.9| = 0.4
    _bootstrap.check(c2["ece"] >= 0.39, "过度自信 ECE 约 0.4 (%.3f)" % c2["ece"])
    _bootstrap.check(confidence_is_constant(over), "常数 confidence 被识别")
    print("done")


if __name__ == "__main__":
    main()
```
