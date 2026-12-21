#!/usr/bin/env python3
"""对抗语料评估: 逐条跑 corpora/*.jsonl 并断言期望值。

语料即测试 —— 给规则引擎写真实句子，不给正则凭空编单测。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from promptlens.annotate.calibration_curve import calibration_curve  # noqa: E402
from promptlens.annotate.parser import parse_judge_json     # noqa: E402
from promptlens.annotate.stats import cohen_kappa           # noqa: E402
from promptlens.calibrate.agreement import krippendorff_alpha  # noqa: E402
from promptlens.calibrate.bias import position_bias         # noqa: E402
from promptlens.contract.schema import validate             # noqa: E402

CORPORA = os.path.join(ROOT, "corpora")

VERDICT_SCHEMA = {
    "type": "object",
    "required": ["item_id", "verdict"],
    "properties": {
        "item_id": {"type": "string"},
        "verdict": {"type": "string", "enum": ["PASS", "FAIL", "ABSTAIN"]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "scores": {"type": "object"},
    },
}


def _rows(name):
    path = os.path.join(CORPORA, name)
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def main() -> int:
    if not os.path.isdir(CORPORA):
        print("语料检查：corpora 目录不存在 -> FAIL")
        return 1
    total = 0
    fails = []

    def _case(ok, label):
        nonlocal total
        total += 1
        if not ok:
            fails.append(label)

    for r in _rows("parser_cases.jsonl"):
        res = parse_judge_json(r["raw"])
        _case(res["verdict"] == r["expect_verdict"]
              and res["parse_ok"] == r["expect_parse_ok"],
              "parser/%s" % r["name"])
        if "expect_dim_correct" in r:
            _case(abs(res["dimensions"].get("correct", -1)
                      - r["expect_dim_correct"]) < 1e-9,
                  "parser-dim/%s" % r["name"])

    for r in _rows("judge_cases.jsonl"):
        k = cohen_kappa(r["gold"], r["judge"])
        if "expect_kappa_min" in r:
            _case(k.value >= r["expect_kappa_min"] - 1e-9, "kappa-min/%s" % r["name"])
        if "expect_kappa_max" in r:
            _case(k.value <= r["expect_kappa_max"] + 1e-9, "kappa-max/%s" % r["name"])
        if "expect_n" in r:
            _case(k.n == r["expect_n"], "kappa-n/%s" % r["name"])

    for r in _rows("bias_cases.jsonl"):
        pb = position_bias(r["forward"], r["reverse"])
        _case(abs(pb - r["expect_position_bias"]) < 1e-3,
              "bias/%s" % r["name"])

    for r in _rows("alpha_cases.jsonl"):
        a = krippendorff_alpha([[*u] for u in r["ratings"]])
        if "expect_alpha_min" in r:
            _case(a.value >= r["expect_alpha_min"] - 1e-9, "alpha-min/%s" % r["name"])
        if "expect_alpha_max" in r:
            _case(a.value <= r["expect_alpha_max"] + 1e-9, "alpha-max/%s" % r["name"])

    if total == 0:
        print("语料检查：0 条语料 -> FAIL")
        return 1

    for r in _rows("schema_cases.jsonl"):
        errs = validate(r["value"], VERDICT_SCHEMA)
        _case((len(errs) == 0) == r["expect_ok"], "schema/%s" % r["name"])

    for r in _rows("curve_cases.jsonl"):
        c = calibration_curve(r["verdicts"])
        if "expect_ece_max" in r:
            _case(c["ece"] <= r["expect_ece_max"] + 1e-6,
                  "curve-max/%s" % r["name"])
        if "expect_ece_min" in r:
            _case(c["ece"] >= r["expect_ece_min"] - 1e-6,
                  "curve-min/%s" % r["name"])

    n_files = len([f for f in os.listdir(CORPORA) if f.endswith(".jsonl")])
    if fails:
        for f in fails[:20]:
            print("  FAIL", f)
        print("语料检查：%d/%d 通过" % (total - len(fails), total))
        return 1
    print("语料检查：%d 条全部通过（%d 个语料文件）" % (total, n_files))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
