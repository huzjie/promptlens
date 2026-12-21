"""评分表静态检查（第 1 层）。

检查器返回 (问题列表, 是否通过)。扫描到 0 个维度必须 FAIL ——
沉默失效的检查器比没有更糟。
"""

from __future__ import annotations

from typing import List, Tuple

from ..contract.models import Rubric


def lint_rubric(rubric: Rubric) -> Tuple[List[str], bool]:
    issues: List[str] = []
    if not rubric.dimensions:
        issues.append("评分表没有任何维度")
        return issues, False

    for d in rubric.dimensions:
        if d.weight < 0:
            issues.append("维度 %s 权重为负" % d.key)
        if d.kind == "numeric" and d.scale_max < 2:
            issues.append("维度 %s 是 numeric 但 scale_max < 2" % d.key)
        if not d.description and not d.examples:
            issues.append("维度 %s 既无 description 也无示例 —— 裁判不知道什么算对" % d.key)

    crit = [d.key for d in rubric.dimensions if d.critical]
    # 全 critical 只在「多个维度」时是问题：单维度的 strict-boolean 评分表
    # 本意就是 0/1 门禁，不算缺陷。
    if len(crit) == len(rubric.dimensions) and len(rubric.dimensions) > 1:
        issues.append("所有维度都是 critical，加权分恒为 0/1")
    if not any(d.kind == "boolean" for d in rubric.dimensions):
        issues.append("没有 boolean 维度， verdict 的 PASS/FAIL 没有依据")

    return issues, not issues
