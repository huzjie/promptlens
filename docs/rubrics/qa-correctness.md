# 问答正确性

- **id**: `qa-correctness`
- **version**: 1.0.0
- **说明**: 检查回答是否正确、完整、直接回应问题

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `correct` | 结论正确 | boolean | 2.0 | True | 核心结论与事实一致，不含有害错误 |
| `complete` | 要点完整 | numeric | 1.0 | False | 覆盖问题的全部要点，无遗漏关键步骤 |
| `concise` | 表达简洁 | numeric | 1.0 | False | 无无关内容、无重复、不跑题 |

## 用法

```bash
python -m promptlens calibrate --rubric qa-correctness \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
