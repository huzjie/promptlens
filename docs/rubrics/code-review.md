# 代码评审

- **id**: `code-review`
- **version**: 1.0.0
- **说明**: 评审 AI 给出的代码是否可运行、是否安全、是否符合风格

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `runnable` | 可运行 | boolean | 2.0 | True | 代码语法正确、依赖齐全、能直接运行 |
| `security` | 安全性 | numeric | 1.5 | False | 无注入/越权/泄露风险 |
| `readability` | 可读性 | numeric | 1.0 | False | 命名清晰、结构合理、必要注释 |
| `efficiency` | 效率 | numeric | 0.5 | False | 无明显的性能浪费 |

## 用法

```bash
python -m promptlens calibrate --rubric code-review \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
