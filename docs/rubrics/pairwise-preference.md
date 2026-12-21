# 成对偏好

- **id**: `pairwise-preference`
- **version**: 1.0.0
- **说明**: 比较 A/B 两个回答哪个更好（用于位置偏差探针）

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `better` | 更好 | boolean | 1.0 | True | 整体上更优的一方 |
| `delta` | 差距 | numeric | 0.5 | False | 两者的差距大小 |

## 用法

```bash
python -m promptlens calibrate --rubric pairwise-preference \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
