#!/usr/bin/env python3
"""检查 schemas/*.json 与 configs/*.json 是否符合各自 schema。

零依赖：用 promptlens.contract.schema 的最小校验器。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from promptlens.contract.schema import validate  # noqa: E402

SCHEMAS = os.path.join(ROOT, "schemas")
CONFIGS = os.path.join(ROOT, "configs")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    if not os.path.isdir(SCHEMAS):
        print("schema 检查：schemas 目录不存在 -> FAIL")
        return 1
    schema_files = sorted(f for f in os.listdir(SCHEMAS) if f.endswith(".json"))
    if not schema_files:
        print("schema 检查：0 个 schema -> FAIL")
        return 1
    # 1) schema 自身是合法 JSON 对象
    for f in schema_files:
        doc = _load(os.path.join(SCHEMAS, f))
        if not isinstance(doc, dict) or "properties" not in doc:
            print("  %s 不是合法 schema（缺 properties）" % f)
            return 1

    # 2) 所有 configs 符合 rubric.schema.json
    rubric_schema = _load(os.path.join(SCHEMAS, "rubric.schema.json"))
    bad = 0
    configs = sorted(f for f in os.listdir(CONFIGS) if f.endswith(".json"))
    for f in configs:
        errs = validate(_load(os.path.join(CONFIGS, f)), rubric_schema)
        if errs:
            bad += 1
            print("  %s: %s" % (f, errs[:3]))
    if bad:
        print("schema 检查：%d 份配置不符合 rubric schema" % bad)
        return 1
    print("schema 检查：%d 个 schema / %d 份配置全部通过"
          % (len(schema_files), len(configs)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
