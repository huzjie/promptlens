# 07_position_bias_probe

07: 位置偏差探针 —— A/B 对调后结论翻转的比例。

## 运行

```bash
python examples/07_position_bias_probe.py
```

## 源码

```python
"""07: 位置偏差探针 —— A/B 对调后结论翻转的比例。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.bias import position_bias


def main() -> None:
    # 好裁判：正序判 A，换位后判 B（因为真 A 现在在 B 位）
    good = position_bias(["A", "A", "B", "TIE"], ["B", "B", "A", "TIE"])
    _bootstrap.check(good == 0.0, "稳定裁判位置偏差 0")
    # 弱裁判：永远判 A（第一个位置）
    bad = position_bias(["A", "A", "A", "B"], ["A", "A", "A", "A"])
    _bootstrap.check(bad >= 0.5, "位置偏好裁判偏差 %.2f" % bad)
    print("done")


if __name__ == "__main__":
    main()
```
