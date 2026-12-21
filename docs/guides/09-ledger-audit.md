# 如何用账本做评估审计

## 为什么需要账本

评估结果散落在各次运行里，出了问题（评级掉了）要能回溯：
「上一次评级是什么时候？从哪一版评分表开始的？」

## 用法

```python
from promptlens.calibrate.ledger import Ledger

ledger = Ledger()
ledger.append(report, labels={"date": "2026-12-21", "model": "v2"})
ledger.history_grade("qa-correctness")   # ['A', 'A', 'D']
ledger.stats()                           # {'total': 3, 'grades': {...}}
open("ledger.jsonl", "w").write(ledger.to_jsonl())
```

## 字段

| 字段 | 说明 |
|---|---|
| `run_id` | 唯一标识 |
| `timestamp` | 时间 |
| `digest` | 内容摘要（含 run_id） |
| `labels` | 任意标签（日期/模型版本等） |

## 与 drift 的关系

账本记录「历史上每一次」，drift 比较「最近两次」。
