# ADR-0018: 账本摘要包含 run_id

## 状态
已采纳

## 背景
账本要给每次校准一个唯一标识，便于追溯「哪一次」。

## 决策
`LedgerEntry.digest = sha256({run_id, rubric_id, grade, n_items, agreements, biases})`

## 理由
- 包含 run_id：两次相同结果也是两条不同记录（可区分）
- 包含所有关键指标：内容变了摘要就变

## 结果
`test_digest_stable` 验证两次 run 的摘要不同（因为 run_id 随机）。
