#!/usr/bin/env python3
"""CI 门禁: 读校准报告 JSON，按阈值决定通过/失败。

    python tools/gate.py report.json --min-kappa 0.6 --max-position-bias 0.35

退出码 0 = 通过，1 = 不通过，2 = 文件/参数错误。
"""
import argparse
import json
import sys


def _get(d, *keys):
    cur = d
    for k in keys:
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            return None
    return cur


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--min-kappa", type=float, default=0.6)
    ap.add_argument("--max-position-bias", type=float, default=0.5)
    ap.add_argument("--max-verbosity-bias", type=float, default=0.6)
    ap.add_argument("--min-raw", type=float, default=0.0)
    args = ap.parse_args()

    try:
        with open(args.report, encoding="utf-8") as f:
            rep = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print("读取报告失败:", exc)
        return 2

    kappa = _get(rep, "agreements", "kappa", "value")
    raw = _get(rep, "agreements", "raw", "value")
    biases = rep.get("biases") or {}
    pb = biases.get("position_bias", 0.0)
    vb = biases.get("verbosity_bias", 0.0)

    fails = []
    if kappa is None:
        fails.append("报告里没有 kappa")
    elif kappa < args.min_kappa:
        fails.append("kappa %.4f < %.2f" % (kappa, args.min_kappa))
    if raw is not None and raw < args.min_raw:
        fails.append("raw %.4f < %.2f" % (raw, args.min_raw))
    if pb > args.max_position_bias:
        fails.append("position_bias %.4f > %.2f" % (pb, args.max_position_bias))
    if vb > args.max_verbosity_bias:
        fails.append("verbosity_bias %.4f > %.2f" % (vb, args.max_verbosity_bias))

    if fails:
        for f in fails:
            print("  FAIL", f)
        print("gate: 未通过")
        return 1
    print("gate: 通过（kappa=%.4f grade=%s）" % (kappa, rep.get("grade", "-")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
