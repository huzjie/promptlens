# 翻译质量

- **id**: `translation`
- **version**: 1.0.0
- **说明**: 译文是否忠实、流畅、术语统一

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `faithful` | 忠实 | boolean | 2.0 | True | 意思与信息量与原文一致 |
| `fluent` | 流畅 | numeric | 1.0 | False | 符合目标语言表达习惯 |
| `terminology` | 术语一致 | numeric | 1.0 | False | 专业术语使用一致且正确 |

## 用法

```bash
python -m promptlens calibrate --rubric translation \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
