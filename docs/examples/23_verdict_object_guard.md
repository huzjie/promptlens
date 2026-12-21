# 23_verdict_object_guard

23: JudgeVerdict 的不变量 —— 非法输入被强制归一化。

## 运行

```bash
python examples/23_verdict_object_guard.py
```

## 源码

```python
"""23: JudgeVerdict 的不变量 —— 非法输入被强制归一化。"""
import _bootstrap  # noqa: F401
from promptlens.contract.models import JudgeVerdict


def main() -> None:
    v = JudgeVerdict("i1", "j", "奇怪的结论")
    _bootstrap.check(v.verdict == "ABSTAIN" and v.parse_ok is False,
                     "非法 verdict -> ABSTAIN + parse_ok=False")
    v2 = JudgeVerdict("i2", "j", "pass", confidence=9)
    _bootstrap.check(v2.verdict == "PASS" and v2.confidence == 1.0,
                     "小写 verdict 归一 + confidence 被夹到 1.0")
    v3 = JudgeVerdict("i3", "j", "FAIL", score="3")  # noqa: FBT003
    _bootstrap.check(v3.score == 3.0, "score 被转成 float")
    print("done")


if __name__ == "__main__":
    main()
```
