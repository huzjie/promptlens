# 如何做批量评估（多评分表 × 多数据集）

一次评估往往要覆盖多种任务：问答、摘要、代码评审……

## CLI

```bash
python -m promptlens batch \
  --items data/items.jsonl --verdicts data/verdicts.jsonl --gold data/gold.jsonl
```

输出：
```json
{"count": 24, "grades": {"A": 3, "B": 8, "D": 13}, "mean_kappa": 0.42}
```

## Python

```python
from promptlens.calibrate.batch import calibrate_batch, batch_summary
out = calibrate_batch(rubrics, {"d1": (items, verdicts, gold)})
print(batch_summary(out["qa-correctness"]))
```

## 看什么

- `worst_first()` 先看最差的 —— 先修最差的评分表
- `mean_kappa` 整体水平
- 评级分布：D 占比高说明评分表普遍不可用
