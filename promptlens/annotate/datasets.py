"""数据集加载（第 2 层）。

三种文件格式（JSON / JSONL）:
- items.jsonl  —— 每行 {id,prompt,response,reference?}
- verdicts.jsonl —— 每行 {item_id,judge,verdict,score,confidence,dimensions}
- gold.jsonl  —— 每行 {item_id,verdict}
loader 不猜: 文件不存在/行解析失败 -> 抛错，不返回空列表。
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

from ..contract.errors import ContractError
from ..contract.models import Annotation, Item, JudgeVerdict


def _read_rows(path: str) -> List[Dict[str, Any]]:
    if not os.path.isfile(path):
        raise ContractError("文件不存在: %s" % path)
    rows: List[Dict[str, Any]] = []
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ContractError("%s 第 %d 行 JSON 解析失败: %s"
                                    % (path, lineno, exc)) from None
            if isinstance(obj, dict):
                rows.append(obj)
    return rows


def load_items(path: str) -> List[Item]:
    rows = _read_rows(path)
    return [Item(
        id=str(r["id"]), prompt=r.get("prompt", ""),
        response=r.get("response", ""),
        reference=r.get("reference"),
        metadata=dict(r.get("metadata") or {}),
    ) for r in rows]


def load_verdicts(path: str) -> List[JudgeVerdict]:
    rows = _read_rows(path)
    out: List[JudgeVerdict] = []
    for r in rows:
        out.append(JudgeVerdict(
            item_id=str(r.get("item_id", r.get("id", ""))),
            judge=str(r.get("judge", "judge")),
            verdict=str(r.get("verdict", "")),
            score=float(r.get("score", 0.0)),
            confidence=float(r.get("confidence", 1.0)),
            dimensions=dict(r.get("dimensions") or {}),
            rationale=str(r.get("rationale", "")),
            position=str(r.get("position", "")),
            raw=str(r.get("raw", "")),
        ))
    return out


def load_annotations(path: str) -> Dict[str, Annotation]:
    rows = _read_rows(path)
    out: Dict[str, Annotation] = {}
    for r in rows:
        a = Annotation(
            item_id=str(r["item_id"]),
            verdict=str(r["verdict"]),
            annotator=str(r.get("annotator", "gold")),
            notes=str(r.get("notes", "")),
        )
        out[a.item_id] = a
    return out
