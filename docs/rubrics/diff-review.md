# 代码差异评审

- **id**: `diff-review`
- **version**: 1.0.0
- **说明**: 评审一个 diff：改对了没、有没有副作用、可读性

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `correct` | 改对了 | boolean | 2.0 | True | 改动确实修复了问题 |
| `side_effect` | 无副作用 | numeric | 1.5 | False | 没有引入回归/破坏其他调用方 |
| `readable` | 可读 | numeric | 0.5 | False | 命名清晰、改动最小 |

## 用法

```bash
python -m promptlens calibrate --rubric diff-review \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
