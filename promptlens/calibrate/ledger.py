"""校准账本（第 3 层）：一次校准的审计记录。

每次校准写一条记录：时间、评分表版本、样本数、评级、所有指标。
存在内存里的「账本」可以比较任意两次，也能导出 JSONL 存档。

为什么不直接存 CalibrationReport：
- 账本要带着「谁在什么时候跑」的元信息（run_id / timestamp）
- 账本是 append-only 的列表，而报告是单次结果
"""

from __future__ import annotations

import time
import uuid
from typing import Dict, List, Optional

from ..contract.canonical import canonical_json, digest
from ..contract.models import CalibrationReport


class LedgerEntry:
    def __init__(self, report: CalibrationReport, run_id: Optional[str] = None,
                 timestamp: Optional[float] = None,
                 labels: Optional[Dict[str, str]] = None) -> None:
        self.run_id = run_id or uuid.uuid4().hex[:12]
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.labels = dict(labels or {})
        self.report = report
        self.digest = digest({
            "run_id": self.run_id, "rubric_id": report.rubric_id,
            "grade": report.grade, "n_items": report.n_items,
            "agreements": {k: v.value for k, v in report.agreements.items()},
            "biases": report.biases,
        })

    def to_dict(self) -> Dict[str, object]:
        return {
            "run_id": self.run_id,
            "timestamp": self.timestamp,
            "labels": self.labels,
            "digest": self.digest,
            "report": self.report.to_dict(),
        }


class Ledger:
    """append-only 的校准账本。"""

    def __init__(self) -> None:
        self._entries: List[LedgerEntry] = []

    def append(self, report: CalibrationReport,
               labels: Optional[Dict[str, str]] = None) -> LedgerEntry:
        entry = LedgerEntry(report, labels=labels)
        self._entries.append(entry)
        return entry

    def __len__(self) -> int:
        return len(self._entries)

    def __iter__(self):
        return iter(self._entries)

    def latest(self) -> Optional[LedgerEntry]:
        return self._entries[-1] if self._entries else None

    def by_rubric(self, rubric_id: str) -> List[LedgerEntry]:
        return [e for e in self._entries if e.report.rubric_id == rubric_id]

    def history_grade(self, rubric_id: str) -> List[str]:
        return [e.report.grade for e in self.by_rubric(rubric_id)]

    def to_jsonl(self) -> str:
        return "\n".join(canonical_json(e.to_dict()) for e in self._entries)

    def stats(self) -> Dict[str, object]:
        grades: Dict[str, int] = {}
        for e in self._entries:
            g = e.report.grade or "-"
            grades[g] = grades.get(g, 0) + 1
        return {"total": len(self._entries), "grades": grades,
                "rubrics": sorted({e.report.rubric_id for e in self._entries})}
