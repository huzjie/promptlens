# 11_drift_detection

11: 漂移检测 —— 两个快照一比，kappa 掉了多少。

## 运行

```bash
python examples/11_drift_detection.py
```

## 源码

```python
"""11: 漂移检测 —— 两个快照一比，kappa 掉了多少。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.drift import drift_report
from promptlens.contract.models import Agreement, CalibrationReport


def _rep(kappa: float, n: int = 20, pf: int = 0, ab: float = 0.0) -> CalibrationReport:
    r = CalibrationReport(rubric_id="rb", n_items=n, parse_failures=pf)
    r.agreements["kappa"] = Agreement("cohen_kappa", kappa, n)
    r.agreements["abstain_rate"] = Agreement("abstain_rate", ab, n)
    return r


def main() -> None:
    ok = drift_report(_rep(0.82), _rep(0.80))
    _bootstrap.check(ok["level"] == "ok", "小幅波动 -> ok")
    warn = drift_report(_rep(0.82), _rep(0.62))
    _bootstrap.check(warn["level"] == "warn", "kappa 掉 0.2 -> warn")
    crit = drift_report(_rep(0.82), _rep(0.60, pf=5, ab=0.3))
    _bootstrap.check(crit["level"] == "critical", "多项同时掉 -> critical")
    print(crit["alerts"])
    print("done")


if __name__ == "__main__":
    main()
```
