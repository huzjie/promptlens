"""批量校准（第 3 层）：多评分表 × 多裁判 × 多数据集。"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from ..contract.models import Annotation, CalibrationReport, Item, JudgeVerdict, Rubric
from .engine import calibrate


def calibrate_batch(rubrics: Sequence[Rubric],
                    datasets: Dict[str, Tuple[Sequence[Item],
                                              Sequence[JudgeVerdict],
                                              Optional[Dict[str, Annotation]]]],
                    ) -> Dict[str, Dict[str, CalibrationReport]]:
    """对每个 (rubric, 数据集) 笛卡尔积跑校准。

    返回 {rubric_id: {dataset_name: report}}。
    """
    out: Dict[str, Dict[str, CalibrationReport]] = {}
    for rubric in rubrics:
        by_ds: Dict[str, CalibrationReport] = {}
        for ds_name, (items, verdicts, gold) in datasets.items():
            by_ds[ds_name] = calibrate(rubric, items, verdicts, gold)
        out[rubric.id] = by_ds
    return out


def worst_first(reports: Dict[str, CalibrationReport],
                order: str = "ABCD") -> List[Tuple[str, CalibrationReport]]:
    """按评级从差到好排序（先看最差的）。

    order="ABCD" 里 D 最差 -> 排序键用「反向排名」：D 排最前。
    未知评级视为最差（排在 D 之前）。
    """
    rank = {g: i for i, g in enumerate(order)}
    worst = len(order)  # 未知评级 = 比 D 还差

    def _key(kv):
        g = kv[1].grade or "D"
        return rank.get(g, worst)

    return sorted(reports.items(), key=_key, reverse=True)


def batch_summary(reports: Dict[str, CalibrationReport]) -> Dict[str, object]:
    """批量结果汇总：评级分布 + 平均 kappa。"""
    grades: Dict[str, int] = {}
    kappas: List[float] = []
    for rep in reports.values():
        g = rep.grade or "-"
        grades[g] = grades.get(g, 0) + 1
        k = rep.agreements.get("kappa")
        if k is not None:
            kappas.append(k.value)
    return {
        "count": len(reports),
        "grades": grades,
        "mean_kappa": round(sum(kappas) / len(kappas), 4) if kappas else 0.0,
    }
