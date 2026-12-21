#!/usr/bin/env python3
"""依赖检查: 扫描包内所有 .py 的 import，必须只用标准库。

扫描到 0 条 import 直接 FAIL —— 沉默失效的检查器比没有更糟。
"""
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "promptlens")

STDLIB = set(getattr(sys, "stdlib_module_names", set()))


def scan():
    files = []
    for dirpath, _dirs, names in os.walk(PKG):
        for n in names:
            if n.endswith(".py"):
                files.append(os.path.join(dirpath, n))
    return sorted(files)


def main() -> int:
    files = scan()
    if not files:
        print("依赖检查：扫描到 0 个文件 -> FAIL")
        return 1
    total_imports = 0
    bad = []
    for path in files:
        with open(path, encoding="utf-8") as f:
            src = f.read()
        try:
            tree = ast.parse(src)
        except SyntaxError as exc:
            bad.append("%s: 语法错误 %s" % (path, exc))
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    total_imports += 1
                    top = a.name.split(".")[0]
                    if top not in STDLIB and top != "promptlens":
                        bad.append("%s imports 非标准库: %s" % (path, a.name))
            elif isinstance(node, ast.ImportFrom):
                if node.level > 0:
                    total_imports += 1
                    continue
                total_imports += 1
                top = (node.module or "").split(".")[0]
                if top not in STDLIB and top != "promptlens":
                    bad.append("%s imports 非标准库: %s" % (path, node.module))
    if total_imports == 0:
        print("依赖检查：0 条 import -> FAIL")
        return 1
    if bad:
        for b in bad[:20]:
            print(" ", b)
        print("依赖检查：%d 处问题" % len(bad))
        return 1
    print("依赖检查：%d 个模块只用标准库，通过" % len(files))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
