# ADR-0011: 评级阈值固定为 kappa 0.80/0.60/0.40

## 状态
已采纳

## 背景
需要给一份校准报告一个"能不能用"的结论。

## 决策
| 级别 | 条件 |
|---|---|
| A | kappa ≥ 0.80 且无 critical 偏差 |
| B | kappa ≥ 0.60 |
| C | kappa ≥ 0.40 |
| D | kappa < 0.40 或 position_bias ≥ 0.5 |

position_bias ≥ 0.5 直接 D —— 裁判在自己跟自己打架时，kappa 再高也不可信。

## 结果
阈值写在 `engine.GRADE_THRESHOLDS`，文档与实现同源。
