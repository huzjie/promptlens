# 如何做评估漂移监控

评估不是一次性的：模型换了版本、评分表改了、业务变了，评估数字都会漂。

## 每日流程

```bash
# 1) 跑今天的校准，存快照
python -m promptlens calibrate --rubric qa-correctness \
  --items data/items.jsonl --verdicts data/verdicts.jsonl \
  --gold data/gold.jsonl --out reports/$(date +%F).json

# 2) 与上一份对比
python -m promptlens drift --prev reports/2026-12-20.json \
  --cur reports/2026-12-21.json
```

## 三个监控指标

| 指标 | 阈值 | 说明 |
|---|---|---|
| kappa_drop | 0.10 | 裁判变准了/不准了 |
| abstain_rise | 0.10 | 裁判开始逃避 |
| parse_fail_rise | 0.05 | 输出格式变差 |

`drift` 退出码 0=ok / 2=有告警，方便接告警系统。
