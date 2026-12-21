"""JSON Schema 式校验（第 0 层，纯函数）。

不引入 jsonschema：这里只需要一个很小的子集（type/required/properties/
items/enum/minimum/maximum），自己写 30 行更可控，也保住零依赖。
"""

from __future__ import annotations

from typing import Any, Dict, List

_TYPE_MAP = {
    "object": dict, "array": list, "string": str, "integer": int,
    "number": (int, float), "boolean": bool, "null": type(None),
}


def validate(value: Any, schema: Dict[str, Any]) -> List[str]:
    """返回错误列表；空列表 = 通过。"""
    errs: List[str] = []
    t = schema.get("type")
    if t:
        py = _TYPE_MAP.get(t)
        if py is None:
            errs.append("未知 schema type: %r" % t)
        elif t in ("integer", "number") and isinstance(value, bool):
            errs.append("期望 %s，得到 bool" % t)
        elif not isinstance(value, py):
            errs.append("期望 %s，得到 %s" % (t, type(value).__name__))
            return errs
    if "enum" in schema and value not in schema["enum"]:
        errs.append("值 %r 不在枚举 %r 中" % (value, schema["enum"]))
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append("%r < minimum %r" % (value, schema["minimum"]))
        if "maximum" in schema and value > schema["maximum"]:
            errs.append("%r > maximum %r" % (value, schema["maximum"]))
    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                errs.append("缺少必填字段: %s" % req)
        props = schema.get("properties", {})
        for k, v in value.items():
            if k in props:
                errs.extend("%s.%s" % (k, e) if not e.startswith(k)
                            else e for e in validate(v, props[k]))
    if isinstance(value, list) and "items" in schema:
        for i, v in enumerate(value):
            errs.extend("[" + str(i) + "]." + e
                        for e in validate(v, schema["items"]))
    return errs
