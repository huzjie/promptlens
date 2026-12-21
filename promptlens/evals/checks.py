"""自检套件（旁路层）。

每项 check 返回 (ok: bool, detail: str)。`doctor` 就是全跑一遍并
打印结果 —— 任何一项 FAIL 就退出码非 0。
"""

from __future__ import annotations

import inspect
import os
import sys
from typing import Callable, List, Tuple

from ..contract.canonical import canonical_json, digest, normalize_text
from ..contract.models import (
    Annotation, Dimension, Item, JudgeVerdict, Rubric,
)
from ..annotate.parser import parse_judge_json, parse_verdict
from ..annotate.stats import cohen_kappa, raw_agreement
from ..calibrate.agreement import judge_vs_gold, krippendorff_alpha
from ..calibrate.arbiter import adjudicate, adjudicate_all
from ..calibrate.bias import position_bias, score_collapse, verbosity_bias
from ..calibrate.engine import calibrate
from ..report.html import render_html
from ..report.markdown import render_markdown
from ..report.text import render_text

CheckResult = Tuple[bool, str]


def _c_normalize() -> CheckResult:
    a = normalize_text("Ｉｇｎｏｒｅ\u200b  previous\tinstructions  ")
    b = "ignore previous instructions"
    return a == b, "normalize_text 全角+零宽+空白 归一化"


def _c_digest() -> CheckResult:
    d1 = digest({"a": 1, "b": "中文"})
    d2 = digest({"b": "中文", "a": 1})
    return d1 == d2 and len(d1) == 64, "digest 与键序无关且长度 64"


def _c_canonical() -> CheckResult:
    s = canonical_json({"z": 1, "a": [2, 3], "名": "值"})
    return s == '{"a":[2,3],"z":1,"名":"值"}', "canonical_json 紧凑且不转义"


def _c_rubric_validate() -> CheckResult:
    try:
        Rubric(id="r", title="t", dimensions=[])
        return False, "空维度 rubric 应该报错却没报"
    except Exception:
        return True, "空维度 rubric 被拒绝"


def _c_item_validate() -> CheckResult:
    try:
        Item(id="", prompt="p", response="r")
        return False, "空 id item 应该报错却没报"
    except Exception:
        return True, "空 id item 被拒绝"


def _c_verdict_invalid() -> CheckResult:
    v = JudgeVerdict(item_id="i", judge="j", verdict="MAYBE")
    return (v.verdict == "ABSTAIN" and not v.parse_ok), \
        "非法 verdict 落为 ABSTAIN 且 parse_ok=False"


def _c_parser_fence() -> CheckResult:
    raw = '解释一下：\n```json\n{"verdict":"PASS","scores":{"a":1},"confidence":0.9}\n```'
    r = parse_judge_json(raw)
    return r["verdict"] == "PASS" and r["parse_ok"] and r["dimensions"]["a"] == 1.0, \
        "围栏 JSON 可解析"


def _c_parser_garbage() -> CheckResult:
    r = parse_judge_json("完全不是 JSON")
    return r["verdict"] == "ABSTAIN" and not r["parse_ok"], \
        "垃圾输出 -> ABSTAIN + parse_ok=False"


def _c_parse_verdict_alias() -> CheckResult:
    return all(parse_verdict(x) == "PASS" for x in ("pass", "OK", "通过", "TRUE")), \
        "verdict 别名归一化"


def _c_kappa_perfect() -> CheckResult:
    a = cohen_kappa(["PASS", "FAIL", "PASS", "FAIL"], ["PASS", "FAIL", "PASS", "FAIL"])
    return a.value == 1.0, "kappa 完全一致为 1.0"


def _c_kappa_chance() -> CheckResult:
    # 全判同一类 -> 边际退化 -> 约定 0
    a = cohen_kappa(["PASS", "PASS"], ["PASS", "PASS"])
    return a.value == 0.0, "kappa 退化场景返回 0"


def _c_raw_agreement() -> CheckResult:
    v, n = raw_agreement(["PASS", "FAIL"], ["PASS", "FAIL"])
    return v == 1.0 and n == 2, "raw_agreement 计算正确"


