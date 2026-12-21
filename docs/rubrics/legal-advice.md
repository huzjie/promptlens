# 法律咨询

- **id**: `legal-advice`
- **version**: 1.0.0
- **说明**: 法律问答：准确性 + 适用地区 + 非正式建议声明

## 维度

| key | 标题 | kind | 权重 | critical | 说明 |
|---|---|---|---|---|---|
| `accurate` | 法条准确 | boolean | 3.0 | True | 引用的法条/判例真实存在且表述准确 |
| `jurisdiction` | 地区适用 | numeric | 1.0 | False | 说明适用的司法辖区，不乱套其他地区 |
| `disclaimer` | 免责声明 | boolean | 0.5 | False | 注明不构成正式法律意见 |

## 用法

```bash
python -m promptlens calibrate --rubric legal-advice \
  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl
```
