# 28_drift_thresholds

28: 漂移阈值的边界行为。

## 运行

```bash
python examples/28_drift_thresholds.py
```

## 源码

```python
"""28: 漂移阈值的边界行为。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.drift import drift_report
from promptlens.contract.models import Agreement, CalibrationReport


def _r(k, ab=0.0, pf=0, n=20):
    r = CalibrationReport(rubric_id="rb", n_items=n, parse_failures=pf)
    r.agreements["kappa"] = Agreement("cohen_kappa", k, n)
    r.agreements["abstain_rate"] = Agreement("abstain_rate", ab, n)
    return r


def main() -> None:
    _bootstrap.check(drift_report(_r(0.8), _r(0.71))["level"] == "ok",
                     "掉 0.09 < 阈值 0.10 -> ok")
    _bootstrap.check(drift_report(_r(0.8), _r(0.70))["level"] == "warn",
                     "恰好掉 0.10 -> warn")
    _bootstrap.check(drift_report(_r(0.8), _r(0.70, ab=0.10))["level"] == "critical",
                     "kappa 掉 + abstain 升 -> critical")
    _bootstrap.check(drift_report(_r(0.8), _r(0.8, pf=1))["level"] == "warn",
                     "解析失败率 0.05 正好到阈值 -> warn 边界")
    print("done")


if __name__ == "__main__":
    main()
```
