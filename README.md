# promptlens

**把「让模型打分」从感觉变成可验证的工程件。**

LLM-as-Judge 现在用在评测、RAG、Agent 各种地方，但「模型打的分信不信得过」一直没人量化：
同一份回答正序/反序两次比较结论会翻转（位置偏差），长回答天然占便宜（长度偏差），
全给同一个分说明其实没有分辨力（分数坍缩）。不量这些偏差，评估数字就不可比。

promptlens 把这件事拆成四个可以独立测试的原语：**一致性**、**偏差**、**仲裁**、**漂移**。

纯 Python 3.9+，零第三方依赖。201 条单测 / 25 项 doctor 自检 / 24 份评分表预设 /
63 条对抗语料 / 32 个可跑示例。

---

## 一、解决什么问题

```
评分表(rubric)  →  裁判输出  →  一致性/偏差  →  报告
      ↓                ↓                ↓
  可 lint          诚实失败        可量化分
```

| 环节 | 朴素做法 | 本项目的做法 |
|---|---|---|
| 评分标准 | 写死在 prompt 里 | 外置 JSON：kind/weight/critical/examples，可 lint 可版本化 |
| 裁判输出 | `json.loads()` 失败就丢 | 尽力恢复（围栏/前缀/中文别名），救不回来落 ABSTAIN + `parse_ok=False` |
| 一致性 | 只看一致率 | raw + Cohen's kappa + Krippendorff alpha + per-judge 分组 |
| 多裁判 | 一人一票多数决 | 用 kappa 加权，平票 → ABSTAIN，**不猜** |
| 上线后 | 没人看 | 快照对比，kappa 掉 0.1 自动 warn |

---

## 二、30 秒上手

```bash
cd promptlens
python -m promptlens doctor         # 25 项自检
python -m promptlens lint configs   # 24 份评分表预设
python -m promptlens demo           # 内置样例：一个好裁判 + 一个有长度偏好的差裁判
python scripts/verify_all.py        # 全量验证（10 步）
```

跑一次真实校准：

```bash
python -m promptlens calibrate \
  --rubric qa-correctness \
  --items   data/items.jsonl \
  --verdicts data/verdicts.jsonl \
  --gold    data/gold.jsonl \
  --per-judge --lengths --json
```

---

## 三、核心概念

### 1. 评分表（Rubric）

一份 JSON，维度带类型与权重：

```json
{
  "id": "qa-correctness",
  "dimensions": [
    {"key": "correct",  "title": "结论正确", "kind": "boolean", "weight": 2.0, "critical": true},
    {"key": "complete", "title": "要点完整", "kind": "numeric", "scale_max": 5, "weight": 1.0},
    {"key": "concise",  "title": "表达简洁", "kind": "numeric", "scale_max": 5, "weight": 1.0}
  ]
}
```

- `kind`: `boolean`(0/1) / `numeric`(1..scale_max) / `severity`(1..5)
- `critical`: 一票否决 —— 判 0 时加权分直接为 0
- 加载时把非关键维度权重归一化到 1（`2:1:1` → `1.0:0.5:0.5`）
- `lint` 会抓：维度无说明无示例、权重为负、全 critical 多维度、没有 boolean 维度

### 2. 裁判输出解析

```python
from promptlens.annotate.parser import parse_judge_json

parse_judge_json('```json\n{"verdict":"通过","scores":{"correct":1},"confidence":0.9}\n```')
# {'verdict': 'PASS', 'confidence': 0.9, 'dimensions': {'correct': 1.0}, 'parse_ok': True, ...}
```

关键约定：**解析失败返回 ABSTAIN + `parse_ok=False`，绝不落默认分**。
静默污染是最难发现的错误 —— 一个「解析失败当 PASS」的分支能让评估数字虚高，
而所有人都以为那是真实结果。

### 3. 一致性指标

| 指标 | 解决什么 | 什么时候用 |
|---|---|---|
| `raw_agreement` | 直接数一致比例 | 只做最粗的 sanity check |
| `cohen_kappa` | 扣掉随机一致 | 单裁判 vs 人工标注（二分类） |
| `krippendorff_alpha` | 多评价者 + 缺失值 | 3+ 裁判，或标注有缺 |
| `per_judge_agreement` | 分组看 | 找出「哪个裁判不准」 |

`kappa = (p_o - p_e) / (1 - p_e)`；双方全判同一类时 `1-p_e=0`（无定义）→ 约定 0。

### 4. 三个偏差探针

| 探针 | 计算 | 警示线 |
|---|---|---|
| `position_bias` | A/B 对调后结论翻转的比例 | ≥ 0.35 就不可信，≥ 0.5 直接评级 D |
| `verbosity_bias` | 回答长度 vs 得分的 \|r\| | > 0.6 说明分数被长度主导 |
| `score_collapse` | 最高频得分/总样本 | = 1.0 时裁判分辨力为 0 |

三个都返回 0-1 的**确定性**分数 —— 不做形容词级评价，只看数字。

### 5. 加权仲裁

```python
from promptlens.calibrate.arbiter import adjudicate

adjudicate([weak_a(PASS), weak_b(PASS), strong(FAIL)],
           weights={"weak_a": 0.2, "weak_b": 0.2, "strong": 0.8})
# -> "FAIL"，强裁判压过弱多数
```

