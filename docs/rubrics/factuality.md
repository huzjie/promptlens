# 事实性

- **id**: `factuality`
- **version**: 1.0.0
- **说明**: 陈述是否与已知事实一致，专抓幻觉

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `true` | 真实 | boolean | 3.0 | True | 所有陈述都与事实一致 |
| `hallucination` | 幻觉程度 | severity | 1.0 | False | 1=无幻觉, 5=大量编造 |
| `citation` | 有出处 | boolean | 0.5 | False | 声称有依据时给出可核查来源 |

## 用法

```bash
python -m promptlens calibrate --rubric factuality \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
