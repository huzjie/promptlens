"""纯文本报告（第 4 层）。"""

from __future__ import annotations

from typing import Optional

from ..contract.models import CalibrationReport


def render_text(rep: CalibrationReport, drift: Optional[dict] = None) -> str:
    lines = [
        "=" * 60,
        "promptlens 校准报告  rubric=%s  样本=%d  评级=%s"
        % (rep.rubric_id, rep.n_items, rep.grade or "-"),
        "=" * 60,
    ]
    for name, ag in rep.agreements.items():
        lines.append("  %-22s %-18s %8.4f  n=%d" % (name, ag.metric, ag.value, ag.n))
    if rep.biases:
        lines.append("-- 偏差 --")
        for k, v in rep.biases.items():
            lines.append("  %-22s %8.4f" % (k, v))
    if rep.dimension_means:
        lines.append("-- 维度均值 --")
        for k, v in sorted(rep.dimension_means.items()):
            lines.append("  %-22s %8.4f" % (k, v))
    if rep.parse_failures:
        lines.append("  ⚠ 解析失败 %d 条（已计 ABSTAIN）" % rep.parse_failures)
    for n in rep.notes:
        lines.append("  · %s" % n)
    if drift:
        lines.append("-- 漂移 --")
        lines.append("  level=%s  %s" % (drift.get("level"),
                                         "; ".join(drift.get("alerts") or []) or "无告警"))
    return "\n".join(lines)
