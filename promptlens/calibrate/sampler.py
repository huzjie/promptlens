"""抽样与切分（第 3 层）。

评估集大了之后需要抽样；抽样必须是确定性的（固定 seed），否则
两次抽到不同样本，评估数字不可比。
"""

from __future__ import annotations

import hashlib
from typing import Any, List, Sequence, TypeVar

T = TypeVar("T")


def _score(item_id: str, seed: str) -> str:
    """确定性的哈希打分（不依赖 Python 内置随机数）。"""
    return hashlib.sha256((seed + ":" + item_id).encode("utf-8")).hexdigest()


def deterministic_sample(items: Sequence[T], n: int, seed: str = "0",
                         key: str = "id") -> List[T]:
    """按 sha256(seed:key) 排序取前 n 个 —— 确定性 + 无随机源。"""
    scored = []
    for it in items:
        k = getattr(it, key, None)
        if k is None and isinstance(it, dict):
            k = it.get(key)
        scored.append((_score(str(k), seed), it))
    scored.sort(key=lambda x: x[0])
    return [it for _s, it in scored[:max(0, min(n, len(scored)))]]


def train_test_split(items: Sequence[T], ratio: float = 0.8,
                     seed: str = "0", key: str = "id") -> tuple:
    """确定性切分（不做集合划分，按哈希排序后按比例切）。"""
    ordered = deterministic_sample(items, len(items), seed, key)
    cut = int(len(ordered) * ratio)
    return ordered[:cut], ordered[cut:]


def stratified_sample(items: Sequence[Any], n_per_group: int,
                      group_key: str, seed: str = "0") -> List[Any]:
    """按 group 分层抽样（每个组各抽 n_per_group 个）。"""
    groups: dict = {}
    for it in items:
        if isinstance(it, dict):
            g = it.get(group_key, "?")
        else:
            g = getattr(it, group_key, "?")
        groups.setdefault(g, []).append(it)
    out: List[Any] = []
    for g in sorted(groups, key=str):
        out.extend(deterministic_sample(groups[g], n_per_group, seed + ":" + str(g)))
    return out
