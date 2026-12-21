# ADR-0007: 所有动态内容 html.escape

## 状态
已采纳

## 背景
HTML 看板会渲染裁判的 `rationale`（来自模型输出）与 notes。
不转义就是 XSS 入口。

## 决策
`report/html.py` 的 `_e()` 用 `html.escape(..., quote=True)` 包裹所有动态值。

## 验证
- doctor 项「HTML 转义」：注入 `<script>` 并断言被转义
- 测试 `test_title_escaped` 覆盖 rubric_id
