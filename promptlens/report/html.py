"""HTML 看板（第 4 层）。

只读、无写接口。所有动态内容一律 html.escape —— 报告会展示
裁判的 rationale（来自模型输出），不转义就是 XSS 入口。
"""

from __future__ import annotations

import html
from typing import Dict, List, Optional

from ..contract.models import CalibrationReport

_CSS = """
body{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;
     margin:0;padding:24px;background:#f7f7f8;color:#1f2328}
h1{font-size:22px;margin:0 0 4px}
.sub{color:#666;font-size:13px;margin-bottom:20px}
.grid{display:flex;flex-wrap:wrap;gap:14px}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:10px;
      padding:14px 18px;min-width:180px;flex:1 1 180px}
.card .k{font-size:12px;color:#666}
.card .v{font-size:24px;font-weight:700;margin-top:4px}
.grade{display:inline-block;padding:2px 10px;border-radius:6px;
       color:#fff;font-weight:700;font-size:13px}
.g-A{background:#1a7f37}.g-B{background:#0969da}
.g-C{background:#bf8700}.g-D{background:#cf222e}
table{border-collapse:collapse;width:100%;background:#fff;margin-top:16px}
th,td{border:1px solid #e5e7eb;padding:6px 10px;font-size:13px;text-align:left}
th{background:#f0f1f3}
.alert{color:#cf222e;font-weight:600}
"""

_GRADE_CLASS = {"A": "g-A", "B": "g-B", "C": "g-C", "D": "g-D"}


def _e(x: object) -> str:
    return html.escape(str(x), quote=True)


def render_html(rep: CalibrationReport,
                per_judge: Optional[Dict[str, dict]] = None,
                drift: Optional[dict] = None) -> str:
    g = (rep.grade or "-").upper()
    gc = _GRADE_CLASS.get(g, "g-D")
    cards: List[str] = []
    for name, ag in rep.agreements.items():
        cards.append(
            '<div class="card"><div class="k">%s</div>'
            '<div class="v">%.4f</div><div class="k">n=%d</div></div>'
            % (_e(name), ag.value, ag.n))
    for k, v in rep.biases.items():
        cards.append('<div class="card"><div class="k">偏差 · %s</div>'
                     '<div class="v">%.4f</div></div>' % (_e(k), v))

    dim_rows = "".join(
        "<tr><td>%s</td><td>%.4f</td></tr>" % (_e(k), v)
        for k, v in sorted(rep.dimension_means.items()))

    drift_html = ""
    if drift:
        alerts = drift.get("alerts") or []
        drift_html = (
            "<h2>漂移检测</h2><p>级别：<span class='alert'>%s</span></p><ul>%s</ul>"
            % (_e(drift.get("level")),
               "".join("<li>%s</li>" % _e(a) for a in alerts)
               or "<li>无告警</li>"))

    notes_html = ""
    if rep.notes:
        notes_html = ("<h2>备注</h2><ul>%s</ul>"
                      % "".join("<li>%s</li>" % _e(n) for n in rep.notes))

    return ("<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
            "<title>promptlens 校准看板</title><style>%s</style></head><body>"
            "<h1>promptlens 校准看板</h1>"
            "<div class='sub'>评分表 %s · 样本 %d · 解析失败 %d</div>"
            "<span class='grade %s'>评级 %s</span>"
            "<div class='grid' style='margin-top:16px'>%s</div>"
            "<h2>维度均值</h2><table><tr><th>维度</th><th>均值</th></tr>%s</table>"
            "%s%s"
            "</body></html>") % (
        _CSS, _e(rep.rubric_id), rep.n_items, rep.parse_failures,
        gc, _e(g), "".join(cards), dim_rows, notes_html, drift_html)
