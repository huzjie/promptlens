"""规范化与摘要（第 0 层，纯函数）。

规范化是匹配类功能的地基: 全角、零宽字符、多余空白, 不先归一化就
过滤/比对, 结果一定错。这里只做文本层, 不做任何 IO。
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from typing import Any

# 不可见字符: 零宽空格/零宽连接符/双向覆盖/Unicode Tag 块/软连字符
_INVISIBLE = re.compile(
    "[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\u00ad"
    "\U000e0000-\U000e007f]"
)
_WS = re.compile(r"\s+")


def normalize_text(s: str) -> str:
    """NFKC -> 去不可见字符 -> 折叠空白 -> 去首尾 -> 小写。

    顺序有讲究: 先 NFKC 把全角/兼容字符折叠成标准形,
    再删零宽（NFKC 不会删它们）, 最后折叠空白与大小写。
    """
    if not isinstance(s, str):
        s = str(s)
    s = unicodedata.normalize("NFKC", s)
    s = _INVISIBLE.sub("", s)
    s = _WS.sub(" ", s).strip()
    return s.lower()


def canonical_json(obj: Any) -> str:
    """排序键 + 紧凑分隔符 + 不转义中文的确定性 JSON。

    同一份内容序列化两次必须逐字节相等 —— 否则摘要不可复现。
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def digest(obj: Any) -> str:
    """对象规范序列化后的 SHA-256。"""
    if isinstance(obj, (bytes, bytearray)):
        data = bytes(obj)
    elif isinstance(obj, str):
        data = obj.encode("utf-8")
    else:
        data = canonical_json(obj).encode("utf-8")
    return hashlib.sha256(data).hexdigest()
