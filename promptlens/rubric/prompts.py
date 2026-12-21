"""评分提示词构建（第 1 层）。

提示词是 LLM-as-Judge 的真正"代码": 输出格式、量表方向、反偏差要求
全写在这里才可版本化、可 diff、可测试。
"""

from __future__ import annotations

from typing import Dict, List, Optional

from ..contract.models import Item, Rubric

JUDGE_FORMAT_HINT = """\
只返回一个 JSON 对象，不要任何解释性文字：
{"scores": {"<维度key>": <数值>}, "verdict": "PASS|FAIL|ABSTAIN", \
"confidence": 0.0-1.0, "rationale": "一句话理由"}"""

ANTI_BIAS_RULES = """\
评分纪律（一次性读完再打分）：
1. 先读题、候选回答，再读参考（若给出）；禁止按回答长度打分。
2. 先独立给每个维度打分，再综合得出 verdict；禁止先定结论再凑分。
3. 候选回答自相矛盾或逃避问题时，对应维度给低分，不要因语气流畅加分。
4. 参考不是唯一答案：与参考不同但同样正确的，不得扣分。
5. 证据不足时 verdict 给 ABSTAIN，不要猜。"""


def _dim_block(rubric: Rubric) -> str:
    lines: List[str] = []
    for i, d in enumerate(rubric.dimensions, 1):
        scale = ("1-{0}".format(d.scale_max) if d.kind == "numeric"
                 else "0/1" if d.kind == "boolean" else "1-5")
        crit = "（关键维度）" if d.critical else ""
        lines.append("%d. %s（%s）%s：%s" % (
            i, d.key, d.title, crit, d.description or d.title))
        lines.append("   取值范围：%s；权重：%.2f" % (scale, d.weight))
        for ex in d.examples[:2]:
            lines.append("   示例：输入=「%s」 期望=%s" % (
                str(ex.get("input", ""))[:60], ex.get("expected", "?")))
    return "\n".join(lines)


def build_judge_prompt(rubric: Rubric, item: Item,
                       extra: Optional[str] = None) -> str:
    """单样本绝对评分提示词。

    位置偏差无关（只有一个候选），但长度偏差/自我偏好依然存在，
    所以 ANTI_BIAS_RULES 必须每次都带上。
    """
    parts = [
        "你是严格的评审员，正在按一份固定评分表给一条 AI 回答打分。",
        "",
        "【评分表】 %s v%s —— %s" % (rubric.id, rubric.version, rubric.title),
        _dim_block(rubric),
        "",
        "【问题】",
        item.prompt,
        "",
        "【候选回答】",
        item.response,
    ]
    if item.reference is not None:
        parts += ["", "【参考要点（不是唯一答案）】", item.reference]
    if extra:
        parts += ["", "【补充要求】", extra]
    parts += ["", ANTI_BIAS_RULES, "", JUDGE_FORMAT_HINT]
    return "\n".join(parts)


def build_pairwise_prompt(rubric: Rubric, prompt: str, a: str, b: str,
                          order_note: str = "") -> str:
    """成对比较（A/B）提示词。

    成对比较天生有位置偏差: 同两组答案，把 A/B 对调，弱裁判会得出相反结论。
    所以调用方必须每个 pair 跑两次（正序 + 反序），拿到 "A>A"/"A<B"/"平"
    的一致结论才算数 —— 这叫位置对称校验，是下面 calibrate 的核心输入。
    """
    head = "你是严格的评审员：比较两个候选回答 A 与 B，看哪一个更好。"
    if order_note:
        head += "\n" + order_note
    return "\n".join([
        head,
        "",
        "【评分表】 %s v%s —— %s" % (rubric.id, rubric.version, rubric.title),
        _dim_block(rubric),
        "",
        "【问题】",
        prompt,
        "",
        "【候选 A】",
        a,
        "",
        "【候选 B】",
        b,
        "",
        "只返回一个 JSON 对象："
        '{"winner": "A|B|TIE", "confidence": 0.0-1.0, "rationale": "一句话"}',
        "",
        "比较纪律：不要按长度/语气取胜；先逐维度比较打分再定 winner；"
        "拿不准就 TIE。",
    ])
