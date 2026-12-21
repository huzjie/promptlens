# 指标口径

## 一致性

### raw_agreement

`一致条数 / 可比条数`。最直观但会被「全判同一类」刷高。

### cohen_kappa

```
kappa = (p_o - p_e) / (1 - p_e)
```

- `p_o`: 观测一致率
- `p_e`: 随机一致率 = Σ(行边际 × 列边际)
- ABSTAIN 不参与：某一方 ABSTAIN 的样本记为缺失，既不算一致也不算不一致
- 边际退化（双方全判同一类）→ 约定 0

### krippendorff_alpha

多评价者名义型：
```
alpha = 1 - D_o / D_e
```
- `D_o`: 每 unit 内两两比较，不同标签的比例（unit 内 ≥2 个标签才算）
- `D_e`: 全局标签频率下的期望 disagreement
- 缺失值（None/不在 labels）不参与，也不计为一致

## 偏差探针

### position_bias

```
position_bias = 一致条数中「reverse != flip(forward)」的比例
flip: A→B, B→A, TIE→TIE
```

**关键**：reverse 是真实把 A/B 换位后重新问裁判得到的，所以判据是「应该翻转」。
如果写成「forward == reverse」，恒定判 A 的弱裁判会被误判成 0 偏差。

### verbosity_bias

回答长度与得分的 Pearson 相关系数绝对值。样本 < 3 → 0。

### score_collapse

```
score_collapse = 最高频得分的出现次数 / 总样本数
```

1.0 = 全给同一个分，裁判没有分辨力。

## 评级

| 级别 | 条件 |
|---|---|
| A | kappa ≥ 0.80 且无 critical 偏差 |
| B | kappa ≥ 0.60 |
| C | kappa ≥ 0.40 |
| D | kappa < 0.40 或 position_bias ≥ 0.5 |
