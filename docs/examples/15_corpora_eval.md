# 15_corpora_eval

15: 对抗语料评估 —— 语料即测试，给规则引擎写真实句子。

## 运行

```bash
python examples/15_corpora_eval.py
```

## 源码

```python
"""15: 对抗语料评估 —— 语料即测试，给规则引擎写真实句子。"""
import json
import os
import _bootstrap  # noqa: F401
from promptlens.annotate.parser import parse_judge_json
from promptlens.annotate.stats import cohen_kappa
from promptlens.calibrate.agreement import krippendorff_alpha
from promptlens.calibrate.bias import position_bias


def _rows(name):
    path = os.path.join(_bootstrap.ROOT, "corpora", name)
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def main() -> None:
    fail = 0
    for r in _rows("parser_cases.jsonl"):
        res = parse_judge_json(r["raw"])
        if res["verdict"] != r["expect_verdict"] or res["parse_ok"] != r["expect_parse_ok"]:
            fail += 1
            print("parser 不符合预期:", r["name"], res)
        if "expect_dim_correct" in r:
            if abs(res["dimensions"].get("correct", -1) - r["expect_dim_correct"]) > 1e-9:
                fail += 1
                print("dim 不符合预期:", r["name"], res)
    _bootstrap.check(fail == 0, "parser 语料全部符合")

    fail = 0
    for r in _rows("judge_cases.jsonl"):
        k = cohen_kappa(r["gold"], r["judge"])
        if "expect_kappa_min" in r and k.value < r["expect_kappa_min"] - 1e-9:
            fail += 1
            print("kappa 过低:", r["name"], k.value)
        if "expect_kappa_max" in r and k.value > r["expect_kappa_max"] + 1e-9:
            fail += 1
            print("kappa 过高:", r["name"], k.value)
        if "expect_n" in r and k.n != r["expect_n"]:
            fail += 1
            print("n 不对:", r["name"], k.n)
    _bootstrap.check(fail == 0, "kappa 语料全部符合")

    fail = 0
    for r in _rows("bias_cases.jsonl"):
        pb = position_bias(r["forward"], r["reverse"])
        if abs(pb - r["expect_position_bias"]) > 1e-3:
            fail += 1
            print("position_bias 不符:", r["name"], pb)
    _bootstrap.check(fail == 0, "bias 语料全部符合")

    fail = 0
    for r in _rows("alpha_cases.jsonl"):
        a = krippendorff_alpha([[*u] for u in r["ratings"]])
        if "expect_alpha_min" in r and a.value < r["expect_alpha_min"] - 1e-9:
            fail += 1
            print("alpha 过低:", r["name"], a.value)
        if "expect_alpha_max" in r and a.value > r["expect_alpha_max"] + 1e-9:
            fail += 1
            print("alpha 过高:", r["name"], a.value)
    _bootstrap.check(fail == 0, "alpha 语料全部符合")
    print("done")


if __name__ == "__main__":
    main()
```
