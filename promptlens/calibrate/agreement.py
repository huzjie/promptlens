"""judge ↔ 人工标注 一致性（第 3 层）。

三把尺子:
- 原始一致率: 直观，但会被「全判 PASS」刷高
- Cohen's kappa: 扣掉随机一致
- per-judge 一致率: 一眼看出哪个裁判特别不准
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence

from ..annotate.stats import cohen_kappa, raw_agreement
from ..contract.models import Agreement, Annotation, JudgeVerdict


def judge_vs_gold(verdicts: Sequence[JudgeVerdict],
                  gold: Dict[str, Annotation],
                  labels: Sequence[str] = ("PASS", "FAIL"),
                  judge: Optional[str] = None) -> Dict[str, Agreement]:
    """单个（或全部同名）裁判 与 gold 的一致性。"""
    picked = [v for v in verdicts
              if v.item_id in gold and (judge is None or v.judge == judge)]
    if not picked:
        return {
            "raw": Agreement("raw_agreement", 0.0, 0, {"note": "无可比样本"}),
            "kappa": Agreement("cohen_kappa", 0.0, 0, {"note": "无可比样本"}),
            "abstain_rate": Agreement("abstain_rate", 0.0, 0),
        }
    truth = [gold[v.item_id].verdict for v in picked]
    pred = [v.verdict for v in picked]
    ra, n = raw_agreement(truth, pred)
    k = cohen_kappa(truth, pred, labels)
    ab = sum(1 for v in picked if v.verdict == "ABSTAIN")
    return {
        "raw": Agreement("raw_agreement", round(ra, 4), n),
        "kappa": k,
        "abstain_rate": Agreement(
            "abstain_rate", round(ab / n, 4) if n else 0.0, n),
    }


def per_judge_agreement(verdicts: Sequence[JudgeVerdict],
                        gold: Dict[str, Annotation]) -> Dict[str, Dict[str, Agreement]]:
    """按裁判名字分组算一致性。"""
    names: List[str] = []
    for v in verdicts:
        if v.judge not in names:
            names.append(v.judge)
    return {name: judge_vs_gold([v for v in verdicts if v.judge == name], gold)
            for name in names}


def krippendorff_alpha(ratings: Sequence[Sequence[Optional[str]]],
                       values: Sequence[str] = ("PASS", "FAIL")) -> Agreement:
    """多评价者名义型 Krippendorff's alpha。

    ratings: n_units 个 unit，每个 unit 是若干评价者标签（None=缺失）。
    按定义用 coincidence 计数: 每个 unit 内两两对比，m>=2 才算一个可比对；
    缺失（None 或不在 values 内）不参与，也**不计为一致** ——
    否则「多数人弃权」会被算成高一致。
    """
    freq = {v: 0 for v in values}
    total_labels = 0
    total_pairs = 0
    disagree = 0

    for unit in ratings:
        labs = [x for x in unit if x in freq]
        m = len(labs)
        for lab in labs:
            freq[lab] += 1
            total_labels += 1
        if m < 2:
            continue
        for i in range(m):
            for j in range(i + 1, m):
                total_pairs += 1
                if labs[i] != labs[j]:
                    disagree += 1

    if total_pairs == 0 or total_labels < 2:
        return Agreement("krippendorff_alpha", 0.0, 0,
                         {"note": "无可比标注（需至少一个 unit 有 ≥2 个标签）"})

    d_o = disagree / total_pairs
    denom = total_labels * total_labels - total_labels
    d_e = 0.0
    for a in values:
        for b in values:
            if a != b:
                d_e += freq[a] * freq[b] / denom
    if d_e == 0:
        return Agreement("krippendorff_alpha", 0.0, total_pairs,
                         {"note": "所有标签同属一类，alpha 无定义"})
    alpha = 1.0 - d_o / d_e
    return Agreement("krippendorff_alpha", round(alpha, 4), total_pairs,
                     {"d_o": round(d_o, 4), "d_e": round(d_e, 4)})
