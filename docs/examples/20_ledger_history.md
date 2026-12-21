# 20_ledger_history

20: 校准账本 —— append-only 的审计记录。

## 运行

```bash
python examples/20_ledger_history.py
```

## 源码

```python
"""20: 校准账本 —— append-only 的审计记录。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.engine import calibrate
from promptlens.calibrate.ledger import Ledger
from promptlens.contract.models import Annotation, Item, JudgeVerdict
from promptlens.examples_data import demo_rubric

RUBRIC = demo_rubric()
ITEMS = [Item("i1", "q", "a"), Item("i2", "q", "a")]
GOLD = {"i1": Annotation("i1", "PASS"), "i2": Annotation("i2", "FAIL")}


def main() -> None:
    ledger = Ledger()
    for day, labels in (("d1", ["PASS", "FAIL"]), ("d2", ["PASS", "FAIL"]),
                        ("d3", ["FAIL", "PASS"])):
        vs = [JudgeVerdict("i%d" % (n + 1), "j", v) for n, v in enumerate(labels)]
        rep = calibrate(RUBRIC, ITEMS, vs, GOLD)
        ledger.append(rep, labels={"day": day})

    _bootstrap.check(len(ledger) == 3, "账本有 3 条记录")
    grades = ledger.history_grade(RUBRIC.id)
    _bootstrap.check(grades == ["A", "A", "D"], "评级历史 %s" % grades)
    jsonl = ledger.to_jsonl()
    _bootstrap.check(jsonl.count("\n") == 2, "JSONL 导出 3 行")
    st = ledger.stats()
    _bootstrap.check(st["total"] == 3, "统计 total=3")
    print("done")


if __name__ == "__main__":
    main()
```
