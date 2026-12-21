# 提示词改写

- **id**: `prompt-rewrite`
- **version**: 1.0.0
- **说明**: 评估改写后的提示词是否更清晰、更可控、是否保留原意

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `preserved` | 原意保留 | boolean | 2.0 | True | 改写没有丢失原要求 |
| `clarity` | 更清晰 | numeric | 1.0 | False | 结构更清楚，约束更明确 |
| `testable` | 可测试 | numeric | 1.0 | False | 包含可验证的验收标准 |

## 用法

```bash
python -m promptlens calibrate --rubric prompt-rewrite \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
