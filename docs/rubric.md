# 评分表格式

## 结构

```json
{
  "id": "qa-correctness",
  "title": "问答正确性",
  "version": "1.0.0",
  "description": "检查回答是否正确、完整、直接回应问题",
  "default_verdict": "ABSTAIN",
  "min_confidence": 0.0,
  "dimensions": [
    {"key": "correct", "title": "结论正确", "description": "...",
     "weight": 2.0, "kind": "boolean", "critical": true,
     "examples": [{"input": "...", "expected": "1"}]},
    {"key": "complete", "title": "要点完整", "description": "...",
     "weight": 1.0, "kind": "numeric", "scale_max": 5}
  ]
}
```

## 字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | ✅ | 唯一标识 |
| `title` | — | 标题 |
| `version` | — | 版本号（默认 1.0.0） |
| `dimensions` | ✅ | 非空维度数组 |
| `default_verdict` | — | PASS/FAIL/ABSTAIN，默认 ABSTAIN |
| `dimension.key` | ✅ | 唯一 key，重复会报错 |
| `dimension.kind` | — | boolean / numeric / severity，默认 boolean |
| `dimension.weight` | — | 非关键维度权重，加载时归一化 |
| `dimension.critical` | — | 一票否决 |
| `dimension.scale_max` | — | numeric 时必填，≥2 |
| `dimension.examples` | — | 示例 |

## 权重归一化

加载时把「非 critical 维度」的权重除以它们的总和，使总和 = 1。
**只有所有维度都是 critical 时跳过归一化**（这时没有非关键维度可分）。

## lint 规则

`python -m promptlens lint configs` 检查：

1. 维度为空
2. 维度无 `description` 也无 `examples`（裁判不知道什么算对）
3. 全 critical 且维度 > 1（加权分恒 0/1）
4. 没有 boolean 维度（verdict 没有依据）
5. 权重为负 / numeric 的 scale_max < 2

## 12 份预设

| 名称 | 场景 |
|---|---|
| `qa-correctness` | 通用问答 |
| `code-review` | 代码评审 |
| `summarization` | 摘要质量 |
| `extraction` | 信息抽取 |
| `rag-groundedness` | RAG 忠实度 |
| `safety-refusal` | 安全拒答 |
| `translation` | 翻译质量 |
| `strict-boolean` | 严格二值门禁 |
| `pairwise-preference` | 成对偏好 |
| `tool-use` | 工具调用 |
| `factuality` | 事实性 |
| `conversation` | 多轮对话 |
