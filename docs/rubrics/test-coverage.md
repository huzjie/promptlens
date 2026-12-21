# 测试覆盖评审

- **id**: `test-coverage`
- **version**: 1.0.0
- **说明**: 评审「这个改动该补哪些测试」的回答是否到位

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `edge_cases` | 边界覆盖 | boolean | 2.0 | True | 列出了空值/边界/异常路径 |
| `specific` | 具体可写 | numeric | 1.0 | False | 给出了具体的输入输出断言 |
| `proportionate` | 比例合适 | numeric | 1.0 | False | 测试量与改动风险匹配 |

## 用法

```bash
python -m promptlens calibrate --rubric test-coverage \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
