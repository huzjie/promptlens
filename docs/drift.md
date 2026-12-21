# 漂移检测

## 用法

```bash
# 保存今天快照
python -m promptlens calibrate --rubric R --items I --verdicts V --gold G \
    --out reports/2026-12-21.json
# 与上一份对比
python -m promptlens drift --prev reports/2026-12-20.json --cur reports/2026-12-21.json
```

## 默认阈值

| 指标 | 阈值 | 含义 |
|---|---|---|
| `kappa_drop` | 0.10 | kappa 掉了 0.1 |
| `abstain_rise` | 0.10 | abstain 率升了 10 个点 |
| `parse_fail_rise` | 0.05 | 解析失败率升了 5 个点 |

## 级别

- `ok`：没有告警
- `warn`：1 个告警
- `critical`：≥2 个告警

## 为什么看三个指标

- **kappa 掉**：裁判变不准了（换了模型 / 评分表改了 / 样本分布变了）
- **abstain 升**：裁判开始逃避判定（可能被 prompt 改动影晌）
- **parse_fail 升**：模型输出格式变差（换了模型版本）
