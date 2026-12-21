# 命令行参考

## doctor

```
python -m promptlens doctor
```

跑 25 项自检，打印每项结果。全通过退出码 0。

## lint

```
python -m promptlens lint configs
```

校验评分表合法性。传目录或文件。退出码 0 = 全通过。

## prompt

```
python -m promptlens prompt --rubric qa-correctness \
    --question "问题" --response "回答"
python -m promptlens prompt --rubric pairwise-preference \
    --pairwise "答案 A" "答案 B"
```

打印裁判提示词（含评分纪律与输出格式约束）。

## parse

```
python -m promptlens parse --text '{"verdict":"PASS"}'
python -m promptlens parse --file judge_output.txt
```

解析一段裁判输出，输出 JSON。`parse_ok=false` 时退出码 1。

## calibrate

```
python -m promptlens calibrate \
  --rubric qa-correctness \
  --items items.jsonl \
  --verdicts verdicts.jsonl \
  --gold gold.jsonl \
  [--judge NAME] \
  [--pairwise pairwise.json] \
  [--baseline prev.json] \
  [--lengths] [--per-judge] \
  [--json | --md | --html | --out FILE]
```

| 选项 | 作用 |
|---|---|
| `--pairwise` | `{"forward": ["A",...], "reverse": ["B",...]}` 位置偏差探针 |
| `--lengths` | 用回答长度算长度偏差 |
| `--baseline` | 与上一份报告比漂移 |
| `--per-judge` | 输出每个裁判的一致率 |
| `--out` | 写 JSON 报告到文件（可后续作为 baseline） |

## arbitrate

```
python -m promptlens arbitrate --verdicts verdicts.jsonl --gold gold.jsonl
```

输出权重、仲裁结论、裁判一致性分布。

## drift

```
python -m promptlens drift --prev old.json --cur new.json
```

退出码 0 = ok，2 = 有告警。

## demo

```
python -m promptlens demo
```

内置样例：8 条样本 × 2 裁判，把一个好裁判和一个有长度偏好的差裁判对比。

## serve

```
python -m promptlens serve --port 8765 --reports-dir reports
```

只读 HTTP 服务：

- `GET /health`
- `GET /v1/latest`
- `GET /v1/reports`
- `GET /`
