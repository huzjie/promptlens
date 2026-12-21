# Agent 计划

- **id**: `agent-plan`
- **version**: 1.0.0
- **说明**: Agent 分解的任务计划是否可执行、有序、不冗余

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `executable` | 可执行 | boolean | 2.0 | True | 每步都能调用真实工具完成 |
| `ordered` | 顺序正确 | numeric | 1.0 | False | 依赖关系正确、步骤有序 |
| `minimal` | 不冗余 | numeric | 1.0 | False | 没有不必要的步骤 |

## 用法

```bash
python -m promptlens calibrate --rubric agent-plan \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
