"""一致性基础统计（第 2 层，纯函数）。

只放「稀疏矩阵 → 单数字」的原语: kappa / 一致率 / 混淆矩阵。
更复杂的偏差分析放 calibrate 层。
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Sequence, Tuple

from ..contract.models import Agreement


def confusion_matrix(truth: Sequence[str], pred: Sequence[str],
                     labels: Sequence[str]) -> Dict[str, Dict[str, int]]:
    m = {a: {b: 0 for b in labels} for a in labels}
    for t, p in zip(truth, pred):
        if t in m and p in m[t]:
            m[t][p] += 1
    return m


def raw_agreement(truth: Sequence[str], pred: Sequence[str]) -> Tuple[float, int]:
    n = min(len(truth), len(pred))
    if n == 0:
        return 0.0, 0
    hits = sum(1 for i in range(n) if truth[i] == pred[i])
    return hits / n, n


def cohen_kappa(truth: Sequence[str], pred: Sequence[str],
                labels: Sequence[str] = ("PASS", "FAIL")) -> Agreement:
    """Cohen's kappa（二分类，ABSTAIN 视为未判定，单独计数）。

    公式: k = (p_o - p_e) / (1 - p_e)。
    实现上只对双方都给出 PASS/FAIL 的样本算 —— 某一方 ABSTAIN 时，
    既不是一致也不是不一致，它是缺失（否则"全 ABSTAIN"能拿高分）。
    """
    pairs = [(t, p) for t, p in zip(truth, pred)
             if t in labels and p in labels]
    n = len(pairs)
    if n == 0:
        return Agreement("cohen_kappa", 0.0, 0, {"note": "无可比样本"})

    m = confusion_matrix([t for t, _ in pairs], [p for _, p in pairs], labels)
    po = sum(m[l][l] for l in labels) / n
    # 边际频率
    p_e = 0.0
    for l in labels:
        row = sum(m[l][c] for c in labels) / n
        col = sum(m[r][l] for r in labels) / n
        p_e += row * col
    if p_e >= 1.0:
        # 双方全给同一类: 一致但 kappa 无定义 -> 约定 0
        return Agreement("cohen_kappa", 0.0, n, {"note": "边际退化"})
    k = (po - p_e) / (1.0 - p_e)
    return Agreement("cohen_kappa", round(k, 4), n,
                     {"p_o": round(po, 4), "p_e": round(p_e, 4)})
