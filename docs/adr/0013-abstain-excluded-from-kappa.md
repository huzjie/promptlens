# ADR-0013: ABSTAIN 不参与 kappa 计算

## 状态
已采纳

## 背景
裁判可以判 PASS / FAIL / ABSTAIN。kappa 公式需要两方都有明确的类标签。

## 决策
ABSTAIN 视为缺失：既不算一致也不算不一致，不参与 kappa 分母。

## 理由
若把 ABSTAIN 当一类，两个裁判全判 ABSTAIN 会得到 kappa=1.0（"完美一致"），
显然荒谬。ABSTAIN 是"我没判"，不是"我判了某一类"。

## 结果
`raw_agreement` 与 `cohen_kappa` 都只统计双方 PASS/FAIL 的样本；
`abstain_rate` 单独报告。
