"""漂移检测（第 3 层）。

两天前的校准快照 vs 今天: 指标掉多少算「漂了」。
口径要固定, 否则每次都在拍脑袋:
- 阈值来自配置(默认 kappa 掉 0.10 且 abstain_rate 升 0.10 同时发生 -> 告警)
- 单指标超阈值 -> warn; 两个及以上 -> critical
"""

from __future__ import annotations

from typing import Dict, List

from ..contract.models import CalibrationReport

# 默认阈值（可被 drift_report 参数覆盖）
DEFAULT_DRIFT = {
    "kappa_drop": 0.10,
    "abstain_rise": 0.10,
    "parse_fail_rise": 0.05,
}


def drift_report(prev: CalibrationReport, cur: CalibrationReport,
                 limits: Dict[str, float] | None = None) -> Dict[str, object]:
    """比较两份校准报告, 输出漂移结论。"""
    lim = dict(DEFAULT_DRIFT)
    if limits:
        lim.update(limits)

    alerts: List[str] = []

    pk = prev.agreements.get("kappa")
    ck = cur.agreements.get("kappa")
    kappa_drop = ((pk.value - ck.value) if (pk and ck) else 0.0)
    if kappa_drop >= lim["kappa_drop"]:
        alerts.append("kappa 下降 %.3f（阈值 %.3f）" % (kappa_drop, lim["kappa_drop"]))

    pa = prev.agreements.get("abstain_rate")
    ca = cur.agreements.get("abstain_rate")
    abstain_rise = ((ca.value - pa.value) if (pa and ca) else 0.0)
    if abstain_rise >= lim["abstain_rise"]:
        alerts.append("abstain 率上升 %.3f（阈值 %.3f）"
                      % (abstain_rise, lim["abstain_rise"]))

    pf_rise = 0.0
    if prev.n_items and cur.n_items:
        pf_prev = prev.parse_failures / max(1, prev.n_items)
        pf_cur = cur.parse_failures / max(1, cur.n_items)
        pf_rise = pf_cur - pf_prev
        if pf_rise >= lim["parse_fail_rise"]:
            alerts.append("解析失败率上升 %.3f（阈值 %.3f）"
                          % (pf_rise, lim["parse_fail_rise"]))

    level = "ok"
    if len(alerts) >= 2:
        level = "critical"
    elif alerts:
        level = "warn"

    return {
        "level": level,
        "alerts": alerts,
        "kappa_drop": round(kappa_drop, 4),
        "abstain_rise": round(abstain_rise, 4),
        "parse_fail_rise": round(pf_rise, 4),
    }
