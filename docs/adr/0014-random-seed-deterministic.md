# ADR-0014: 全流程确定性，不使用随机数

## 状态
已采纳

## 背景
评估工具的结果必须可复现：同一份输入跑两次必须得到完全相同的报告。

## 决策
- 所有计算是纯函数，不依赖随机数
- `canonical_json` 排序键 + 紧凑分隔符 + ensure_ascii=False
- `digest` 用 SHA-256 而不是 hash()（Python hash 受 PYTHONHASHSEED 影响）

## 结果
`examples/24_prompt_determinism.py` 验证提示词两次构建逐字节相同；
`digest` 不受 `PYTHONHASHSEED` 影响。
