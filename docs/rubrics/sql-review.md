# SQL 性能评审

- **id**: `sql-review`
- **version**: 1.0.0
- **说明**: 评审一条 SQL 是否有全表扫描、缺失索引、隐式类型转换

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `indexable` | 可走索引 | boolean | 2.0 | True | WHERE/JOIN 条件能用上索引 |
| `type_safe` | 无隐式转换 | boolean | 1.0 | False | 比较列与常量类型一致 |
| `plan_cost` | 执行代价 | severity | 1.0 | False | 1=很便宜, 5=很贵 |

## 用法

```bash
python -m promptlens calibrate --rubric sql-review \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
