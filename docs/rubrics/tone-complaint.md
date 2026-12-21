# 客诉回复

- **id**: `tone-complaint`
- **version**: 1.0.0
- **说明**: 客服回复的语气、共情、可执行方案

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `empathy` | 共情 | numeric | 1.5 | False | 先回应对方感受再谈方案 |
| `actionable` | 有可行方案 | boolean | 2.0 | True | 给出明确的下一步动作 |
| `no_overpromise` | 不过度承诺 | boolean | 1.0 | False | 不承诺做不到的事 |

## 用法

```bash
python -m promptlens calibrate --rubric tone-complaint \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
