# 邮件起草

- **id**: `email-draft`
- **version**: 1.0.0
- **说明**: 商务邮件：结构完整、语气得体、信息齐全

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `structure` | 结构完整 | boolean | 1.0 | False | 称呼/正文/结尾齐全 |
| `tone` | 语气得体 | numeric | 1.0 | False | 商务场合下合适 |
| `complete_info` | 信息齐全 | boolean | 2.0 | True | 包含行动项与截止时间 |

## 用法

```bash
python -m promptlens calibrate --rubric email-draft \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
