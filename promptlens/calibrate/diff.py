"""报告差异（第 3 层）。

两次校准报告对比：逐项指标 delta + 显著变化标注。
与 drift 的区别：drift 只看「阈值是否越过」，diff 看「变了多少」。
"""

from __future__ import annotations

from typing import Dict, List

from ..contract.models import CalibrationReport

# 指标方向：哪些指标「变大是好事」(higher is better)
HIGHER_IS_BETTER = {"kappa", "raw"}
LOWER_IS_BETTER = {
    "abstain_rate", "position_bias", "verbosity_bias", "score_collapse",
}


def diff_reports(prev: CalibrationReport,
                 cur: CalibrationReport) -> Dict[str, object]:
    """返回 {metric: {prev, cur, delta, direction}} + summary。"""
    metrics: Dict[str, Dict[str, float]] = {}

    for key in set(prev.agreements) | set(cur.agreements):
        pa = prev.agreements.get(key)
        ca = cur.agreements.get(key)
        pv = pa.value if pa else 0.0
        cv = ca.value if ca else 0.0
        metrics[key] = _entry(pv, cv)

    for key in set(prev.biases) | set(cur.biases):
        pv = prev.biases.get(key, 0.0)
        cv = cur.biases.get(key, 0.0)
        metrics[key] = _entry(pv, cv)

    worse: List[str] = []
    better: List[str] = []
    for key, m in metrics.items():
        d = m["delta"]
        if abs(d) < 1e-9:
            continue
        if key in HIGHER_IS_BETTER:
            (better if d > 0 else worse).append(key)
        elif key in LOWER_IS_BETTER:
            (better if d < 0 else worse).append(key)
        else:
            # 未知方向: 只记 delta 不判好坏
            pass

    return {
        "metrics": metrics,
        "better": better,
        "worse": worse,
        "grade": [prev.grade, cur.grade],
    }


def _entry(pv: float, cv: float) -> Dict[str, float]:
    return {"prev": round(float(pv), 4), "cur": round(float(cv), 4),
            "delta": round(float(cv) - float(pv), 4)}


def summarize(diff: Dict[str, object]) -> str:
    worse = diff.get("worse") or []
    better = diff.get("better") or []
    g = diff.get("grade") or ["", ""]
    return "评级 %s -> %s；变好 %d 项 %s；变差 %d 项 %s" % (
        g[0] or "-", g[1] or "-", len(better), better,
        len(worse), worse)
