# 长文摘要

- **id**: `report-summary`
- **version**: 1.0.0
- **说明**: 给长报告写 3 句话摘要：忠于原文、抓住结论、有数字

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `faithful` | 忠实 | boolean | 2.0 | True | 不编造不歪曲 |
| `conclusion` | 抓住结论 | numeric | 1.5 | False | 摘要给出原文的核心结论 |
| `numbers` | 有数字 | boolean | 0.5 | False | 引用关键数据且准确 |

## 用法

```bash
python -m promptlens calibrate --rubric report-summary \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
