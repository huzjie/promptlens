# ADR-0001: 七层单向依赖

## 状态
已采纳

## 背景
评估框架既有数据模型、也有算法、也有渲染与 HTTP，需要明确依赖方向，
否则会出现循环依赖与"生产代码依赖自检"。

## 决策
按层编号：contract(0) → rubric(1) → annotate(2) → calibrate(3) → report(4)
→ web(5) → cli(6)。evals 是旁路层，可 import 生产层，生产层不得 import evals
（唯一例外：cli.py 可挂 doctor 入口）。

## 结果
- `tools/check_layers.py` 用 AST 扫 import，越层即 FAIL
- 扫到 0 条 import 直接 FAIL（沉默失效比没有更糟）
