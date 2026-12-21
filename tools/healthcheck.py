#!/usr/bin/env python3
"""部署前健康检查: 项目结构 / 关键文件 / 可导入 / 版本一致。"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

CHECKS = []


def _add(name):
    def deco(fn):
        CHECKS.append((name, fn))
        return fn
    return deco


@_add("pyproject 存在且可解析")
def _c1():
    p = os.path.join(ROOT, "pyproject.toml")
    if not os.path.isfile(p):
        return False
    with open(p, encoding="utf-8") as f:
        txt = f.read()
    return "[project]" in txt and "promptlens" in txt


@_add("包可导入且版本号存在")
def _c2():
    import promptlens
    return isinstance(promptlens.__version__, str) and promptlens.__version__


@_add("configs 下预设 >= 10 份")
def _c3():
    d = os.path.join(ROOT, "configs")
    return os.path.isdir(d) and len(
        [x for x in os.listdir(d) if x.endswith(".json")]) >= 10


@_add("corpora 目录 >= 4 个语料文件")
def _c4():
    d = os.path.join(ROOT, "corpora")
    return os.path.isdir(d) and len(
        [x for x in os.listdir(d) if x.endswith(".jsonl")]) >= 4


@_add("examples 目录 >= 12 个示例")
def _c5():
    d = os.path.join(ROOT, "examples")
    return os.path.isdir(d) and len(
        [x for x in os.listdir(d) if x.startswith(tuple("0123456789"))
         and x.endswith(".py")]) >= 12


@_add("docs 目录存在且含 ADR")
def _c6():
    d = os.path.join(ROOT, "docs", "adr")
    return os.path.isdir(d) and len(os.listdir(d)) >= 5


@_add("deploy 五套部署配置齐全")
def _c7():
    d = os.path.join(ROOT, "deploy")
    for sub in ("docker", "k8s", "helm", "systemd", "nginx"):
        if not os.path.isdir(os.path.join(d, sub)):
            return False
    return True


@_add(".github/workflows 有 CI")
def _c8():
    d = os.path.join(ROOT, ".github", "workflows")
    return os.path.isdir(d) and any(
        x.endswith(".yml") for x in os.listdir(d))


@_add("project.json 字段齐全")
def _c9():
    p = os.path.join(ROOT, "project.json")
    if not os.path.isfile(p):
        return False
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    for k in ("name", "summary", "hotspot", "capabilities"):
        if not data.get(k):
            return False
    return True


@_add("README 首屏存在")
def _c10():
    p = os.path.join(ROOT, "README.md")
    if not os.path.isfile(p):
        return False
    with open(p, encoding="utf-8") as f:
        return len(f.read()) > 500


def main() -> int:
    passed = 0
    for name, fn in CHECKS:
        try:
            ok = bool(fn())
        except Exception as exc:                # noqa: BLE001
            ok = False
            print("  [FAIL] %s: %s" % (name, exc))
            continue
        print("  [%s] %s" % ("PASS" if ok else "FAIL", name))
        passed += 1 if ok else 0
    print("healthcheck: %d/%d 通过" % (passed, len(CHECKS)))
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
