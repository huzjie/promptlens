# 17_confusion_metrics

17: 混淆矩阵 + 精确率/召回率/F1。

## 运行

```bash
python examples/17_confusion_metrics.py
```

## 源码

```python
"""17: 混淆矩阵 + 精确率/召回率/F1。"""
import _bootstrap  # noqa: F401
from promptlens.annotate.confusion import binary_report, class_balance


def main() -> None:
    truth = ["PASS", "PASS", "FAIL", "FAIL", "PASS"]
    pred = ["PASS", "FAIL", "FAIL", "PASS", "PASS"]
    r = binary_report(truth, pred)
    _bootstrap.check(r["tp"] == 2 and r["fn"] == 1 and r["tn"] == 1 and r["fp"] == 1,
                     "混淆矩阵正确 tp=2 fn=1 tn=1 fp=1")
    _bootstrap.check(abs(r["precision"] - 2 / 3) < 1e-3, "precision=%.3f" % r["precision"])
    _bootstrap.check(abs(r["recall"] - 2 / 3) < 1e-3, "recall=%.3f" % r["recall"])
    bal = class_balance(truth)
    _bootstrap.check(abs(bal["PASS"] - 0.6) < 1e-3, "类别占比 PASS=%.2f" % bal["PASS"])
    print("done")


if __name__ == "__main__":
    main()
```
