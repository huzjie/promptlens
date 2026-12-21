# 信息抽取

- **id**: `extraction`
- **version**: 1.0.0
- **说明**: 从非结构化文本抽结构化字段，检查字段级正确性

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `schema_valid` | 格式合法 | boolean | 2.0 | True | 输出是合法 JSON 且字段符合 schema |
| `precision` | 准确率 | numeric | 1.0 | False | 抽出的值没有错 |
| `recall` | 召回率 | numeric | 1.0 | False | 该抽的都抽到了 |

## 用法

```bash
python -m promptlens calibrate --rubric extraction \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
