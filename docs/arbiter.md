# 多裁判加权仲裁

## 问题

单裁判不可信时用多个裁判投票 —— 但「一人一票」有两个问题：

1. **弱裁判拖后腿**：两个 kappa=0.2 的弱裁判 + 一个 kappa=0.8 的强裁判，
   一人一票会让弱多数压过强裁判。
2. **平票怎么办**：2 个裁判意见相反时，随便定一个比说「不知道」更糟。

## 方案

```python
from promptlens.calibrate.arbiter import adjudicate, adjudicate_all

# 强裁判压过弱多数
adjudicate([weak_a(PASS), weak_b(PASS), strong(FAIL)],
           weights={"weak_a": 0.2, "weak_b": 0.2, "strong": 0.8})
# -> "FAIL"

# 平票 → ABSTAIN
adjudicate([a(PASS), b(FAIL)])   # -> "ABSTAIN"
```

## 权重怎么来

```python
from promptlens.calibrate.arbiter import weights_from_agreement
from promptlens.calibrate.agreement import per_judge_agreement

pj = per_judge_agreement(verdicts, gold)
weights = weights_from_agreement(pj)   # {judge: max(0, kappa)}
```

**小样本特判**：`kappa.n < 3` 的裁判权重回退到 1.0。
kappa 在小样本上会退化为 0（公式无定义，约定记 0），
但 0 意味着「不可信」，实际是「无信息」—— 无信息应该等权，不是静音。

## jury_agreement

```python
jury_agreement(verdicts)
# {'unanimous': 12, 'split': 3, 'single': 0, 'all_abstain': 1}
```

四个计数：意见完全一致 / 有分歧 / 只有单个裁判 / 全部 abstain。
「split 比例」上升 = 裁判之间分歧变大，是信号。
