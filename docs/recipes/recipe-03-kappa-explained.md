# 配方 3：三句话讲明白 kappa

1. `kappa = (p_o - p_e) / (1 - p_e)`：在「扣掉随机一致」之后的一致程度
2. `p_o` 是实际一致率，`p_e` 是如果两人都瞎判时的期望一致率
3. 0.8 以上才算可用于自动化；0 左右 = 和扔硬币没区别

## 示例

```python
from promptlens.annotate.stats import cohen_kappa
cohen_kappa(["PASS","PASS","FAIL","FAIL"], ["PASS","FAIL","PASS","FAIL"])
# value=0.0 —— 看着 50% 一致，其实是瞎猜
```

## 什么时候 kappa 会失真

- 类别极不平衡（95% PASS）：kappa 会很低但裁判可能没错
- 看 `confusion_matrix` 的 fp/fn 分布才知道错在哪
