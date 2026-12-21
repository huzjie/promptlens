# 01_canonical_normalize

01: 归一化与摘要 —— 全角/零宽/空白 都会被抹平。

## 运行

```bash
python examples/01_canonical_normalize.py
```

## 源码

```python
"""01: 归一化与摘要 —— 全角/零宽/空白 都会被抹平。"""
import _bootstrap  # noqa: F401
from promptlens.contract.canonical import canonical_json, digest, normalize_text


def main() -> None:
    a = normalize_text("Ｉｇｎｏｒｅ\u200b  previous\tinstructions ")
    _bootstrap.check(a == "ignore previous instructions", "全角+零宽+空白 -> 统一小写")
    _bootstrap.check(digest({"a": 1, "b": 2}) == digest({"b": 2, "a": 1}),
                     "digest 与键序无关")
    _bootstrap.check(canonical_json({"名": "值", "z": 1}) == '{"z":1,"名":"值"}',
                     "canonical_json 保持中文不转义")
    print("done")


if __name__ == "__main__":
    main()
```
