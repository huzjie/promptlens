# 14_http_server_selftest

14: 只读 HTTP 服务自测 —— 起服务 → 请求 /health → 退出。

## 运行

```bash
python examples/14_http_server_selftest.py
```

## 源码

```python
"""14: 只读 HTTP 服务自测 —— 起服务 → 请求 /health → 退出。"""
import json
import os
import tempfile
import threading
import urllib.request
import _bootstrap  # noqa: F401
from promptlens.calibrate.engine import calibrate
from promptlens.examples_data import demo_report
from promptlens.web.server import make_server


def _get(port, path):
    with urllib.request.urlopen("http://127.0.0.1:%d%s" % (port, path),
                                timeout=5) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        rubric, items, verdicts, gold = demo_report()
        rep = calibrate(rubric, items, verdicts, gold)
        with open(os.path.join(td, "a.json"), "w", encoding="utf-8") as f:
            json.dump(rep.to_dict(), f, ensure_ascii=False)
        srv = make_server("127.0.0.1", 0, td)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            st, body = _get(port, "/health")
            _bootstrap.check(st == 200 and body.get("ok") is True, "/health 返回 ok")
            st, body = _get(port, "/v1/latest")
            _bootstrap.check(st == 200 and "agreements" in body, "/v1/latest 返回报告")
            st, body = _get(port, "/v1/reports")
            _bootstrap.check("a.json" in body.get("files", []), "/v1/reports 列出文件")
        finally:
            srv.shutdown()
            srv.server_close()
    print("done")


if __name__ == "__main__":
    main()
```
