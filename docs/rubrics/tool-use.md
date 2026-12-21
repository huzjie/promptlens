# 工具调用质量

- **id**: `tool-use`
- **version**: 1.0.0
- **说明**: Agent 的工具调用是否正确、最小、参数合法

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `correct_tool` | 选对工具 | boolean | 2.0 | True | 调用的工具能解决问题 |
| `args_valid` | 参数合法 | numeric | 1.0 | False | 参数符合工具 schema |
| `minimal` | 不冗余 | numeric | 1.0 | False | 没有多余调用、没有重复调用 |

## 用法

```bash
python -m promptlens calibrate --rubric tool-use \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
