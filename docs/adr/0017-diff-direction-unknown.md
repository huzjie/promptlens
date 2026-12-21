# ADR-0017: 未知方向的指标不判好坏

## 状态
已采纳

## 背景
`diff_reports` 要判断「这个指标变好还是变坏」，但并不是所有指标都有方向。

## 决策
- `HIGHER_IS_BETTER = {"kappa", "raw"}`
- `LOWER_IS_BETTER = {"abstain_rate", "position_bias", "verbosity_bias", "score_collapse"}`
- 不在任一集合里的指标：只记 delta，不判好坏

## 理由
乱判方向比不判更有害：一个「越大越好」的指标被判成「变差」会误导决策。