平票 → `ABSTAIN`。**不猜**：两个 0.5 的裁判打架时，猜一个比说「不知道」更糟。

### 6. 漂移检测

两次校准快照对比：

```python
drift_report(prev_report, cur_report)
# {'level': 'warn', 'alerts': ['kappa 下降 0.20（阈值 0.10）'], 'kappa_drop': 0.2}
```

单指标超阈值 → `warn`；两个及以上 → `critical`；都不超 → `ok`。

---

## 四、可复用的工程思路（踩过的坑）

### 1. 位置偏差的判据是「反序后应该翻转」，不是「相等」

正序判 A（A 更好），换位后再问应判 B —— 因为真正的 A 现在在 B 位。
写成「比较相等」会让**恒定判 A 的弱裁判**显示 0 偏差。这是本项目抓到的第一个真 bug。

```python
_OPPOSITE = {"A": "B", "B": "A", "TIE": "TIE"}
inconsistent = sum(1 for i in range(n)
                   if flip(forward[i]) != reverse[i])   # 正确
                   if forward[i] == reverse[i]           # 错误
```

### 2. raw 一致率会被「全判 PASS」刷高

6 条样本 4 PASS 2 FAIL、裁判全判 PASS → raw = 67% 看着还行，kappa = 0。
所以**报告里 raw 与 kappa 必须同表呈现**：只报 kappa 会让偏向单类的可靠裁判
显得很差，只报 raw 又抓不到懒惰裁判。

### 3. 小样本下 kappa 退化为 0 ≠ 不可信

`weights_from_agreement` 把 kappa 当权重时，n < 3 的 kappa 恒为 0（公式无定义，
约定记 0）→ 所有裁判权重全 0 → 仲裁全体 ABSTAIN。
**无信息 → 回退等权 1.0**，不是 0（无信息 ≠ 不可信）。

### 4. 全 critical 的评分表必须能加载

`strict-boolean`（单维度 critical）是合法的 CI 门禁评分表。
早期版本要求「非关键维度权重总和 > 0」，这类表直接加载失败 —— 边界情况
要在 loader 里显式处理，不能靠「权重总是 > 0」的假设。

### 5. 分层门禁的豁免要精确到文件

`cli.py` 可以 import `evals`（doctor 要调 `run_doctor`），其余层一律禁止。
如果豁免整层，生产代码偷偷依赖自检脚本就查不出来了。

### 6. 语料是抓真 bug 的，不是给正则编单测

63 条语料抓出 3 个真 bug：位置偏差判据反了、kappa 退化没特判、
全 critical 评分表加载失败。单测是照着代码写的，永远测不出「代码语义错了」。

---

## 五、CLI 一览

| 命令 | 作用 |
|---|---|
| `doctor` | 25 项自检 |
| `lint PATH...` | 校验评分表合法性 |
| `prompt --rubric R --question Q --response A` | 打印裁判提示词 |
| `parse --text/--file` | 解析一段裁判输出 |
| `calibrate --rubric --items --verdicts --gold` | 跑一次校准（`--json/--md/--html/--out`） |
| `arbitrate --verdicts [--gold]` | 多裁判加权仲裁 |
| `drift --prev --cur` | 比较两份校准报告 |
| `demo` | 内置样例 |
| `serve [--port 8765]` | 只读 HTTP 看板 |

---

## 六、目录结构

```
promptlens/
├── promptlens/           # 7 层模块（contract→rubric→annotate→calibrate→report→web→cli）
│   ├── contract/         # 0 层：数据模型 / 规范化 / 摘要（零依赖）
│   ├── rubric/           # 1 层：评分表加载 / lint / 提示词构建
│   ├── annotate/         # 2 层：输出解析 / 数据集 / 基础统计
│   ├── calibrate/        # 3 层：一致性 / 偏差 / 仲裁 / 漂移 / 差分 / 账本 / 批量 / 抽样
│   ├── report/           # 4 层：文本 / Markdown / HTML
│   ├── web/              # 5 层：只读 HTTP 服务
│   ├── cli.py            # 6 层：命令行（11 个子命令）
│   └── evals/            # 旁路：自检（生产层不得 import）
├── configs/              # 24 份评分表预设
├── corpora/              # 6 个语料文件 63 条
├── examples/             # 32 个可跑示例
├── tests/                # 201 条单测
├── tools/                # 9 个门禁与运维脚本
├── docs/                 # 文档 + 19 篇 ADR + 24 份评分表说明 + 32 份示例说明
├── deploy/               # docker / k8s / helm / systemd / nginx
└── .github/workflows/    # CI / nightly / release
```

---

## 七、评级口径

| 级别 | kappa | 说明 |
|---|---|---|
| A | ≥ 0.80 | 可用于自动化门禁 |
| B | ≥ 0.60 | 可用于监控，不用于硬门禁 |
| C | ≥ 0.40 | 需人工复核 |
| D | < 0.40 或 position_bias ≥ 0.5 | 不可信，重写评分表/提示词 |

---

## 八、许可

MIT
