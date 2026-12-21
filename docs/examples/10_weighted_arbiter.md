# 10_weighted_arbiter

10: 加权仲裁 —— 强裁判压过弱多数。

## 运行

```bash
python examples/10_weighted_arbiter.py
```

## 源码

```python
"""10: 加权仲裁 —— 强裁判压过弱多数。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.arbiter import adjudicate, adjudicate_all
from promptlens.contract.models import JudgeVerdict


def main() -> None:
    vs = [JudgeVerdict("i1", "weak_a", "PASS"),
          JudgeVerdict("i1", "weak_b", "PASS"),
          JudgeVerdict("i1", "strong", "FAIL")]
    naive = adjudicate(vs)                      # 一人一票 -> PASS
    weighted = adjudicate(vs, {"weak_a": 0.2, "weak_b": 0.2, "strong": 0.8})
    _bootstrap.check(naive == "PASS", "朴素多数票 -> PASS")
    _bootstrap.check(weighted == "FAIL", "加权后强裁判胜出 -> FAIL")

    tie = [JudgeVerdict("i", "a", "PASS"), JudgeVerdict("i", "b", "FAIL")]
    _bootstrap.check(adjudicate(tie) == "ABSTAIN", "平票 -> ABSTAIN（不猜）")
    all_v = adjudicate_all(vs + tie)
    _bootstrap.check(all_v["i1"] == "PASS" and all_v["i"] == "ABSTAIN", "分组仲裁")
    print("done")


if __name__ == "__main__":
    main()
```
