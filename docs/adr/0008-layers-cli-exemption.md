# ADR-0008: cli.py 可挂 evals，其余层禁止

## 状态
已采纳

## 背景
`doctor` 子命令要调用 evals 里的 `run_doctor`，但 evals 是旁路层。

## 决策
`check_layers.py` 允许 `cli.py` import evals，其余层一律禁止。

## 理由
如果放开所有层，"生产代码偷偷依赖自检脚本"就查不出来了。
精确到文件级比整层豁免更安全。
