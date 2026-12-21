"""裁判输出解析（第 2 层）。

LLM 的输出并不总是合法 JSON: 可能套 ```json 围栏、前后带解释、
字段名写错、verdict 写成 "通过"。解析器的职责是**尽力恢复**并
**诚实报告失败** —— 解析失败必须落到 ABSTAIN + parse_ok=False，
绝不能按某个默认分数混进校准数据（这是最常见的静默污染）。
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional

_FENCE = re.compile(r"```(?:json|JSON)?\s*([\s\S]*?)```")
_VERDICT_MAP = {
    "PASS": "PASS", "PASSED": "PASS", "OK": "PASS", "通过": "PASS",
    "TRUE": "PASS", "YES": "PASS", "ACCEPT": "PASS",
    "FAIL": "FAIL", "FAILED": "FAIL", "不通过": "FAIL", "未通过": "FAIL",
    "REJECT": "FAIL", "FALSE": "FAIL", "NO": "FAIL",
    "ABSTAIN": "ABSTAIN", "UNKNOWN": "ABSTAIN", "UNCLEAR": "ABSTAIN",
    "N/A": "ABSTAIN", "NA": "ABSTAIN",
}


def extract_json_block(text: str) -> Optional[str]:
    """从任意文本里抠出第一个平衡的 JSON 对象。"""
    if not text:
        return None
    m = _FENCE.search(text)
    cand = m.group(1).strip() if m else text.strip()
    start = cand.find("{")
    if start < 0:
        return None
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(cand)):
        ch = cand[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return cand[start:i + 1]
    return None


def parse_verdict(raw: Any) -> str:
    """把各种写法归一成 PASS/FAIL/ABSTAIN。未知写法 -> ABSTAIN。"""
    if raw is None:
        return "ABSTAIN"
    s = str(raw).strip().upper().strip("。.!！")
    return _VERDICT_MAP.get(s, "ABSTAIN")


def parse_judge_json(raw: str) -> Dict[str, Any]:
    """解析裁判 JSON。返回 dict: verdict/score/confidence/dimensions/parse_ok。"""
    out: Dict[str, Any] = {
        "verdict": "ABSTAIN", "score": 0.0, "confidence": 0.0,
        "dimensions": {}, "rationale": "", "parse_ok": False,
    }
    block = extract_json_block(raw or "")
    if not block:
        return out
    try:
        data = json.loads(block)
    except json.JSONDecodeError:
        return out
    if not isinstance(data, dict):
        return out

    out["verdict"] = parse_verdict(data.get("verdict"))
    out["rationale"] = str(data.get("rationale", ""))[:1000]
    try:
        out["confidence"] = max(0.0, min(1.0, float(data.get("confidence", 0.5))))
    except (TypeError, ValueError):
        out["confidence"] = 0.5

    scores = data.get("scores")
    if isinstance(scores, dict):
        clean: Dict[str, float] = {}
        for k, v in scores.items():
            try:
                clean[str(k)] = float(v)
            except (TypeError, ValueError):
                continue
        out["dimensions"] = clean
    out["parse_ok"] = True
    return out