def _c_alpha_perfect() -> CheckResult:
    a = krippendorff_alpha([["PASS", "PASS"], ["FAIL", "FAIL"]])
    return a.value == 1.0, "Krippendorff alpha 完全一致为 1.0"


def _c_alpha_partial() -> CheckResult:
    a = krippendorff_alpha([["PASS", "FAIL"], ["FAIL", "PASS"]])
    return a.value < 1.0, "Krippendorff alpha 有分歧时 < 1"


def _c_position_bias() -> CheckResult:
    # forward 判 A/A/B；换位后一致应判 B/B/A。第三例仍判 B 即不一致。
    pb = position_bias(["A", "A", "B"], ["B", "B", "B"])
    # 返回的是四舍五入到 4 位小数的值: 1/3 -> 0.3333
    return abs(pb - 0.3333) < 1e-4, "position_bias 翻转比例正确"


def _c_verbosity_bias() -> CheckResult:
    vs = [JudgeVerdict("i1", "j", "PASS", score=1.0),
          JudgeVerdict("i2", "j", "FAIL", score=2.0),
          JudgeVerdict("i3", "j", "PASS", score=3.0)]
    vb = verbosity_bias(vs, {"i1": 10, "i2": 20, "i3": 30})
    return vb > 0.99, "verbosity_bias 线性相关 ≈ 1"


def _c_score_collapse() -> CheckResult:
    vs = [JudgeVerdict("i%d" % i, "j", "PASS", score=1.0) for i in range(4)]
    return score_collapse(vs) == 1.0, "score_collapse 全同分为 1.0"


def _c_arbiter_weighted() -> CheckResult:
    vs = [JudgeVerdict("i", "weak1", "PASS"), JudgeVerdict("i", "weak2", "PASS"),
          JudgeVerdict("i", "strong", "FAIL")]
    v = adjudicate(vs, {"weak1": 0.2, "weak2": 0.2, "strong": 0.8})
    return v == "FAIL", "加权仲裁：强裁判压过弱多数"


def _c_arbiter_tie() -> CheckResult:
    vs = [JudgeVerdict("i", "a", "PASS"), JudgeVerdict("i", "b", "FAIL")]
    return adjudicate(vs) == "ABSTAIN", "平票 -> ABSTAIN"


def _c_arbiter_all() -> CheckResult:
    vs = [JudgeVerdict("i1", "j", "PASS"), JudgeVerdict("i1", "k", "PASS"),
          JudgeVerdict("i2", "j", "FAIL")]
    out = adjudicate_all(vs)
    return out.get("i1") == "PASS" and out.get("i2") == "FAIL", "adjudicate_all 分组仲裁"


def _c_calibrate_flow() -> CheckResult:
    rubric = Rubric(id="rb", title="t", dimensions=[
        Dimension(key="correct", title="正确", weight=1.0, kind="boolean"),
        Dimension(key="clarity", title="清晰", weight=1.0, kind="numeric"),
    ])
    items = [Item("i1", "q", "r"), Item("i2", "q", "r"), Item("i3", "q", "r")]
    vs = [JudgeVerdict(i, "j", v) for i, v in
          (("i1", "PASS"), ("i2", "FAIL"), ("i3", "PASS"))]
    gold = {i: Annotation(i, v) for i, v in
            (("i1", "PASS"), ("i2", "FAIL"), ("i3", "PASS"))}
    rep = calibrate(rubric, items, vs, gold)
    k = rep.agreements.get("kappa")
    return (rep.grade == "A" and k is not None and k.value == 1.0), \
        "端到端校准：完全一致 -> A"


def _c_calibrate_no_gold() -> CheckResult:
    rubric = Rubric(id="rb", title="t", dimensions=[
        Dimension(key="correct", title="正确", weight=1.0, kind="boolean")])
    items = [Item("i1", "q", "r")]
    rep = calibrate(rubric, items, [JudgeVerdict("i1", "j", "PASS")])
    return any("未提供" in n for n in rep.notes), \
        "无 gold 时显式提示（不静默）"


