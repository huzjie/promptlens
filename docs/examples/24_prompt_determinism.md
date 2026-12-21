# 24_prompt_determinism

24: 提示词构建是确定性的 —— 同输入两次结果逐字节相同。

## 运行

```bash
python examples/24_prompt_determinism.py
```

## 源码

```python
"""24: 提示词构建是确定性的 —— 同输入两次结果逐字节相同。"""
import os
import _bootstrap  # noqa: F401
from promptlens.contract.canonical import digest
from promptlens.contract.models import Item
from promptlens.rubric.loader import RubricCatalog
from promptlens.rubric.prompts import build_judge_prompt

CONFIGS = os.path.join(_bootstrap.ROOT, "configs")


def main() -> None:
    rubric = RubricCatalog(CONFIGS).get("code-review")
    item = Item("i1", "写一个快排", "def quicksort(a): return sorted(a)")
    p1 = build_judge_prompt(rubric, item)
    p2 = build_judge_prompt(rubric, item)
    _bootstrap.check(p1 == p2, "两次构建逐字节相同")
    _bootstrap.check(digest(p1) == digest(p2), "提示词摘要一致")
    print("done")


if __name__ == "__main__":
    main()
```
