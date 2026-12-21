"""评分表加载（第 1 层）。

配置是一份 JSON: ``{id,title,version,dimensions:[{key,title,...}]}``。
加载时做三件事: 结构校验、权重归一化、给出可读的错误信息。
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Iterable, List, Optional

from ..contract.errors import RubricError
from ..contract.models import Dimension, Rubric


def _dimension_from(d: Dict[str, Any]) -> Dimension:
    if not isinstance(d, dict):
        raise RubricError("dimension 必须是对象: %r" % (d,))
    if "key" not in d:
        raise RubricError("dimension 缺少 key: %r" % (d,))
    return Dimension(
        key=d["key"],
        title=d.get("title", d["key"]),
        description=d.get("description", ""),
        weight=d.get("weight", 1.0),
        kind=d.get("kind", "boolean"),
        scale_max=d.get("scale_max", 5),
        critical=bool(d.get("critical", False)),
        examples=list(d.get("examples") or []),
    )


def load_rubric(data: Dict[str, Any]) -> Rubric:
    """从 dict 构建并校验一份评分表。"""
    if not isinstance(data, dict):
        raise RubricError("评分表必须是对象")
    rid = data.get("id")
    if not isinstance(rid, str) or not rid.strip():
        raise RubricError("评分表缺少 id")
    dims_raw = data.get("dimensions")
    if not isinstance(dims_raw, list) or not dims_raw:
        raise RubricError("评分表 %s 的 dimensions 必须是非空数组" % rid)
    dims = [_dimension_from(d) for d in dims_raw]
    rubric = Rubric(
        id=rid.strip(),
        title=str(data.get("title", rid)),
        dimensions=dims,
        version=str(data.get("version", "1.0.0")),
        description=str(data.get("description", "")),
        default_verdict=str(data.get("default_verdict", "ABSTAIN")).upper(),
        min_confidence=float(data.get("min_confidence", 0.0)),
    )
    _normalize_weights(rubric)
    return rubric


def _normalize_weights(rubric: Rubric) -> None:
    """权重归一化到总和 1。

    边界: 「所有维度都是 critical」是合法的（如 strict-boolean 单维度
    评分表）—— 此时加权平均不参与计算（critical 维度只做一票否决），
    必须有 total>0 的硬性要求只针对「存在非关键维度」的情况。
    早期版本无条件要求 total>0，导致全 critical 的最小评分表加载失败。
    """
    non_critical = [d for d in rubric.dimensions if not d.critical]
    if not non_critical:
        return
    total = sum(d.weight for d in non_critical)
    if total <= 0:
        raise RubricError("评分表 %s 的非关键维度权重总和必须 > 0" % rubric.id)
    # 只在存在超过一个维度时归一化，单维度权重 1.0 保持原样更直观
    if len(rubric.dimensions) > 1:
        for d in non_critical:
            d.weight = d.weight / total


def load_rubric_file(path: str) -> Rubric:
    if not os.path.isfile(path):
        raise RubricError("找不到评分表文件: %s" % path)
    with open(path, encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as exc:
            raise RubricError("评分表 JSON 解析失败 %s: %s" % (path, exc)) from None
    return load_rubric(data)


class RubricCatalog:
    """目录扫描: 从一个目录加载全部评分表。"""

    def __init__(self, root: str) -> None:
        self.root = root
        self._cache: Dict[str, Rubric] = {}

    def names(self) -> List[str]:
        if not os.path.isdir(self.root):
            return []
        return sorted(
            os.path.splitext(f)[0]
            for f in os.listdir(self.root) if f.endswith(".json")
        )

    def get(self, name: str) -> Rubric:
        if name not in self._cache:
            path = os.path.join(self.root, name + ".json")
            self._cache[name] = load_rubric_file(path)
        return self._cache[name]

    def all(self) -> Iterable[Rubric]:
        for name in self.names():
            yield self.get(name)
