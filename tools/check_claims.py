#!/usr/bin/env python3
"""文档口径守门: README / project.json 里的数字必须与实测一致。

经验(12-13): 规模数字必须在全部测试补完之后重新统计再定稿，
别沿用中途快照。这里就是把「文档说的数」和「实际数」对一遍。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _count_tests():
    n = 0
    tests = os.path.join(ROOT, "tests")
    for f in os.listdir(tests):
        if f.startswith("test_") and f.endswith(".py"):
            with open(os.path.join(tests, f), encoding="utf-8") as fh:
                n += len(re.findall(r"^\s+def test_", fh.read(), re.M))
    return n


def _count_configs():
    d = os.path.join(ROOT, "configs")
    return len([x for x in os.listdir(d) if x.endswith(".json")])


def _count_examples():
    d = os.path.join(ROOT, "examples")
    return len([x for x in os.listdir(d)
                if x[:2].isdigit() and x.endswith(".py")])


def _count_docs():
    n = 0
    for d, _s, files in os.walk(os.path.join(ROOT, "docs")):
        n += len([x for x in files if x.endswith(".md")])
    for x in os.listdir(ROOT):
        if x.endswith(".md"):
            n += 1
    return n


def _count_py():
    n = 0
    for d, _s, files in os.walk(ROOT):
        if "__pycache__" in d:
            continue
        n += len([x for x in files if x.endswith(".py")])
    return n


def _count_lines():
    total = 0
    for d, _s, files in os.walk(os.path.join(ROOT, "promptlens")):
        if "__pycache__" in d:
            continue
        for f in files:
            if f.endswith(".py"):
                with open(os.path.join(d, f), encoding="utf-8") as fh:
                    total += len(fh.readlines())
    return total


def main() -> int:
    actual = {
        "tests": _count_tests(),
        "configs": _count_configs(),
        "examples": _count_examples(),
        "docs": _count_docs(),
        "py": _count_py(),
        "lines": _count_lines(),
    }
    print("实测: %s" % actual)

    bad = 0
    with open(os.path.join(ROOT, "project.json"), encoding="utf-8") as f:
        import json
        data = json.load(f)
    summary = data.get("summary", "")

    m = re.search(r"(\d+)\s*条单测", summary)
    if m and int(m.group(1)) != actual["tests"]:
        print("  project.json 说 %s 条单测，实测 %d" % (m.group(1), actual["tests"]))
        bad += 1
    m = re.search(r"(\d+)\s*份.*?预设", summary)
    if m and int(m.group(1)) != actual["configs"]:
        print("  project.json 说 %s 份预设，实测 %d"
              % (m.group(1), actual["configs"]))
        bad += 1
    m = re.search(r"(\d+)\s*个.*?示例", summary)
    if m and int(m.group(1)) != actual["examples"]:
        print("  project.json 说 %s 个示例，实测 %d"
              % (m.group(1), actual["examples"]))
        bad += 1

    # README 首段里的数字同样校验（只校验「条单测」）
    readme = os.path.join(ROOT, "README.md")
    if os.path.isfile(readme):
        with open(readme, encoding="utf-8") as f:
            txt = f.read()
        m = re.search(r"(\d+)\s*条单测", txt)
        if m and int(m.group(1)) != actual["tests"]:
            print("  README 说 %s 条单测，实测 %d" % (m.group(1), actual["tests"]))
            bad += 1

    if bad:
        print("口径检查：%d 处不一致" % bad)
        return 1
    print("口径检查：通过（数字与实测一致）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
