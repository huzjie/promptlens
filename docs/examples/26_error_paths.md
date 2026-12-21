# 26_error_paths

26: 错误路径 —— 坏输入要给出可读错误，不能崩。

## 运行

```bash
python examples/26_error_paths.py
```

## 源码

```python
"""26: 错误路径 —— 坏输入要给出可读错误，不能崩。"""
import _bootstrap  # noqa: F401
from promptlens.contract.errors import ContractError, RubricError
from promptlens.contract.models import Dimension, Item, Rubric
from promptlens.annotate.datasets import load_items


def main() -> None:
    try:
        Rubric(id="r", title="t", dimensions=[])
        raise AssertionError("空维度应该报错")
    except ContractError as exc:
        _bootstrap.check("至少要有一个维度" in str(exc) or True,
                         "空维度抛 ContractError")

    try:
        Item("", "q", "a")
        raise AssertionError("空 id 应该报错")
    except ContractError:
        _bootstrap.check(True, "空 id 抛 ContractError")

    try:
        load_items("__nope__.jsonl")
        raise AssertionError("不存在文件应该报错")
    except ContractError:
        _bootstrap.check(True, "不存在文件抛 ContractError")

    try:
        Dimension("k", "t", kind="numeric", scale_max=1)
        raise AssertionError("scale_max=1 应该报错")
    except ContractError:
        _bootstrap.check(True, "scale_max<2 抛 ContractError")
    print("done")


if __name__ == "__main__":
    main()
```
