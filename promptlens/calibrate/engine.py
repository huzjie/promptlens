"""校准引擎（第 3 层）。

一条校准流水：
  items + verdicts + gold + rubric
    → 按裁判分组算 kappa
    → 算偏差探针
    → 算边际分布
    → 综合评级 A/B/C/D

评级口径（固定，写进文档）:
  A ≥ 0.80 kappa 且 无 critical 偏差
  B ≥ 0.60
  C ≥ 0.40
  D < 0.40 或 存在 critical 位置偏差（>= 0.5）
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from ..contract.models import (
    Agreement, Annotation, CalibrationReport, Dimension, Item,
    JudgeVerdict, Rubric,
)
from .agreement import judge_vs_gold, per_judge_agreement
from .bias import bias_summary

GRADE_THRESHOLDS = {"A": 0.80, "B": 0.60, "C": 0.40}


def _dimension_means(verdicts: Sequence[JudgeVerdict],
                     rubric: Optional[Rubric]) -> Dict[str, float]:
    acc: Dict[str, List[float]] = {}
    for v in verdicts:
        for k, val in v.dimensions.items():
            acc.setdefault(k, []).append(float(val))
    means = {k: round(sum(xs) / len(xs), 4) for k, xs in acc.items() if xs}
    return means


def _grade(kappa: float, biases: Dict[str, float]) -> str:
    """位置偏差 >= 0.5 直接 D —— 裁判在自己跟自己打架时, kappa 再高也不可信。"""
    if biases.get("position_bias", 0.0) >= 0.5:
        return "D"
    if kappa >= GRADE_THRESHOLDS["A"]:
        return "A"
    if kappa >= GRADE_THRESHOLDS["B"]:
        return "B"
    if kappa >= GRADE_THRESHOLDS["C"]:
        return "C"
    return "D"


def calibrate(rubric: Rubric,
              items: Sequence[Item],
              verdicts: Sequence[JudgeVerdict],
              gold: Optional[Dict[str, Annotation]] = None,
              judge: Optional[str] = None,
              lengths: Optional[Dict[str, int]] = None,
              pairwise: Optional[Sequence[Sequence[str]]] = None,
              extra_biases: Optional[Dict[str, float]] = None) -> CalibrationReport:
    """运行一次校准，返回 CalibrationReport。

    - gold 为 None 时只出偏差与分布, kappa 记 0 并附 note（不静默）。
    - pairwise: [forward, reverse] 两个序列, 用于位置偏差探针。
    """
    report = CalibrationReport(rubric_id=rubric.id,
                               n_items=len(items))
    if not verdicts:
        report.notes.append("没有任何裁判结论，无法校准")
        report.grade = "D"
        return report

    picked = [v for v in verdicts if judge is None or v.judge == judge]
    if not picked:
        report.notes.append("没有裁判 %r 的结论" % judge)
        report.grade = "D"
        return report

    report.parse_failures = sum(1 for v in picked if not v.parse_ok)

    if gold:
        agg = judge_vs_gold(picked, gold)
        report.agreements.update(agg)
    else:
        report.agreements["kappa"] = Agreement("cohen_kappa", 0.0, 0,
                                               {"note": "未提供 gold"})
        report.agreements["raw"] = Agreement("raw_agreement", 0.0, 0,
                                             {"note": "未提供 gold"})
        report.notes.append("未提供人工标注（gold），仅能评估偏差")

    bias_items = [v for v in picked if v.judge]
    b = bias_summary(picked, lengths,
                     (pairwise[0], pairwise[1]) if pairwise else None)
    if extra_biases:
        b.update(extra_biases)
    report.biases = b
    report.dimension_means = _dimension_means(picked, rubric)

    kappa = report.agreements.get("kappa", Agreement("cohen_kappa", 0.0)).value
    report.grade = _grade(kappa, b)

    if report.parse_failures:
        report.notes.append("%d/%d 条裁判输出解析失败（已计 ABSTAIN）"
                            % (report.parse_failures, len(picked)))
    return report


def calibrate_dict(rubric: Rubric,
                   items: Sequence[Item],
                   verdicts: Sequence[JudgeVerdict],
                   gold: Optional[Dict[str, Annotation]] = None,
                   **kw: Any) -> Dict[str, Any]:
    return calibrate(rubric, items, verdicts, gold, **kw).to_dict()
