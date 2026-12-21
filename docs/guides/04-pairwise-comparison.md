# 如何做可信的成对比较

「A 比 B 好」听起来简单，但成对比较天生带位置偏差。

## 步骤

1. 用 `pairwise-preference` 评分表
2. 每个 pair 跑**两轮**：正序（A/B）与反序（B/A）
3. 用 `position_bias(forward, reverse)` 算翻转比例
4. 翻转比例 ≥ 0.5 的裁判直接评级 D

## 提示词

```python
from promptlens.rubric.prompts import build_pairwise_prompt
p = build_pairwise_prompt(rubric, question, answer_a, answer_b,
                          order_note="这是反序")
```

## 常见坑

位置偏差的判据是「反序后应该翻转」——不是「两次结果相同」。
详见 `docs/adr/0002-position-bias-flip-not-equal.md`。