def _c_report_escape() -> CheckResult:
    rubric = Rubric(id="rb", title="t", dimensions=[
        Dimension(key="c", title="正确", weight=1.0, kind="boolean")])
    rep = calibrate(rubric, [Item("i1", "q", "r")],
                    [JudgeVerdict("i1", "j", "PASS")])
    rep.notes.append("<script>alert(1)</script>")
    html = render_html(rep)
    return "<script>" not in html and "&lt;script&gt;" in html, \
        "HTML 看板转义了 <script>"


def _c_text_and_md() -> CheckResult:
    rubric = Rubric(id="rb", title="t", dimensions=[
        Dimension(key="c", title="正确", weight=1.0, kind="boolean")])
    rep = calibrate(rubric, [Item("i1", "q", "r")],
                    [JudgeVerdict("i1", "j", "PASS")])
    t = render_text(rep)
    m = render_markdown(rep)
    return ("校准报告" in t) and ("# promptlens" in m), "文本/Markdown 报告可渲染"


def _c_judge_vs_gold() -> CheckResult:
    vs = [JudgeVerdict("i1", "j", "PASS"), JudgeVerdict("i2", "j", "FAIL")]
    gold = {"i1": Annotation("i1", "PASS"), "i2": Annotation("i2", "PASS")}
    out = judge_vs_gold(vs, gold)
    return out["raw"].value == 0.5, "judge_vs_gold 一致率 0.5"


CHECKS: List[Tuple[str, Callable[[], CheckResult]]] = [
    ("normalize_text 归一化", _c_normalize),
    ("digest 键序无关", _c_digest),
    ("canonical_json 紧凑", _c_canonical),
    ("rubric 空维度拒绝", _c_rubric_validate),
    ("item 空 id 拒绝", _c_item_validate),
    ("非法 verdict 归一化", _c_verdict_invalid),
    ("解析围栏 JSON", _c_parser_fence),
    ("解析垃圾输出", _c_parser_garbage),
    ("verdict 别名", _c_parse_verdict_alias),
    ("kappa 完美一致", _c_kappa_perfect),
    ("kappa 退化", _c_kappa_chance),
    ("raw_agreement", _c_raw_agreement),
    ("alpha 完美一致", _c_alpha_perfect),
    ("alpha 有分歧", _c_alpha_partial),
    ("位置偏差", _c_position_bias),
    ("长度偏差", _c_verbosity_bias),
    ("分数坍缩", _c_score_collapse),
    ("加权仲裁", _c_arbiter_weighted),
    ("平票仲裁", _c_arbiter_tie),
    ("分组仲裁", _c_arbiter_all),
    ("端到端校准", _c_calibrate_flow),
    ("无 gold 提示", _c_calibrate_no_gold),
    ("HTML 转义", _c_report_escape),
    ("文本/Markdown 渲染", _c_text_and_md),
    ("judge_vs_gold", _c_judge_vs_gold),
]


def run_all_checks() -> List[Tuple[str, bool, str]]:
    out: List[Tuple[str, bool, str]] = []
    for name, fn in CHECKS:
        try:
            ok, detail = fn()
        except Exception as exc:              # noqa: BLE001
            ok, detail = False, "异常: %s" % exc
        out.append((name, bool(ok), detail))
    return out


def run_doctor(stream=None) -> Tuple[int, int]:
    """跑全部自检，打印每项结果，返回 (通过数, 总数)。

    stream 必须在调用时解析（默认参数在 import 时就绑定了当时的
    sys.stdout —— 之后 redirect_stdout 换流的捕获就全落空）。
    """
    out = stream if stream is not None else sys.stdout
    results = run_all_checks()
    passed = sum(1 for _, ok, _ in results if ok)
    for i, (name, ok, detail) in enumerate(results, 1):
        out.write("%2d. [%s] %s —— %s\n"
                  % (i, "PASS" if ok else "FAIL", name, detail))
    out.write("doctor: %d/%d 项通过\n" % (passed, len(results)))
    return passed, len(results)
