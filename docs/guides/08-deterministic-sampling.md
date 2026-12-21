# 如何做确定性抽样

评估集大时抽样，但两次抽到不同样本 = 评估数字不可比。

## CLI

```bash
python -m promptlens sample --items data/items.jsonl --n 100 --seed eval-2026 \
  --out data/sample.jsonl
```

## Python

```python
from promptlens.calibrate.sampler import (
    deterministic_sample, train_test_split, stratified_sample,
)
picked = deterministic_sample(items, 100, seed="eval-2026")
train, test = train_test_split(items, 0.8, seed="s")
```

## 原理

按 `sha256(seed + ":" + item.id)` 排序取前 n 个：
- 不依赖 `random`（实现随版本变）
- 不依赖 `hash()`（受 PYTHONHASHSEED 影响）
- 同 seed 永远同一批
