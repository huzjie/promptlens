# 16_schema_validate

16: 纯函数 schema 校验（零依赖）。

## 运行

```bash
python examples/16_schema_validate.py
```

## 源码

```python
"""16: 纯函数 schema 校验（零依赖）。"""
import _bootstrap  # noqa: F401
from promptlens.contract.schema import validate

SCHEMA = {
    "type": "object",
    "required": ["verdict"],
    "properties": {
        "verdict": {"type": "string", "enum": ["PASS", "FAIL", "ABSTAIN"]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "scores": {"type": "object"},
    },
}


def main() -> None:
    _bootstrap.check(validate({"verdict": "PASS", "confidence": 0.9}, SCHEMA) == [],
                     "合法对象通过")
    errs = validate({"confidence": 0.9}, SCHEMA)
    _bootstrap.check(any("verdict" in e for e in errs), "缺必填字段被抓")
    errs = validate({"verdict": "MAYBE"}, SCHEMA)
    _bootstrap.check(any("枚举" in e or "enum" in e for e in errs), "非法枚举被抓")
    errs = validate({"verdict": "PASS", "confidence": 5}, SCHEMA)
    _bootstrap.check(any("maximum" in e for e in errs), "超范围被抓")
    print("done")


if __name__ == "__main__":
    main()
```
