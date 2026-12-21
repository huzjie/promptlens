"""Markdown 报告（第 4 层）。"""

from __future__ import annotations

from typing import Dict, List, Optional

from ..contract.models import CalibrationReport


def _table(headers: List[str], rows: List[List[str]]) -> List[str]:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return out


def render_markdown(rep: CalibrationReport,
                    per_judge: Optional[Dict[str, dict]] = None,
                    drift: Optional[dict] = None,
                    arbiter: Optional[Dict[str, str]] = None) -> str:
    lines: List[str] = [
        "# promptlens 校准报告",
        "",
        "- **评分表**: `%s`" % rep.rubric_id,
        "- **样本数**: %d" % rep.n_items,
        "- **评级**: **%s**（A≥0.80 / B≥0.60 / C≥0.40 / D<0.40）" % (rep.grade or "-"),
        "- **解析失败**: %d" % rep.parse_failures,
        "",
    ]
    if rep.agreements:
        lines += ["## 一致性", ""]
        rows = []
        for name, ag in rep.agreements.items():
            rows.append([name, ag.metric, "%.4f" % ag.value, str(ag.n)])
        lines += _table(["指标", "口径", "值", "n"], rows) + [""]

    if rep.biases:
        lines += ["## 偏差探针", ""]
        rows = [[k, "%.4f" % v] for k, v in rep.biases.items()]
        lines += _table(["探针", "分数（越高越差）"], rows) + [""]

    if rep.dimension_means:
        lines += ["## 维度均值", ""]
        rows = [[k, "%.4f" % v] for k, v in sorted(rep.dimension_means.items())]
        lines += _table(["维度", "均值"], rows) + [""]

    if per_judge:
        lines += ["## 分裁判一致性", ""]
        rows = []
        for j, ag in per_judge.items():
            k = ag.get("kappa")
            raw = ag.get("raw")
            rows.append([j, "%.4f" % (k.value if k else 0.0),
                         "%.4f" % (raw.value if raw else 0.0)])
        lines += _table(["裁判", "kappa", "raw"], rows) + [""]

    if arbiter is not None:
        lines += ["## 仲裁结果（前 10 条）", ""]
        rows = [[iid, v] for iid, v in list(arbiter.items())[:10]]
        lines += _table(["item", "仲裁结论"], rows) + [""]

    if drift:
        lines += ["## 漂移检测", "",
                  "- 级别: **%s**" % drift.get("level"),
                  "- 告警: %s" % ("; ".join(drift.get("alerts") or []) or "无"),
                  ""]

    if rep.notes:
        lines += ["## 备注", ""] + ["- %s" % n for n in rep.notes] + [""]

    return "\n".join(lines)
