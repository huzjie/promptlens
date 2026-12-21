# 13_cli_calibrate_io

13: CLI calibrate —— 从 JSONL 文件跑到 JSON 报告。

## 运行

```bash
python examples/13_cli_calibrate_io.py
```

## 源码

```python
"""13: CLI calibrate —— 从 JSONL 文件跑到 JSON 报告。"""
import json
import os
import subprocess
import sys
import tempfile
import _bootstrap  # noqa: F401

CONFIGS = os.path.join(_bootstrap.ROOT, "configs")


def _write(path, lines):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for obj in lines:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        items = os.path.join(td, "items.jsonl")
        verdicts = os.path.join(td, "verdicts.jsonl")
        gold = os.path.join(td, "gold.jsonl")
        _write(items, [{"id": "i1", "prompt": "q1", "response": "answer one"},
                       {"id": "i2", "prompt": "q2", "response": "answer two"}])
        _write(verdicts, [{"item_id": "i1", "judge": "j", "verdict": "PASS"},
                          {"item_id": "i2", "judge": "j", "verdict": "FAIL"}])
        _write(gold, [{"item_id": "i1", "verdict": "PASS"},
                      {"item_id": "i2", "verdict": "FAIL"}])

        out = os.path.join(td, "rep.json")
        rc = subprocess.call([sys.executable, "-m", "promptlens", "calibrate",
                              "--rubric", os.path.join(CONFIGS, "strict-boolean.json"),
                              "--items", items, "--verdicts", verdicts,
                              "--gold", gold, "--out", out],
                             cwd=_bootstrap.ROOT)
        _bootstrap.check(rc == 0 and os.path.isfile(out), "CLI 退出码 0 且写出报告")
        with open(out, encoding="utf-8") as f:
            rep = json.load(f)
        _bootstrap.check(rep.get("rubric_id") == "strict-boolean", "报告 rubric_id 正确")
        _bootstrap.check(rep.get("grade") == "A", "完全一致 -> A")

        rc2 = subprocess.call([sys.executable, "-m", "promptlens", "calibrate",
                               "--rubric", os.path.join(CONFIGS, "strict-boolean.json"),
                               "--items", items, "--verdicts", verdicts,
                               "--gold", gold, "--md"],
                              cwd=_bootstrap.ROOT, stdout=subprocess.DEVNULL)
        _bootstrap.check(rc2 == 0, "Markdown 输出模式退出码 0")
    print("done")


if __name__ == "__main__":
    main()
```
