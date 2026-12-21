# ADR-0004: 解析失败落 ABSTAIN + parse_ok=False

## 状态
已采纳

## 背景
LLM 裁判输出并不总是合法 JSON：套围栏、前后带解释、字段写错、verdict 写中文。

## 决策
两件事同时做：
1. **尽力恢复**：围栏、前缀文本、verdict 别名（通过/OK/TRUE→PASS）
2. **诚实报告失败**：救不回来时 `verdict=ABSTAIN` 且 `parse_ok=False`

## 理由
"解析失败当 PASS" 的分支能让评估数字虚高 5 个点而所有人都不知道 —— 
静默污染是最难发现的错误。parse_ok 字段使失败可被统计（doctor / drift 都用它）。

## 结果
`JudgeVerdict.__post_init__` 对非法 verdict 强制 ABSTAIN + parse_ok=False；
calibrate 统计 parse_failures；drift 的 parse_fail_rise 监控它。
