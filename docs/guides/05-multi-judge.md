# 如何用多个裁判投票

## 为什么不用一个裁判

单个裁判可能在特定类型上系统性偏差（对长回答偏好、对某种表达方式偏好）。
多个裁判 + 加权投票能降低这种偏差。

## 三步

```python
from promptlens.calibrate.arbiter import adjudicate_all, weights_from_agreement
from promptlens.calibrate.agreement import per_judge_agreement

pj = per_judge_agreement(verdicts, gold)
weights = weights_from_agreement(pj)      # kappa 当权重
final = adjudicate_all(verdicts, weights) # {item_id: verdict}
```

## 注意

- 平票 → ABSTAIN，不猜
- 小样本（n<3）的裁判权重回退等权 1.0
- `jury_agreement()` 看裁判之间的一致性分布
