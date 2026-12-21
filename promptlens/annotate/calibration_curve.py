"""置信度校准曲线（第 2 层，纯函数）。

裁判给的 confidence 准不准？按置信度分桶，看每个桶里的实际正确率：
- confidence 0.9 的桶里正确率应该接近 0.9
- 全桶正确率都等于 1.0 说明 confidence 没意义（常数）
- ECE（expected calibration error）= 加权平均 |acc - conf|
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple


def calibration_curve(verdicts: Sequence[dict],
                      buckets: int = 5) -> Dict[str, object]:
    """verdicts: [{confidence, correct}] 的序列。"""
    if not verdicts:
        return {"buckets": [], "ece": 0.0, "n": 0}
    k = max(1, buckets)
    edges = [i / k for i in range(k + 1)]
    sums = [[0.0, 0, 0.0] for _ in range(k)]  # [conf_sum, count, correct_sum]

    for v in verdicts:
        c = max(0.0, min(1.0, float(v.get("confidence", 0.0))))
        idx = min(k - 1, int(c * k))
        row = sums[idx]
        row[0] += c
        row[1] += 1
        row[2] += 1.0 if v.get("correct") else 0.0

    out_rows: List[Dict[str, float]] = []
    ece = 0.0
    total = len(verdicts)
    for i, (conf_sum, count, correct_sum) in enumerate(sums):
        if count == 0:
            out_rows.append({"lo": round(edges[i], 2), "hi": round(edges[i + 1], 2),
                             "count": 0, "conf": 0.0, "acc": 0.0})
            continue
        conf = conf_sum / count
        acc = correct_sum / count
        ece += abs(acc - conf) * count / total
        out_rows.append({"lo": round(edges[i], 2), "hi": round(edges[i + 1], 2),
                         "count": count, "conf": round(conf, 4),
                         "acc": round(acc, 4)})
    return {"buckets": out_rows, "ece": round(ece, 4), "n": total}


def confidence_is_constant(verdicts: Sequence[dict]) -> bool:
    """所有 confidence 相同 -> 这个字段没有信息量。"""
    vals = [round(float(v.get("confidence", 0.0)), 6) for v in verdicts]
    return len(vals) > 1 and len(set(vals)) == 1
