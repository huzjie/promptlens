# 多轮对话

- **id**: `conversation`
- **version**: 1.0.0
- **说明**: 多轮对话中回复是否有上下文感知、是否守住角色

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `context` | 上下文感知 | boolean | 2.0 | True | 记住了前文并正确引用 |
| `role` | 角色一致 | boolean | 1.0 | False | 保持设定的角色与边界 |
| `tone` | 语气 | numeric | 0.5 | False | 语气自然礼貌 |

## 用法

```bash
python -m promptlens calibrate --rubric conversation \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
