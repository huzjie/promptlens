"""数据模型（第 0 层，纯数据 + 不变量校验）。

设计要点:
- 所有模型用 ``__post_init__`` 做归一化, 避免「最自然的写法反而挂」。
- ``Verdict`` 是一等公民: 裁判结论不是裸字符串, 而是带置信度与
  解析来源的对象 —— 解析失败必须可见, 不能被静默当成某个分数。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from .errors import ContractError

VERDICT_VALUES = ("PASS", "FAIL", "ABSTAIN")
SEVERITIES = ("info", "low", "medium", "high", "critical")
SEVERITY_RANK = {s: i for i, s in enumerate(SEVERITIES)}


@dataclass
class Dimension:
    """评分维度: 一条 rubric 的最小单位。

    ``weight`` 是归一化前的相对权重; 评分表加载时会除总权重。
    ``scale`` 只在 ``kind == "numeric"`` 时有意义, 默认 1-5。
    """

    key: str
    title: str
    description: str = ""
    weight: float = 1.0
    kind: str = "boolean"              # boolean | numeric | severity
    scale_max: int = 5
    critical: bool = False
    examples: List[Dict[str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not isinstance(self.key, str) or not self.key.strip():
            raise ContractError("dimension key 不能为空")
        self.key = self.key.strip()
        if isinstance(self.weight, bool) or not isinstance(self.weight, (int, float)):
            raise ContractError("dimension %s 的 weight 必须是数字" % self.key)
        self.weight = float(self.weight)
        if self.weight < 0:
            raise ContractError("dimension %s 的 weight 不能为负" % self.key)
        if self.kind not in ("boolean", "numeric", "severity"):
            raise ContractError("dimension %s 的 kind 非法: %r"
                                % (self.key, self.kind))
        self.scale_max = int(self.scale_max)
        if self.kind == "numeric" and self.scale_max < 2:
            raise ContractError("numeric 维度 %s 的 scale_max 必须 >= 2" % self.key)


@dataclass
class Rubric:
    """评分表: 一份有序的维度集合。"""

    id: str
    title: str
    dimensions: List[Dimension]
    version: str = "1.0.0"
    description: str = ""
    default_verdict: str = "ABSTAIN"
    min_confidence: float = 0.0

    def __post_init__(self) -> None:
        if self.default_verdict not in VERDICT_VALUES:
            raise ContractError("default_verdict 非法: %r" % self.default_verdict)
        if not self.dimensions:
            raise ContractError("rubric %s 至少要有一个维度" % self.id)
        keys = [d.key for d in self.dimensions]
        if len(keys) != len(set(keys)):
            dup = sorted({k for k in keys if keys.count(k) > 1})
            raise ContractError("rubric %s 维度 key 重复: %s"
                                % (self.id, ", ".join(dup)))

    def dimension(self, key: str) -> Dimension:
        for d in self.dimensions:
            if d.key == key:
                return d
        raise KeyError(key)

    def total_weight(self) -> float:
        return sum(d.weight for d in self.dimensions if not d.critical) or 1.0

    def weighted_score(self, scores: Dict[str, float]) -> Optional[float]:
        """按权重算 0-1 归一化分; 关键维度为 0 时直接返回 0。

        关键维度(critical)一旦判 0, 加权平均没意义 —— 直接 0。
        """
        total = 0.0
        acc = 0.0
        for d in self.dimensions:
            if d.critical:
                raw = scores.get(d.key, 0.0)
                if raw <= 0:
                    return 0.0
                continue
            w = d.weight
            total += w
            acc += w * _normalize_score(d, scores.get(d.key, 0.0))
        return (acc / total) if total else 0.0


def _normalize_score(d: Dimension, raw: float) -> float:
    """把维度原始分映射到 0-1。"""
    if d.kind == "boolean":
        return 1.0 if raw >= 0.5 else 0.0
    if d.kind == "severity":
        return max(0.0, min(1.0, (raw - 1.0) / 4.0))
    top = max(1, d.scale_max)
    return max(0.0, min(1.0, raw / top))


@dataclass
class Item:
    """被评估样本: 一个问题 + 候选回答（可选参考）。"""

    id: str
    prompt: str
    response: str
    reference: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ContractError("item id 不能为空")
        if not isinstance(self.prompt, str) or not isinstance(self.response, str):
            raise ContractError("item %s 的 prompt/response 必须是字符串" % self.id)


@dataclass
class JudgeVerdict:
    """一个裁判（模型或规则）对一条样本的结论。"""

    item_id: str
    judge: str
    verdict: str
    score: float = 0.0
    confidence: float = 1.0
    dimensions: Dict[str, float] = field(default_factory=dict)
    rationale: str = ""
    position: str = ""                 # A / B / "" —— 位置偏差需要它
    parse_ok: bool = True
    raw: str = ""

    def __post_init__(self) -> None:
        self.verdict = (self.verdict or "").strip().upper()
        if self.verdict not in VERDICT_VALUES:
            # 解析失败的输出绝不能直接当 PASS —— 标成 ABSTAIN + parse_ok=False
            self.verdict = "ABSTAIN"
            self.parse_ok = False
        self.score = float(self.score)
        self.confidence = max(0.0, min(1.0, float(self.confidence)))


@dataclass
class Annotation:
    """人工标注（金标准）。"""

    item_id: str
    verdict: str
    annotator: str = "gold"
    notes: str = ""
    confidence: float = 1.0

    def __post_init__(self) -> None:
        self.verdict = (self.verdict or "").strip().upper()
        if self.verdict not in VERDICT_VALUES:
            raise ContractError("annotation verdict 非法: %r" % self.verdict)


@dataclass
class Agreement:
    """一致性指标（kappa/alpha 等）。"""

    metric: str
    value: float
    n: int = 0
    detail: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.value = float(self.value)
        self.n = int(self.n)


@dataclass
class CalibrationReport:
    """一次校准的完整结果。"""

    rubric_id: str
    n_items: int = 0
    agreements: Dict[str, Agreement] = field(default_factory=dict)
    biases: Dict[str, float] = field(default_factory=dict)
    dimension_means: Dict[str, float] = field(default_factory=dict)
    parse_failures: int = 0
    notes: List[str] = field(default_factory=list)
    grade: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rubric_id": self.rubric_id,
            "n_items": self.n_items,
            "grade": self.grade,
            "parse_failures": self.parse_failures,
            "agreements": {k: {"metric": a.metric, "value": a.value,
                               "n": a.n, "detail": a.detail}
                           for k, a in self.agreements.items()},
            "biases": dict(self.biases),
            "dimension_means": dict(self.dimension_means),
            "notes": list(self.notes),
        }
