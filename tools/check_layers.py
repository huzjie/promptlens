#!/usr/bin/env python3
"""分层检查: 上层可 import 下层，下层不能反向依赖。

层号:
  contract 0, rubric 1, annotate 2, calibrate 3, report 4, web 5, cli 6
  evals 是旁路层（可 import 生产层，生产层不得 import 它）
  顶层模块（cli.py / examples_data.py）按 6 处理

扫描到 0 条 import 直接 FAIL。
"""
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "promptlens")

LAYER = {
    "contract": 0, "rubric": 1, "annotate": 2, "calibrate": 3,
    "report": 4, "web": 5, "cli": 6,
}
BYPASS = {"evals"}


def layer_of(rel_parts):
    if not rel_parts:
        return None
    head = rel_parts[0].replace(".py", "")
    if head in LAYER:
        return LAYER[head]
    if head in BYPASS:
        return -1
    return 6


def main() -> int:
    total = 0
    violations = []
    for dirpath, _dirs, names in os.walk(PKG):
        for n in sorted(names):
            if not n.endswith(".py"):
                continue
            path = os.path.join(dirpath, n)
            rel = os.path.relpath(path, PKG).replace("\\", "/").split("/")
            src_layer = layer_of(rel)
            with open(path, encoding="utf-8") as f:
                src = f.read()
            try:
                tree = ast.parse(src)
            except SyntaxError as exc:
                violations.append("%s: 语法错误 %s" % (path, exc))
                continue
            for node in ast.walk(tree):
                if not isinstance(node, ast.ImportFrom):
                    continue
                if node.module:
                    target = node.module.split(".")[0]
                    if target in ("promptlens",):
                        # from ..xxx import: node.module 可能是 None
                        continue
                # 相对导入: level 决定往上几层
                parts = list(rel[:-1])  # 当前模块所在目录
                if node.level > 0:
                    up = node.level - 1
                    if up:
                        parts = parts[:-up] if up <= len(parts) else []
                    if node.module:
                        parts = parts + node.module.split(".")
                else:
                    continue
                if not parts:
                    continue
                total += 1
                tgt_layer = layer_of(parts)
                if src_layer == -1:          # evals 可 import 生产层
                    continue
                if tgt_layer == -1:
                    # 旁路层 evals 的环境: 只有最顶层入口 cli.py 可以挂它
                    # （doctor 子命令要调 run_doctor），其余层一律禁止 ——
                    # 否则「生产代码偷偷依赖自检脚本」就查不出来了。
                    if rel[-1] != "cli.py":
                        violations.append(
                            "%s (L%d) 反向 import 了旁路层 evals" % (rel[-1], src_layer))
                elif tgt_layer > src_layer:
                    violations.append(
                        "%s (L%d) import 了上层 %s (L%d)"
                        % (rel[-1], src_layer, parts[0], tgt_layer))
    if total == 0:
        print("分层检查：0 条 import -> FAIL")
        return 1
    if violations:
        for v in violations[:20]:
            print(" ", v)
        print("分层检查：%d 处违规" % len(violations))
        return 1
    print("分层检查：%d 条 import 全部合规" % total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
