# 03_build_prompt

03: 构建裁判提示词 —— 评分表变成可版本化的提示词。

## 运行

```bash
python examples/03_build_prompt.py
```

## 源码

```python
"""03: 构建裁判提示词 —— 评分表变成可版本化的提示词。"""
import os
import _bootstrap  # noqa: F401
from promptlens.contract.models import Item
from promptlens.rubric.loader import load_rubric_file
from promptlens.rubric.prompts import build_judge_prompt, build_pairwise_prompt

CONFIGS = os.path.join(_bootstrap.ROOT, "configs")


def main() -> None:
    rubric = load_rubric_file(os.path.join(CONFIGS, "qa-correctness.json"))
    item = Item("q1", "TCP 为什么三次握手？", "因为需要双向确认 ISN。")
    p = build_judge_prompt(rubric, item)
    _bootstrap.check("评分纪律" in p and "correct" in p, "提示词含纪律与维度")
    _bootstrap.check('"verdict"' in p, "提示词含输出格式约束")
    pp = build_pairwise_prompt(rubric, "问", "回答A", "回答B")
    _bootstrap.check("winner" in pp, "成对提示词要求 winner 字段")
    print(p[:400] + "\n...")
    print("done")


if __name__ == "__main__":
    main()
```
