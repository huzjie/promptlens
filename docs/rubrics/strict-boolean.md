# 严格二值判定

- **id**: `strict-boolean`
- **version**: 1.0.0
- **说明**: 只看对/错的最小评分表，适合做 CI 门禁

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `pass` | 通过 | boolean | 1.0 | True | 满足验收标准为 1，否则 0 |

## 用法

```bash
python -m promptlens calibrate --rubric strict-boolean \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
