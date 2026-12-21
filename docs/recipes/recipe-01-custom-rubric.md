# 配方 1：写一份自己的评分表

```json
{
  "id": "my-task-v1",
  "title": "我的任务",
  "version": "1.0.0",
  "description": "这个评分表评估什么",
  "dimensions": [
    {"key": "must", "title": "硬要求", "description": "必须满足的条件",
     "weight": 3.0, "kind": "boolean", "critical": true},
    {"key": "quality", "title": "质量", "description": "整体质量 1-5",
     "weight": 1.0, "kind": "numeric", "scale_max": 5}
  ]
}
```

要点：
- `description` 写清楚「什么算对」，裁判靠它判
- 硬要求设 `critical: true`
- 用 `python -m promptlens lint my-task-v1.json` 校验
