# 如何给摘要任务做一次可信评估

摘要最容易被「看起来流畅」骗过：一句话总结读起来顺，但可能漏了结论、
编了数据。LLM-as-Judge 打分前，先把评分表钉死。

## 1. 选评分表

`summarization` 预设：`faithful`（critical）、`coverage`、`length`。

```bash
python -m promptlens lint configs/summarization.json
```

## 2. 准备数据

`items.jsonl`（原文 + 摘要）、`verdicts.jsonl`（裁判输出）、`gold.jsonl`（人工标注）。

## 3. 跑校准

```bash
python -m promptlens calibrate --rubric summarization \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl --per-judge
```

重点看：
- `kappa`：≥0.6 才可用于自动评估
- `verbosity_bias`：摘要最容易出现长度偏好
- `abstain_rate`：太高说明评分表描述不清
