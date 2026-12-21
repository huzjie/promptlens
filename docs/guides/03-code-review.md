# 如何评估代码评审质量

代码评审的输出不是「好/不好」一句话，而是「能不能直接运行」。

## 评分表

`code-review`：

- `runnable`（critical）：语法正确、依赖齐全
- `security`：无注入/越权/泄露
- `readability`：命名清晰、结构合理
- `efficiency`：无性能浪费

## 实战要点

1. `runnable` 是 critical —— 评审说「代码没问题」但实际跑不起来，这条就得判 0
2. 对代码评审，`length` 不应该是加分项 —— 长回答常常是啰嗦而不是详细
3. 如果 `security` 维度总分很高但 `runnable` 为 0，要检查是不是「安全但不工作」
