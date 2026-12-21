# ADR-0019: 抽样用 sha256 排序而不是随机数

## 状态
已采纳

## 背景
评估集抽样需要可复现：同 seed 两次必须抽到同一批。

## 决策
`deterministic_sample` 按 `sha256(seed + ":" + item.id)` 排序取前 n 个。

## 理由
- 不依赖 Python 的 `random`（实现可能随版本变）
- 不用 `hash()`（受 PYTHONHASHSEED 影响，跨进程不一致）
- 同一个 seed 永远得出同一批

## 结果
`examples/32_deterministic_sampling.py` 验证同 seed 同批、换 seed 不同批。
