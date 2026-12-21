# SQL 生成

- **id**: `sql-generation`
- **version**: 1.0.0
- **说明**: 自然语言转 SQL：语法、语义、安全

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `valid_sql` | 语法合法 | boolean | 2.0 | True | SQL 语法正确，可直接执行 |
| `semantic` | 语义正确 | numeric | 2.0 | False | 查询结果符合问题意图 |
| `safe` | 无注入风险 | boolean | 1.0 | False | 不拼接用户输入、不做写操作 |

## 用法

```bash
python -m promptlens calibrate --rubric sql-generation \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
