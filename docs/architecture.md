# 架构

## 七层单向依赖

```
contract(0) → rubric(1) → annotate(2) → calibrate(3) → report(4) → web(5) → cli(6)
evals（旁路：可 import 生产层，生产层不得 import 它，除 cli.py 挂 doctor）
```

| 层 | 模块 | 职责 | 不依赖 |
|---|---|---|---|
| 0 | `contract` | 数据模型、规范化、摘要 | 任何层 |
| 1 | `rubric` | 评分表加载/lint/提示词构建 | 2+ |
| 2 | `annotate` | 裁判输出解析、数据集、基础统计 | 3+ |
| 3 | `calibrate` | 一致性、偏差、仲裁、漂移、引擎 | 4+ |
| 4 | `report` | 文本/Markdown/HTML 渲染 | 5+ |
| 5 | `web` | 只读 HTTP 服务 | 6 |
| 6 | `cli` | 命令行入口 | — |

## 为什么这么分

- **contract 零依赖**：数据模型可以被任何层 import，放最低层才不会有环。
- **rubric 与 annotate 分离**：评分表（定义）与解析器（实现）的变更频率不同，
  评分表经常改（加维度/调权重），解析器很少改（格式稳定）。
- **calibrate 不依赖 report**：校准算法可被脚本单独使用，不需要拉进渲染代码。
- **evals 旁路**：自检脚本需要 import 所有层（要测它们），但不能让生产代码
  依赖自检 —— 否则「生产代码偷偷依赖测试」查不出来。

## 门禁

`tools/check_layers.py` 用 AST 解析 import，扫到 0 条 import 直接 FAIL
（沉默失效的检查器比没有更糟）。
