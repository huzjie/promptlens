# 配方 5：起一个只读看板

```bash
python -m promptlens serve --port 8765 --reports-dir reports
```

端点：

- `GET /health` → `{"ok": true}`
- `GET /v1/latest` → 最近一份报告 JSON
- `GET /v1/reports` → 报告文件列表
- `GET /` → 纯 HTML 页面

只读、无写接口 —— 内网直接用，不需要鉴权。
报告 JSON 由 `calibrate --out reports/xxx.json` 生成。
