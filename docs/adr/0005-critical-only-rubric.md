# ADR-0005: 全 critical 的评分表必须能加载

## 状态
已采纳

## 背景
`strict-boolean`（单维度 critical）是合法的 CI 门禁评分表。
早期版本在 loader 里无条件要求「非关键维度权重总和 > 0」，导致这类表
加载直接抛 RubricError。

## 决策
`_normalize_weights`：若所有维度都是 critical，直接 return（不归一化）。

## 结果
- `configs/strict-boolean.json` 可加载
- lint 对「全 critical」只在维度数 > 1 时告警（单维度 strict-boolean 不算缺陷）
