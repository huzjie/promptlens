"""可测量的裁判偏差（第 3 层）。

只放「有明确统计口径」的探针, 每个都返回一个 0-1 的压力分数（越高
越有问题），不做形容词级评价:
- 位置偏差: A/B 对调后结论翻转的比例（成对比较）
- 长度偏差: 回答长度与得分的相关系数（Spearman 近似用 Pearson on
  normalized ranks 不便依赖, 这里直接用标准化后的 Pearson）
- 分数坍缩: 某裁判给出最多得分的占比 —— 全给同一个分数, 这意味着
  这个裁判的分辨率是 0。
"""

from __future__ import annotations

import math
from typing import Dict, List, Sequence, Tuple

from ..contract.models import JudgeVerdict


_OPPOSITE = {"A": "B", "B": "A", "TIE": "TIE"}


def _flip(winner: str) -> str:
    return _OPPOSITE.get(str(winner).strip().upper(), "TIE")


def position_bias(forward: Sequence[str],
                  reverse: Sequence[str]) -> float:
    """位置偏差: A/B 对调后结论翻转的比例。

    forward/reverse 是同一批 pair 的两次判定（winner 取值 A/B/TIE），
    **reverse 是真实把候选 A、B 换位后重新问裁判得到的**。因此一致性
    判据是「reverse == 翻转(forward)」而不是相等:
    - 正序判 A（A 更好），换位后再问应判 B（因为真正的 A 现在在 B 位）
    - 若换位后仍判 A，说明裁判被「第一个位置」吸引 —— 这就是位置偏差
    一开始写成直接比较相等，结果「恒定判 A」的弱裁判反而 0 偏差。
    """
    n = min(len(forward), len(reverse))
    if n == 0:
        return 0.0
    inconsistent = sum(
        1 for i in range(n)
        if str(reverse[i]).strip().upper() != _flip(forward[i]))
    return round(inconsistent / n, 4)


def verbosity_bias(verdicts: Sequence[JudgeVerdict],
                   lengths: Dict[str, int]) -> float:
    """长度与得分的 Pearson 相关（绝对值）。

    返回 |r|: 接近 1 说明得分几乎完全由回答长度决定。
    verdicts 的 item_id 必须能在 lengths 里查到长度, 查不到的跳过。
    """
    xs: List[float] = []
    ys: List[float] = []
    for v in verdicts:
        if v.item_id in lengths:
            xs.append(float(lengths[v.item_id]))
            ys.append(float(v.score))
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return 0.0
    return round(abs(num / (dx * dy)), 4)


def score_collapse(verdicts: Sequence[JudgeVerdict]) -> float:
    """分数坍缩: 出现频率最高的得分占总数的比例。

    1.0 = 所有样本同分, 裁判没有分辨力; 0.25 左右说明有区分度。
    只在 score 出现过 2 种以上不同值时才有意义, 但这里不特判 ——
    1.0 本身就是最坏值。
    """
    if not verdicts:
        return 0.0
    counts: Dict[float, int] = {}
    for v in verdicts:
        key = round(float(v.score), 6)
        counts[key] = counts.get(key, 0) + 1
    top = max(counts.values())
    return round(top / len(verdicts), 4)


def bias_summary(verdicts: Sequence[JudgeVerdict],
                 lengths: Dict[str, int] | None = None,
                 pairwise: Tuple[Sequence[str], Sequence[str]] | None = None) -> Dict[str, float]:
    """汇总三个偏差探针。缺失输入 -> 该探针为 0（并另行记录「未测」）。"""
    out: Dict[str, float] = {
        "position_bias": 0.0,
        "verbosity_bias": 0.0,
        "score_collapse": score_collapse(verdicts),
    }
    if pairwise is not None:
        out["position_bias"] = position_bias(pairwise[0], pairwise[1])
    if lengths:
        out["verbosity_bias"] = verbosity_bias(verdicts, lengths)
    return out
