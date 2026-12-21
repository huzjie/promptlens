# 32_deterministic_sampling

32: 确定性抽样 —— 不依赖随机数，同 seed 两次同一批。

## 运行

```bash
python examples/32_deterministic_sampling.py
```

## 源码

```python
"""32: 确定性抽样 —— 不依赖随机数，同 seed 两次同一批。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.sampler import (
    deterministic_sample, stratified_sample, train_test_split,
)
from promptlens.contract.models import Item


def main() -> None:
    items = [Item("i%02d" % i, "q", "a") for i in range(20)]
    a = [i.id for i in deterministic_sample(items, 5, seed="eval-2026")]
    b = [i.id for i in deterministic_sample(items, 5, seed="eval-2026")]
    c = [i.id for i in deterministic_sample(items, 5, seed="other")]
    _bootstrap.check(a == b, "同 seed 两次抽出同一批")
    _bootstrap.check(a != c, "换 seed 抽出不同批")

    tr, te = train_test_split(items, 0.8, seed="s")
    _bootstrap.check((len(tr), len(te)) == (16, 4), "80/20 切分")

    rows = ([{"id": "a%d" % i, "g": "A"} for i in range(5)] +
            [{"id": "b%d" % i, "g": "B"} for i in range(5)])
    picked = stratified_sample(rows, 2, "g")
    _bootstrap.check(len(picked) == 4, "分层抽样每组 2 个")
    print("done")


if __name__ == "__main__":
    main()
```
