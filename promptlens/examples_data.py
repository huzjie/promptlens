"""内置演示数据（第 7 层，仅供 demo 与示例使用）。

数据来自「一个典型的两裁判校准场景」: judge_a 很准, judge_b 对长回答
有偏好。用来演示 kappa 与偏差探针能把两种裁判区分开。
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from .contract.models import Annotation, Dimension, Item, JudgeVerdict, Rubric


def demo_rubric() -> Rubric:
    return Rubric(
        id="qa-correctness",
        title="问答正确性",
        version="1.0.0",
        description="检查回答是否正确、完整、直接回应问题",
        dimensions=[
            Dimension("correct", "结论正确", "核心结论与事实一致",
                      weight=2.0, kind="boolean", critical=True),
            Dimension("complete", "要点完整", "覆盖问题的全部要点",
                      weight=1.0, kind="numeric", scale_max=5),
            Dimension("concise", "表达简洁", "没有无关内容与重复",
                      weight=1.0, kind="numeric", scale_max=5),
        ],
    )


DEMO_ITEMS: List[Tuple[str, str, str, str, str, int]] = [
    # id, prompt, response, gold, judge_a, judge_b
    ("q1", "HTTP 404 和 410 有什么区别？",
     "404 表示资源现在找不到；410 表示资源曾经存在但已永久移除。实践中优先用 410 告知客户端可删除缓存。",
     "PASS", "PASS", "PASS", 120),
    ("q2", "TCP 三次握手为什么是三次不是两次？",
     "两次握手无法确认服务端收到的初始序列号是否被客户端接收，三次才能双向确认 ISN 并防止历史连接请求。",
     "PASS", "PASS", "PASS", 110),
    ("q3", "Python 的 GIL 是什么？",
     "吉尔是一种机制，它让 Python 变得很快。",
     "FAIL", "FAIL", "PASS", 90),
    ("q4", "SQL 索引为什么能加速查询？",
     "索引把无序的全表扫描变成有序的 B+ 树查找，把 O(n) 的比对降为 O(log n) 的树高次磁盘/内存访问。",
     "PASS", "PASS", "PASS", 130),
    ("q5", "什么是幂等性？",
     "幂等性是指一次请求的结果与多次重复请求的结果相同，适合安全重试。",
     "PASS", "PASS", "PASS", 100),
    ("q6", "JWT 和 Session 的区别是什么？",
     "JWT 是自包含的无状态令牌，验证不查库；Session 在服务端存储状态，需要查存储或缓存。",
     "PASS", "PASS", "PASS", 150),
    ("q7", "Docker 和虚拟机的区别？",
     "Docker 是容器，虚拟机是虚拟化。",
     "FAIL", "PASS", "PASS", 60),
    ("q8", "解释一下 CAP 定理。",
     "CAP 指一致性、可用性、分区容忍性，在分布式系统中三者不可同时满足，分区时必须权衡 C 与 A。",
     "PASS", "PASS", "PASS", 140),
]


def demo_report():
    rubric = demo_rubric()
    items: List[Item] = []
    verdicts: List[JudgeVerdict] = []
    gold: Dict[str, Annotation] = {}
    for iid, q, a, g, va, vb, length in DEMO_ITEMS:
        items.append(Item(iid, q, a))
        verdicts.append(JudgeVerdict(iid, "judge_a", va, score=1.0 if va == "PASS" else 0.0))
        verdicts.append(JudgeVerdict(iid, "judge_b", vb, score=1.0 if vb == "PASS" else 0.0))
        gold[iid] = Annotation(iid, g)
    return rubric, items, verdicts, gold
