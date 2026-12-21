# 09_calibrate_end_to_end

09: 端到端校准 —— 两个裁判，一个好一个差。

## 运行

```bash
python examples/09_calibrate_end_to_end.py
```

## 源码

```python
"""09: 端到端校准 —— 两个裁判，一个好一个差。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.agreement import per_judge_agreement
from promptlens.calibrate.engine import calibrate
from promptlens.contract.models import JudgeVerdict
from promptlens.examples_data import demo_report


def main() -> None:
    rubric, items, verdicts, gold = demo_report()
    lengths = {it.id: len(it.response) for it in items}
    rep = calibrate(rubric, items, verdicts, gold, judge="judge_a", lengths=lengths)
    _bootstrap.check(rep.grade in ("A", "B"), "judge_a 评级 %s" % rep.grade)
    rep_b = calibrate(rubric, items, verdicts, gold, judge="judge_b", lengths=lengths)
    _bootstrap.check(rep_b.grade == "D", "judge_b 评级 %s（有长度偏好）" % rep_b.grade)
    pj = per_judge_agreement(verdicts, gold)
    ka = pj["judge_a"]["kappa"].value
    kb = pj["judge_b"]["kappa"].value
    _bootstrap.check(ka >= kb, "judge_a kappa %.2f >= judge_b %.2f" % (ka, kb))
    print("done")


if __name__ == "__main__":
    main()
```
