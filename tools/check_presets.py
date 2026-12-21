#!/usr/bin/env python3
"""评分表预设检查: 每份都合法、可 lint、且彼此有区分度。

「有区分度」的判据: 任意两份预设的维度 key 集合不能完全相同
（复制粘贴改个名字的假预设会被抓出来）。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from promptlens.rubric.lint import lint_rubric           # noqa: E402
from promptlens.rubric.loader import RubricCatalog       # noqa: E402

CONFIGS = os.path.join(ROOT, "configs")


def main() -> int:
    cat = RubricCatalog(CONFIGS)
    names = cat.names()
    if not names:
        print("预设检查：0 份预设 -> FAIL")
        return 1
    seen = {}
    bad = 0
    total_dims = 0
    for name in names:
        r = cat.get(name)
        issues, ok = lint_rubric(r)
        if not ok:
            bad += 1
            print("  %s lint FAIL: %s" % (name, issues))
        sig = tuple(sorted(d.key for d in r.dimensions))
        if sig in seen:
            bad += 1
            print("  %s 与 %s 维度 key 完全相同，无区分度" % (name, seen[sig]))
        seen[sig] = name
        total_dims += len(r.dimensions)
    if bad:
        print("预设检查：%d 处问题" % bad)
        return 1
    print("预设检查：%d 份预设全部合法且有区分度（%d 条维度）"
          % (len(names), total_dims))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
