"""promptlens 命令行（第 6 层）。

子命令:
  doctor      自检套件
  lint        校验评分表
  prompt      打印裁判提示词
  parse       解析一段裁判输出文本
  calibrate   跑一次校准并输出报告（--json / --md / --html）
  arbitrate   多裁判加权仲裁
  drift       比较两份校准报告
  demo        一键跑内置样例
  serve       起只读 HTTP 看板
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List, Optional

from .annotate.datasets import load_annotations, load_items, load_verdicts
from .annotate.parser import parse_judge_json
from .calibrate.agreement import per_judge_agreement
from .calibrate.arbiter import adjudicate_all, jury_agreement, weights_from_agreement
from .calibrate.drift import drift_report
from .calibrate.engine import calibrate
from .contract.errors import ContractError
from .contract.models import Annotation, CalibrationReport, Item, JudgeVerdict, Rubric
from .evals.checks import run_doctor
from .report.html import render_html
from .report.markdown import render_markdown
from .report.text import render_text
from .rubric.lint import lint_rubric
from .rubric.loader import RubricCatalog, load_rubric_file
from .rubric.prompts import build_judge_prompt, build_pairwise_prompt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_RUBRICS = os.path.join(ROOT, "configs")


def _load_or_make_rubric(path: str) -> Rubric:
    if os.path.isfile(path):
        return load_rubric_file(path)
    # 允许传 rubric 名（在 configs/ 下找）
    cand = os.path.join(DEFAULT_RUBRICS, path if path.endswith(".json")
                        else path + ".json")
    if os.path.isfile(cand):
        return load_rubric_file(cand)
    raise SystemExit("找不到评分表: %s" % path)


def cmd_doctor(_args: argparse.Namespace) -> int:
    passed, total = run_doctor()
    return 0 if passed == total else 1


def cmd_lint(args: argparse.Namespace) -> int:
    bad = 0
    files = _rubric_files(args.paths)
    if not files:
        print("没有找到评分表文件")
        return 1
    for path in files:
        rubric = load_rubric_file(path)
        issues, ok = lint_rubric(rubric)
        print("==", os.path.basename(path), "->",
              "%s" % ("PASS" if ok else "FAIL"))
        for i in issues:
            print("   -", i)
        bad += 0 if ok else 1
    print("lint: %d/%d 份评分表通过" % (len(files) - bad, len(files)))
    return 0 if bad == 0 else 1


def _rubric_files(paths: List[str]) -> List[str]:
    out: List[str] = []
    for p in paths:
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if f.endswith(".json"):
                    out.append(os.path.join(p, f))
        elif os.path.isfile(p):
            out.append(p)
    return out


def cmd_prompt(args: argparse.Namespace) -> int:
    rubric = _load_or_make_rubric(args.rubric)
    if args.pairwise:
        a, b = args.pairwise
        print(build_pairwise_prompt(rubric, args.question or "", a, b))
    else:
        item = Item(args.item_id or "item-1", args.question or "", args.response or "")
        print(build_judge_prompt(rubric, item))
    return 0


def cmd_parse(args: argparse.Namespace) -> int:
    raw = args.text
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            raw = f.read()
    r = parse_judge_json(raw or "")
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0 if r["parse_ok"] else 1


def cmd_calibrate(args: argparse.Namespace) -> int:
    rubric = _load_or_make_rubric(args.rubric)
    items = load_items(args.items)
    verdicts = load_verdicts(args.verdicts)
    gold = load_annotations(args.gold) if args.gold else None

    lengths = None
    if args.lengths:
        lengths = {}
        for it in items:
            lengths[it.id] = len(it.response)

    pairwise = None
    if args.pairwise:
        with open(args.pairwise, encoding="utf-8") as f:
            data = json.load(f)
        pairwise = (data.get("forward") or [], data.get("reverse") or [])

    rep = calibrate(rubric, items, verdicts, gold, judge=args.judge,
                    lengths=lengths, pairwise=pairwise)

    per_judge = None
    if gold and args.per_judge:
        pj = per_judge_agreement(verdicts, gold)
        per_judge = {n: {"kappa": ag.get("kappa"), "raw": ag.get("raw")}
                     for n, ag in pj.items()}

    drift = None
    if args.baseline and os.path.isfile(args.baseline):
        with open(args.baseline, encoding="utf-8") as f:
            prev = _report_from_dict(json.load(f))
        drift = drift_report(prev, rep)

    if args.json or args.out:
        payload = rep.to_dict()
        if per_judge:
            payload["per_judge"] = {n: {k: {"metric": v.metric, "value": v.value}
                                        for k, v in d.items() if v}
                                    for n, d in per_judge.items()}
        if drift:
            payload["drift"] = drift
        text = json.dumps(payload, ensure_ascii=False, indent=2)
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(text)
            print("已写入 %s" % args.out)
        else:
            print(text)
    elif args.md:
        print(render_markdown(rep, per_judge, drift))
    elif args.html:
        print(render_html(rep, per_judge, drift))
    else:
        print(render_text(rep, drift))
    return 0


def _report_from_dict(d: Dict) -> CalibrationReport:
    from .contract.models import Agreement
    rep = CalibrationReport(rubric_id=d.get("rubric_id", ""),
                            n_items=int(d.get("n_items", 0)),
                            grade=d.get("grade", ""),
                            parse_failures=int(d.get("parse_failures", 0)),
                            biases=dict(d.get("biases") or {}),
                            dimension_means=dict(d.get("dimension_means") or {}),
                            notes=list(d.get("notes") or []))
    for k, v in (d.get("agreements") or {}).items():
        rep.agreements[k] = Agreement(v.get("metric", k), float(v.get("value", 0)),
                                      int(v.get("n", 0)), dict(v.get("detail") or {}))
    return rep


def cmd_arbitrate(args: argparse.Namespace) -> int:
    verdicts = load_verdicts(args.verdicts)
    gold = load_annotations(args.gold) if args.gold else None
    weights = None
    if gold:
        weights = weights_from_agreement(per_judge_agreement(verdicts, gold))
    out = adjudicate_all(verdicts, weights)
    print(json.dumps({"weights": weights, "verdicts": out,
                      "jury": jury_agreement(verdicts)},
                     ensure_ascii=False, indent=2))
    return 0


def cmd_drift(args: argparse.Namespace) -> int:
    with open(args.prev, encoding="utf-8") as f:
        prev = _report_from_dict(json.load(f))
    with open(args.cur, encoding="utf-8") as f:
        cur = _report_from_dict(json.load(f))
    d = drift_report(prev, cur)
    print(json.dumps(d, ensure_ascii=False, indent=2))
    return 0 if d["level"] == "ok" else 2


def cmd_serve(args: argparse.Namespace) -> int:
    from .web.server import serve
    serve(args.host, args.port, args.reports_dir or os.path.join(ROOT, "reports"))
    return 0


def cmd_demo(_args: argparse.Namespace) -> int:
    from .examples_data import demo_report
    rubric, items, verdicts, gold = demo_report()
    rep = calibrate(rubric, items, verdicts, gold,
                    lengths={it.id: len(it.response) for it in items})
    rep.grade = rep.grade or "A"
    print(render_text(rep))
    print()
    print(render_markdown(rep, None, None))
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    """对 configs/ 下全部评分表跑同一数据集，输出评级汇总。"""
    from .calibrate.batch import batch_summary, worst_first
    catalog = RubricCatalog(DEFAULT_RUBRICS)
    items = load_items(args.items)
    verdicts = load_verdicts(args.verdicts)
    gold = load_annotations(args.gold) if args.gold else None
    reports = {}
    for name in catalog.names():
        rubric = catalog.get(name)
        reports[name] = calibrate(rubric, items, verdicts, gold)
    print(json.dumps(batch_summary(reports), ensure_ascii=False, indent=2))
    print("\n最差的 5 份：")
    for name, rep in worst_first(reports)[:5]:
        print("  %-24s grade=%s" % (name, rep.grade))
    return 0


def cmd_sample(args: argparse.Namespace) -> int:
    """确定性抽样：从 items.jsonl 抽 n 条，输出到新文件。"""
    from .calibrate.sampler import deterministic_sample
    items = load_items(args.items)
    picked = deterministic_sample(items, args.n, args.seed)
    out = [{"id": i.id, "prompt": i.prompt, "response": i.response}
           for i in picked]
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            for o in out:
                f.write(json.dumps(o, ensure_ascii=False) + "\n")
        print("已写出 %d 条到 %s" % (len(out), args.out))
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="promptlens",
                                description="LLM-as-Judge 校准框架")
    sub = p.add_subparsers(dest="cmd")

    d = sub.add_parser("doctor", help="自检套件")
    d.set_defaults(func=cmd_doctor)

    L = sub.add_parser("lint", help="校验评分表")
    L.add_argument("paths", nargs="*", default=[os.path.join(ROOT, "configs")])
    L.set_defaults(func=cmd_lint)

    pr = sub.add_parser("prompt", help="打印裁判提示词")
    pr.add_argument("--rubric", required=True)
    pr.add_argument("--question", default="")
    pr.add_argument("--response", default="")
    pr.add_argument("--item-id", default="item-1")
    pr.add_argument("--pairwise", nargs=2, metavar=("A", "B"))
    pr.set_defaults(func=cmd_prompt)

    pa = sub.add_parser("parse", help="解析裁判输出")
    pa.add_argument("--text", default="")
    pa.add_argument("--file", default="")
    pa.set_defaults(func=cmd_parse)

    c = sub.add_parser("calibrate", help="运行校准")
    c.add_argument("--rubric", required=True)
    c.add_argument("--items", required=True)
    c.add_argument("--verdicts", required=True)
    c.add_argument("--gold", default="")
    c.add_argument("--judge", default=None)
    c.add_argument("--pairwise", default="")
    c.add_argument("--baseline", default="")
    c.add_argument("--lengths", action="store_true", help="用 answer 长度算长度偏差")
    c.add_argument("--per-judge", action="store_true")
    g = c.add_mutually_exclusive_group()
    g.add_argument("--json", action="store_true")
    g.add_argument("--md", action="store_true")
    g.add_argument("--html", action="store_true")
    c.add_argument("--out", default="")
    c.set_defaults(func=cmd_calibrate)

    ar = sub.add_parser("arbitrate", help="多裁判加权仲裁")
    ar.add_argument("--verdicts", required=True)
    ar.add_argument("--gold", default="")
    ar.set_defaults(func=cmd_arbitrate)

    dr = sub.add_parser("drift", help="比较两份校准报告")
    dr.add_argument("--prev", required=True)
    dr.add_argument("--cur", required=True)
    dr.set_defaults(func=cmd_drift)

    sv = sub.add_parser("serve", help="只读 HTTP 看板")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8765)
    sv.add_argument("--reports-dir", default="")
    sv.set_defaults(func=cmd_serve)

    dm = sub.add_parser("demo", help="内置样例")
    dm.set_defaults(func=cmd_demo)

    bt = sub.add_parser("batch", help="对所有评分表跑同一数据集")
    bt.add_argument("--items", required=True)
    bt.add_argument("--verdicts", required=True)
    bt.add_argument("--gold", default="")
    bt.set_defaults(func=cmd_batch)

    sm = sub.add_parser("sample", help="确定性抽样")
    sm.add_argument("--items", required=True)
    sm.add_argument("--n", type=int, default=10)
    sm.add_argument("--seed", default="0")
    sm.add_argument("--out", default="")
    sm.set_defaults(func=cmd_sample)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "cmd", None):
        parser.print_help()
        return 2
    try:
        return int(args.func(args) or 0)
    except ContractError as exc:
        print("错误: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
