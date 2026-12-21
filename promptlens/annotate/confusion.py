"""混淆矩阵报告（第 2 层，纯函数）。

kappa 只给一个数字；要看清「裁判错在哪个方向」得看混淆矩阵：
真正例 / 假正例 / 真负例 / 假负例 + 精确率 / 召回率 / F1。
"""

from __future__ import annotations

from typing import Dict, Sequence


def binary_report(truth: Sequence[str], pred: Sequence[str]) -> Dict[str, object]:
    """二分类（PASS=正类）的混淆矩阵与派生指标。

    ABSTAIN 不计入任何格 —— 它既不是正例也不是负例。
    """
    tp = fp = tn = fn = 0
    for t, p in zip(truth, pred):
        if t == "PASS" and p == "PASS":
            tp += 1
        elif t == "FAIL" and p == "PASS":
            fp += 1
        elif t == "FAIL" and p == "FAIL":
            tn += 1
        elif t == "PASS" and p == "FAIL":
            fn += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)
          if (precision + recall) else 0.0)
    acc = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) else 0.0

    return {
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "accuracy": round(acc, 4),
    }


def class_balance(verdicts: Sequence[str]) -> Dict[str, float]:
    """各类占比 —— 极度不平衡时 kappa 会失真，需要看这个。"""
    n = len(verdicts)
    if not n:
        return {}
    out: Dict[str, float] = {}
    for v in verdicts:
        out[v] = out.get(v, 0.0) + 1.0
    return {k: round(v / n, 4) for k, v in out.items()}


def confusion_matrix_dict(truth: Sequence[str], pred: Sequence[str],
                          labels: Sequence[str]) -> Dict[str, Dict[str, int]]:
    m = {a: {b: 0 for b in labels} for a in labels}
    for t, p in zip(truth, pred):
        if t in m and p in m[t]:
            m[t][p] += 1
    return m
