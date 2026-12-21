# 配方 2：从乱七八糟的模型输出里抠出结论

模型经常返回带解释、带围栏的 JSON。

```python
from promptlens.annotate.parser import parse_judge_json

r = parse_judge_json("""我的判断：
```json
{"verdict":"通过","scores":{"correct":1},"confidence":0.9}
```""")
# {'verdict': 'PASS', 'confidence': 0.9, 'dimensions': {'correct': 1.0},
#  'parse_ok': True, ...}
```

救不回来时：
```python
r = parse_judge_json("完全不是 JSON")
# {'verdict': 'ABSTAIN', 'parse_ok': False, ...}
```

统计 `parse_ok=False` 的比例（calibrate 的 `parse_failures`），
它上升 = 模型输出格式变差。
