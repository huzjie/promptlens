# 04_parser_recovery

04: 解析裁判输出 —— 尽力恢复 + 诚实报告失败。

## 运行

```bash
python examples/04_parser_recovery.py
```

## 源码

```python
"""04: 解析裁判输出 —— 尽力恢复 + 诚实报告失败。"""
import _bootstrap  # noqa: F401
from promptlens.annotate.parser import parse_judge_json, parse_verdict


def main() -> None:
    cases = [
        ('```json\n{"verdict":"PASS","scores":{"correct":1},"confidence":0.9}\n```', "PASS", True),
        ("我的判断：\n{\"verdict\":\"FAIL\",\"confidence\":0.7}", "FAIL", True),
        ("完全不是 JSON 的一段话", "ABSTAIN", False),
        ('{"verdict":"通过"}', "PASS", True),
        ("", "ABSTAIN", False),
    ]
    for raw, ev, ep in cases:
        r = parse_judge_json(raw)
        _bootstrap.check(r["verdict"] == ev and r["parse_ok"] == ep,
                         "%r -> %s (parse_ok=%s)" % (raw[:24], r["verdict"], r["parse_ok"]))
    _bootstrap.check(parse_verdict("未通过") == "FAIL", "中文 verdict 映射")
    print("done")


if __name__ == "__main__":
    main()
```
