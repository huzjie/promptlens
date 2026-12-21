# Changelog

## 1.0.0 (2026-12-21)

首个版本。

- 评分表即数据：12 份预设，lint 规则 5 条
- 输出解析：围栏/前缀/中文别名恢复，失败落 ABSTAIN + parse_ok=False
- 一致性：raw / cohen_kappa / krippendorff_alpha / per-judge
- 偏差探针：position_bias / verbosity_bias / score_collapse
- 加权仲裁：kappa 权重，平票 ABSTAIN，小样本回退等权
- 漂移检测：kappa / abstain / parse_fail 三个阈值
- 报告：文本 / Markdown / HTML（全字段转义）
- 只读 HTTP：/health /v1/latest /v1/reports /
- CLI 九子命令
- 159 条单测 / 25 项 doctor / 49 条语料 / 15 个示例
