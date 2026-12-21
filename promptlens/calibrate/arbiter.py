"""多裁判仲裁（第 3 层）。

单裁判不可信时, 用多个裁判投票 —— 但投票也有坑:
- 平票怎么定 -> 默认降为 ABSTAIN（不猜）
- 「裁判可信度」要用 kappa 加权, 而不是一人一票
- 缺失值（某裁判没评某条）不能当成 ABSTAIN 计入票数

被 adjudicate() 取代的朴素做法（多数票不看权重）对「两个 0.4 的
弱裁判 + 一个 0.8 的强裁判」会错误采信多数派。
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence

from ..contract.models import Agreement, JudgeVerdict

VOTE_META_KEY = "judge_weights"


def _vote(verdicts: Sequence[JudgeVerdict],
          weights: Dict[str, float]) -> str:
    """加权投票。平票 -> ABSTAIN。"""
    tally: Dict[str, float] = {"PASS": 0.0, "FAIL": 0.0}
    counted = 0
    for v in verdicts:
        if v.verdict == "ABSTAIN":
            continue
        w = weights.get(v.judge, 1.0)
        if w <= 0:
            continue
        tally[v.verdict] += w
        counted += 1
    if counted == 0:
        return "ABSTAIN"
    if abs(tally["PASS"] - tally["FAIL"]) < 1e-9:
        return "ABSTAIN"
    return "PASS" if tally["PASS"] > tally["FAIL"] else "FAIL"


def adjudicate(verdicts: Sequence[JudgeVerdict],
               weights: Optional[Dict[str, float]] = None) -> str:
    """按裁判权重汇总一个 item 的最终结论。

    verdicts 必须是同一个 item 的。weight 缺省 1.0。
    """
    if not verdicts:
        return "ABSTAIN"
    w = dict(weights or {})
    return _vote(verdicts, w)


def adjudicate_all(verdicts: Sequence[JudgeVerdict],
                   weights: Optional[Dict[str, float]] = None) -> Dict[str, str]:
    """按 item 分组后逐个仲裁, 返回 {item_id: verdict}。"""
    groups: Dict[str, List[JudgeVerdict]] = {}
    for v in verdicts:
        groups.setdefault(v.item_id, []).append(v)
    return {iid: adjudicate(vs, weights) for iid, vs in groups.items()}


def weights_from_agreement(per_judge: Dict[str, Dict[str, Agreement]],
                           floor: float = 0.0) -> Dict[str, float]:
    """把每个裁判的 kappa 当权重（clip 到 >= floor）。

    kappa 可能为负（比随机还差）-> 截到 floor，否则负数权重会把
    投票符号翻反。

    ⚠️ 样本数太小时 kappa 会退化成 0（单类/单样本时公式无定义，按约定
    记 0）。直接拿 0 当权重会让所有裁判在平票时全部 ABSTAIN ——
    所以 ``n < MIN_KAPPA_N`` 的裁判回退到权重 1.0（无信息 = 等权），
    而不是 0（无信息 ≠ 不可信）。
    """
    out: Dict[str, float] = {}
    for name, ag in per_judge.items():
        k = ag.get("kappa")
        if k is None:
            out[name] = 1.0
            continue
        if k.n < MIN_KAPPA_N:
            out[name] = 1.0
            continue
        out[name] = max(floor, k.value)
    return out


MIN_KAPPA_N = 3


def jury_agreement(verdicts: Sequence[JudgeVerdict]) -> Dict[str, int]:
    """裁判之间的一致性分布: 每个 item 上几位裁判意见完全一致的统计。"""
    groups: Dict[str, List[JudgeVerdict]] = {}
    for v in verdicts:
        groups.setdefault(v.item_id, []).append(v)
    stat = {"unanimous": 0, "split": 0, "single": 0, "all_abstain": 0}
    for vs in groups.values():
        if len(vs) == 1:
            stat["single"] += 1
            continue
        labels = {v.verdict for v in vs}
        if labels == {"ABSTAIN"}:
            stat["all_abstain"] += 1
        elif len(labels) == 1:
            stat["unanimous"] += 1
        else:
            stat["split"] += 1
    return stat
