# ADR-0016: 摘要用规范化序列化 + SHA-256

## 状态
已采纳

## 背景
账本/回执需要"同一份内容得出同一个摘要"，但 JSON 的键序、空格、
中文转义都会影响字节。

## 决策
`canonical_json(obj)` = `json.dumps(obj, sort_keys=True, separators=(",", ":"),
ensure_ascii=False)`；`digest(obj)` 对其 SHA-256。

## 理由
- `sort_keys` 保证键序无关
- `separators=(",", ":")` 去掉默认空格
- `ensure_ascii=False` 保留中文原样（否则中文被转成 \uXXXX 也能一致，但可读性差）
- 用 SHA-256 不用内置 hash()：后者受 PYTHONHASHSEED 影响，跨进程不一致
