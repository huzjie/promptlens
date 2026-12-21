#!/usr/bin/env python3
"""跑全部示例（examples/NN_*.py），任一非 0 退出即 FAIL。"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(ROOT, "examples")


def main() -> int:
    names = sorted(f for f in os.listdir(EX)
                   if f[:2].isdigit() and f.endswith(".py"))
    if not names:
        print("示例：0 个 -> FAIL")
        return 1
    failed = []
    for name in names:
        p = subprocess.run([sys.executable, os.path.join(EX, name)], cwd=ROOT,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=180)
        if p.returncode != 0:
            failed.append(name)
            print("  FAIL %s\n%s" % (name, (p.stderr or p.stdout)[-500:]))
    print("示例：%d/%d 通过" % (len(names) - len(failed), len(names)))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
