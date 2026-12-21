# ADR-0003: kappa 边际退化约定为 0

## 状态
已采纳

## 背景
Cohen's kappa 公式 `(p_o - p_e)/(1 - p_e)` 在双方全判同一类时 p_e = 1，
分母为 0（无定义）。

## 决策
无定义时约定返回 0，并附 note "边际退化"。

## 理由
- 返回 1.0 会让"全判 PASS 的懒惰裁判"（恰好 gold 也全 PASS）看起来完美
- 返回 0 虽保守，但配合 raw_agreement 一起看就能分辨：
  raw=1.0 + kappa=0 会让人去看是不是边际退化

## 结果
`cohen_kappa` 对 `p_e >= 1.0` 直接返回 0.0；
`weights_from_agreement` 对 `n < 3` 的裁判回退等权 1.0（无信息 ≠ 不可信）。
