# 21_pairwise_full_flow

21: 完整的成对比较流程 —— 正序/反序两轮 + 位置偏差。

## 运行

```bash
python examples/21_pairwise_full_flow.py
```

## 源码

```python
"""21: 完整的成对比较流程 —— 正序/反序两轮 + 位置偏差。"""
import _bootstrap  # noqa: F401
from promptlens.calibrate.bias import position_bias
from promptlens.contract.models import Item
from promptlens.rubric.loader import RubricCatalog
from promptlens.rubric.prompts import build_pairwise_prompt

import os

CONFIGS = os.path.join(_bootstrap.ROOT, "configs")


def main() -> None:
    rubric = RubricCatalog(CONFIGS).get("pairwise-preference")
    p1 = build_pairwise_prompt(rubric, "问", "回答一的文本", "回答二的文本")
    p2 = build_pairwise_prompt(rubric, "问", "回答二的文本", "回答一的文本",
                               order_note="这是反序，A/B 已互换")
    _bootstrap.check("回答一" in p1 and "回答一" in p2, "两轮都把两个回答喂进去了")
    _bootstrap.check("反序" in p2, "反序提示词带说明")

    # 假设两轮结果（winner 已折算回原 pair 语义）
    bias = position_bias(["A", "B"], ["B", "A"])
    _bootstrap.check(bias == 0.0, "稳定裁判位置偏差为 0")
    print("done")


if __name__ == "__main__":
    main()
```
