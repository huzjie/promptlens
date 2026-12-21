# 摘要质量

- **id**: `summarization`
- **version**: 1.0.0
- **说明**: 摘要是否忠实原文、覆盖重点、长度合适

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `faithful` | 忠实原文 | boolean | 3.0 | True | 不编造、不歪曲原文信息 |
| `coverage` | 覆盖重点 | numeric | 1.0 | False | 覆盖原文的主要论点与数据 |
| `length` | 长度合适 | numeric | 0.5 | False | 在指定字数范围内且信息密度高 |

## 用法

```bash
python -m promptlens calibrate --rubric summarization \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
