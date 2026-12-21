# 配方 6：在 CI 里做评估门禁

```yaml
- name: 校准门禁
  run: |
    python -m promptlens calibrate --rubric qa-correctness \
      --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl \
      --json --out report.json
    python tools/gate.py report.json --min-kappa 0.6
```

`tools/gate.py` 读报告 JSON，kappa 低于阈值退出码 1 → CI 失败。

```python
# tools/gate.py 核心逻辑
import json, sys
rep = json.load(open(sys.argv[1]))
k = rep["agreements"]["kappa"]["value"]
sys.exit(0 if k >= 0.6 else 1)
```
